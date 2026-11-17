"""r016 공통 모듈: 계좌 샤프 기준 재판정과 10년 구간 분해.

사전등록 projects/recession/prereg.md ## r016 §2 참조.
- f_t = 100 * ln(P_t / SMA10_t), 월말 종가
- 청산: f_{t-1} >= 0, f_t < 0 인 달의 다음 달부터 w=0, f_t >= 0 첫 달에 복귀
- r_t = cash_t + w_t x_t - c |w_t - w_{t-1}|,  c = 0.1 (10bp)
- DeltaSR = SR(규칙) - SR(B0), 구간별로 따로 계산
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

MA = 10
COST = 0.1
SEGMENTS = [(1929 * 12, 1950 * 12, "1929-1949"),
            (1950 * 12, 1970 * 12, "1950-1969"),
            (1970 * 12, 1990 * 12, "1970-1989"),
            (1990 * 12, 9999 * 12, "1990-2026")]


def mk(ymd):
    s = ymd.strip()
    if "-" in s:
        p = s.split("-")
        return int(p[0]) * 12 + int(p[1]) - 1
    d = "".join(ch for ch in s if ch.isdigit())
    if len(d) < 6:
        raise ValueError(s)
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def ym_str(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def load_us():
    """gspc 일별 -> 월말 종가 / F-F 요인 -> Mkt-RF, RF. r013 과 같은 규칙."""
    px = {}
    with open(os.path.join(BUNDLE, "gspc.csv")) as fh:
        next(fh)
        for line in fh:
            c = line.split(",")
            if len(c) < 5:
                continue
            try:
                px[mk(c[0])] = float(c[4])
            except ValueError:
                continue
    ret, rf = {}, {}
    with open(os.path.join(RAW, "F-F_Research_Data_Factors.csv")) as fh:
        for line in fh:
            c = line.split(",")
            k0 = c[0].strip()
            if len(c) < 5 or not (k0.isdigit() and len(k0) == 6):
                continue
            ret[mk(k0)] = float(c[1])
            rf[mk(k0)] = float(c[4])
    keys = sorted(set(px) & set(ret))
    return {"month": np.array(keys),
            "price": np.array([px[k] for k in keys]),
            "x": np.array([ret[k] for k in keys]),
            "cash": np.array([rf[k] for k in keys])}


def signal(price, span=MA):
    n = len(price)
    ma = np.full(n, np.nan)
    c = np.cumsum(np.insert(price, 0, 0.0))
    for i in range(span - 1, n):
        ma[i] = (c[i + 1] - c[i + 1 - span]) / span
    f = np.full(n, np.nan)
    ok = ~np.isnan(ma)
    f[ok] = 100.0 * np.log(price[ok] / ma[ok])
    return f


def events(f):
    out = []
    for i in range(1, len(f)):
        if np.isnan(f[i]) or np.isnan(f[i - 1]):
            continue
        if f[i] < 0.0 and f[i - 1] >= 0.0:
            out.append(i)
    return out


def weights(f, mode="MA", hold=12, flip=5.0):
    """상태 기계로 보유 가중치를 만든다. 룩어헤드 없음.

    규약: t월 종가로 아는 상태가 t+1월 가중치를 정한다.
    - 하락 이탈(직전달 f>=0, 이번달 f<0) 상태가 t 에 현금이 되면 t+1월부터 w=0.
    - 현금 중 f_t >= 0 이면 t+1월부터 w=1 (mode="MA"). FIX12 는 이탈 후 hold 개월,
      FLIP 은 f_t >= flip 에서 복귀.
    - 현금 중 재이탈은 무시한다(r013 규약).
    """
    n = len(f)
    w = np.ones(n)
    state = 1
    since = 0
    for t in range(n):
        ft = f[t]
        if np.isnan(ft):
            if t + 1 < n:
                w[t + 1] = state
            continue
        if state == 1:
            if t > 0 and not np.isnan(f[t - 1]) and f[t - 1] >= 0.0 and ft < 0.0:
                state = 0
                since = t
        else:
            if mode == "MA":
                if ft >= 0.0:
                    state = 1
            elif mode == "FLIP":
                if ft >= flip:
                    state = 1
            else:
                if t - since >= hold:
                    state = 1
        if t + 1 < n:
            w[t + 1] = state
    return w


def weights_lookahead(f, mode="MA", hold=12, flip=5.0):
    """[참고] 사후 진단용: r013~r016 초안이 쓴 규약. 복귀 판정 달의 수익률까지 현금으로 둔다.

    f_t 는 t월 종가로 알므로 t월 수익률에 쓰면 룩어헤드다. 두 규약의 차이를 재서 적는다.
    """
    n = len(f)
    w = np.ones(n)
    for i in events(f):
        if w[i] != 1.0:
            continue
        if mode == "FIX12":
            k = min(i + 13, n)
        else:
            thr = 0.0 if mode == "MA" else flip
            k = n
            for j in range(i + 1, n):
                if not np.isnan(f[j]) and f[j] >= thr:
                    k = j + 1
                    break
        w[i + 1:k] = 0.0
    return w


def rseries(ser, w, idx, cost=COST):
    x, cash = ser["x"][idx], ser["cash"][idx]
    ww = w[idx]
    prev = np.concatenate(([1.0], ww[:-1]))
    return cash + ww * x - cost * np.abs(ww - prev)


def cagr(r):
    n = len(r)
    if n == 0:
        return float("nan")
    return float((np.prod(1.0 + r / 100.0) ** (12.0 / n) - 1.0) * 100.0)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def seg_idx(ser, lo, hi):
    m = ser["month"]
    return np.flatnonzero((m >= lo) & (m < hi))


def delta_sr(ser, w, idx, cost=COST):
    r = rseries(ser, w, idx, cost)
    b = ser["cash"][idx] + ser["x"][idx]
    return {"sr": sharpe(r), "sr_b0": sharpe(b), "dsr": sharpe(r) - sharpe(b),
            "cagr": cagr(r), "cagr_b0": cagr(b), "mdd": mdd(r), "mdd_b0": mdd(b),
            "cash": float(1.0 - w[idx].mean()), "n": int(len(idx)),
            "cost_drag": cagr(r) - cagr(rseries(ser, w, idx, 0.0))}


def block_tables(r, b, block=12):
    """12개월 블록의 합·제곱합 표. 부트스트랩을 벡터화하려고 미리 만든다."""
    n = len(r)
    nb = n // block
    edges = [(k * block, (k + 1) * block) for k in range(nb)]
    if n > nb * block:
        edges.append((nb * block, n))
    out = {"n": [], "sr": [], "s2r": [], "sb": [], "s2b": []}
    for lo, hi in edges:
        rr, bb = r[lo:hi], b[lo:hi]
        out["n"].append(len(rr))
        out["sr"].append(rr.sum())
        out["s2r"].append((rr ** 2).sum())
        out["sb"].append(bb.sum())
        out["s2b"].append((bb ** 2).sum())
    return {k: np.array(v, dtype=float) for k, v in out.items()}


def _sr_from(s1, s2, n):
    mean = s1 / n
    var = (s2 - n * mean ** 2) / (n - 1.0)
    var = np.maximum(var, 1e-18)
    return np.sqrt(12.0) * mean / np.sqrt(var)


def block_bootstrap(ser, w, idx, reps=2000, block=12, seed=20261217, cost=COST):
    """12개월 블록 부트스트랩: DeltaSR 의 표본 분포(블록 합 표로 벡터화)."""
    r = rseries(ser, w, idx, cost)
    b = ser["cash"][idx] + ser["x"][idx]
    tab = block_tables(r, b, block)
    nb = len(tab["n"])
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, nb, (reps, nb))
    n = tab["n"][pick].sum(1)
    sr1 = tab["sr"][pick].sum(1)
    sr2 = tab["s2r"][pick].sum(1)
    sb1 = tab["sb"][pick].sum(1)
    sb2 = tab["s2b"][pick].sum(1)
    return _sr_from(sr1, sr2, n) - _sr_from(sb1, sb2, n)


def pct(v, q):
    return float(np.percentile(v, q))
