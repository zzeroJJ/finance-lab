"""r083~r092 공통 모듈: 이평선 청산 규칙의 다른 시장 재현과 미국 표본 견고성.

사전등록 projects/recession/prereg.md ## r083~r087(다른 시장), ## r088~r092(미국 견고성).
거래 규칙은 r019와 같다: f = 100*ln(P/MA_L), f가 0 아래로 내려가면 다음 달 현금,
현금 중 f >= 0 이면 그 달 복귀. 비용 0.1 %p * |dW|.

판정 틀은 r019와 같다(계좌 샤프, 블록(120) 부트스트랩, 반쪽 분할, 낙폭 맞춤 상시 대조).
- r083만 다른 판정: 국가별 ΔSR 부호 일치(이항 검정, n=11).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")
SECT = os.path.join(RAW, "sector_spdr_1d_20261113")

sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "experiments", "r016"))
import decade as D  # noqa: E402

COST = D.COST
BLOCK = 120
REPS = 2000
LONG = ["se", "ca", "ch", "fr", "gb"]
SHORT = ["axjo", "hsi", "ssmi"]
MONTHLY = ["se", "ca", "ch", "fr", "gb", "it", "nl", "jp", "au", "de", "kr"]
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def mk(ymd):
    return int(ymd[:4]) * 12 + int(ymd[5:7]) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def px_monthly(path):
    """날짜·종가 파일에서 월별 마지막 종가를 뽑는다. 일별·월별 파일 둘 다 된다."""
    out = {}
    head = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                head = c
                ci = 1 if len(c) == 2 else (head.index("Close") if "Close" in head else 4)
                continue
            if len(c) <= ci:
                continue
            try:
                out[mk(c[0])] = float(c[ci])
            except ValueError:
                continue
    return out


def series(px):
    keys = sorted(px)
    return {"month": np.array(keys), "price": np.array([px[k] for k in keys])}


def with_returns(ser, cash=0.0):
    p = ser["price"]
    x = np.zeros(len(p))
    x[1:] = 100.0 * (p[1:] / p[:-1] - 1.0)
    ser = dict(ser)
    ser["x"] = x
    ser["cash"] = np.full(len(p), float(cash))
    return ser


def mdd_match(ser, w, idx):
    r = D.rseries(ser, w, idx, COST)
    target = D.mdd(r)
    grid = np.arange(0.0, 1.0001, 0.001)
    x = ser["x"][idx]
    cash = ser["cash"][idx]
    mdds = np.array([D.mdd(cash + g * x) for g in grid])
    g = float(grid[int(np.argmin(np.abs(mdds - target)))])
    return g, cash + g * x


def evaluate(ser, w, idx, seed):
    d = D.delta_sr(ser, w, idx)
    r = D.rseries(ser, w, idx, COST)
    b = ser["cash"][idx] + ser["x"][idx]
    boot = D.block_bootstrap(ser, w, idx, REPS, BLOCK, seed)
    half = len(idx) // 2
    h1 = D.delta_sr(ser, w, idx[:half])["dsr"]
    h2 = D.delta_sr(ser, w, idx[half:])["dsr"]
    g, r_cdd = mdd_match(ser, w, idx)
    avg = float(w[idx].mean())
    grid = np.arange(0.0, 1.0001, 0.001)
    rcs = [D.sharpe(b + (gg - 1.0) * (b - b)) for gg in [0.0]]
    r_cs = None
    best = None
    for gg in grid:
        rr = ser["cash"][idx] + gg * ser["x"][idx]
        s = D.sharpe(rr)
        if best is None or abs(gg - avg) < best[0]:
            best = (abs(gg - avg), s, gg)
    r_cs = ser["cash"][idx] + best[2] * ser["x"][idx]
    out = dict(id=None, n=int(len(idx)), start=ym(int(ser["month"][idx[0]])),
               end=ym(int(ser["month"][idx[-1]])),
               dsr=float(d["dsr"]), p=float(boot["p_one_sided_le0"]),
               ci95=[float(boot["ci95"][0]), float(boot["ci95"][1])],
               half1=float(h1), half2=float(h2),
               sr=float(d["sr"]), sr_b0=float(d["sr_b0"]),
               sr_cs=float(D.sharpe(r_cs)), g_cs=float(best[2]),
               sr_cdd=float(D.sharpe(r_cdd)), g_dd=float(g),
               cagr=float(d["cagr"]), cagr_b0=float(d["cagr_b0"]),
               mdd=float(d["mdd"]), mdd_b0=float(d["mdd_b0"]),
               expo=avg, cash=float(d["cash"]), cost_drag=float(d["cost_drag"]),
               verdict=None)
    out["_r"] = r
    return out


def rule_weights(ser, span=10, confirm_days=None, daily_px=None):
    f = D.signal(ser["price"], span)
    return D.weights(f, mode="MA")


def panel_weights(pairs):
    """여러 시장의 (months, w)를 합쳐 월별 동일가중 비중과 패널 수익을 만든다."""
    allm = sorted(set().union(*[set(p[0]) for p in pairs]))
    wmap = [{m: w for m, w in zip(*p)} for p in pairs]
    w = []
    for m in allm:
        vals = [d[m] for d in wmap if m in d]
        w.append(float(np.mean(vals)))
    return np.array(allm), np.array(w)


def panel_series(series_list):
    """월별 동일가중 수익 계좌용 ser. 없는 달은 있는 것만 평균한다."""
    allm = sorted(set().union(*[set(s["month"]) for s in series_list]))
    xmap = []
    for s in series_list:
        px = dict(zip(s["month"], s["price"]))
        xmap.append(px)
    x = []
    for i, m in enumerate(allm):
        rs = []
        for px in xmap:
            if m in px and m - 1 in px:
                rs.append(100.0 * (px[m] / px[m - 1] - 1.0))
        x.append(float(np.mean(rs)) if rs else 0.0)
    ser = {"month": np.array(allm), "price": np.array(allm, dtype=float),
           "x": np.array(x), "cash": np.zeros(len(allm))}
    return ser


def holm(ps):
    idx = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, j in enumerate(idx):
        run = max(run, min(1.0, (m - rank) * float(ps[j])))
        adj[j] = run
    return adj


def ess(rows):
    from itertools import combinations
    v = np.array([r["_r"] for r in rows])
    cs = [float(np.corrcoef(a, b)[0, 1]) for a, b in combinations(v, 2)]
    m = len(cs)
    rbar = float(np.mean(cs))
    return max(1.0, min(m, m / (1.0 + (m - 1.0) * max(0.0, rbar)))), rbar
