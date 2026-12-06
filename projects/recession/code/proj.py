"""r073~r082 공통 모듈: 학습 없는 노출 규칙 10종의 계좌 판정.

사전등록 projects/recession/prereg.md ## r073~r077, ## r078~r082.
- 표본: r016 `decade` 모듈의 미국 월별 자료. 주식은 gspc 월말 종가, x = Mkt-RF(%), cash = RF(%).
- 모든 규칙은 t월까지의 정보로 t+1월 노출을 정한다(룩어헤드 없음).
- 계좌: r_t = cash + w_t*x_t - 0.1*|w_t - w_{t-1}|  (%)
- 대조: B0(상시 1.0), c*(같은 평균 노출 상시), c**(같은 낙폭 상시)
- 판정: ΔSR = SR(규칙) - SR(B0) > 0, 블록(120) p < .05, 반쪽 둘 다 > 0,
        SR(규칙) > SR(c**). Holm 10개 가족.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "experiments", "r016"))

import decade as D  # noqa: E402

COST = 0.1
BLOCK = 120
REPS = 2000
COLS = {
    "baa": os.path.join(RAW, "baa_fred.csv"),
    "dgs10": os.path.join(RAW, "DGS10.csv"),
    "dtb3": os.path.join(RAW, "DTB3.csv"),
}


def ym(k):
    return (k // 12, k % 12)


def fmt(k):
    y, m = ym(k)
    return "%04d-%02d" % (y, m)


def load_extra(name):
    """FRED 일별·월별 파일을 월평균 dict로."""
    path = COLS[name]
    acc = {}
    with open(path, encoding="utf-8") as fh:
        head = fh.readline()
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2 or not c[0][:4].isdigit():
                continue
            try:
                v = float(c[1])
            except ValueError:
                continue
            k = D.mk(c[0])
            acc.setdefault(k, []).append(v)
    return {k: float(np.mean(v)) for k, v in acc.items()}


def align(ser, series):
    out = np.full(len(ser["month"]), np.nan)
    for i, k in enumerate(ser["month"]):
        if k in series:
            out[i] = series[k]
    return out


def trailing_rank(v, win):
    """t월 값의 직전 win개월 안 백분위(자기 포함, 0~1). 창이 모자라면 NaN."""
    n = len(v)
    r = np.full(n, np.nan)
    for i in range(n):
        lo = i - win + 1
        if lo < 0 or np.isnan(v[i]):
            continue
        seg = v[lo:i + 1]
        if np.isnan(seg).any():
            continue
        r[i] = float((seg <= v[i]).mean())
    return r


def w_const(ser, g):
    return np.full(len(ser["month"]), float(g))


def _ma(price, span):
    return D.signal(price, span)


def w_ma(ser, span):
    return D.weights(_ma(ser["price"], span), "MA")


def w_band(ser, span=10, lo=-2.0, hi=2.0):
    f = _ma(ser["price"], span)
    n = len(f)
    w = np.ones(n)
    state = 1
    for t in range(n):
        ft = f[t]
        if not np.isnan(ft):
            if state == 1 and ft < lo:
                state = 0
            elif state == 0 and ft > hi:
                state = 1
        if t + 1 < n:
            w[t + 1] = state
    return w


def w_confirm(ser, span=10, months=2):
    """이탈은 r019와 같고(0 아래), 복귀는 f>=0이 months개월 연속일 때."""
    f = _ma(ser["price"], span)
    n = len(f)
    w = np.ones(n)
    state, run = 1, 0
    for t in range(n):
        ft = f[t]
        if not np.isnan(ft):
            if state == 1 and t > 0 and f[t - 1] >= 0.0 and ft < 0.0:
                state, run = 0, 0
            elif state == 0:
                run = run + 1 if ft >= 0.0 else 0
                if run >= months:
                    state, run = 1, 0
        if t + 1 < n:
            w[t + 1] = state
    return w


def w_fixed(ser, span=10, hold=3):
    f = _ma(ser["price"], span)
    n = len(f)
    w = np.ones(n)
    state, since = 1, 0
    for t in range(n):
        ft = f[t]
        if not np.isnan(ft):
            if state == 1:
                if t > 0 and f[t - 1] >= 0.0 and ft < 0.0:
                    state, since = 0, t
            else:
                if t - since >= hold:
                    state = 1
        if t + 1 < n:
            w[t + 1] = state
    return w


def w_voltarget(ser):
    """w_t = clip(직전 60개월 실현변동성 중앙값 / 직전 12개월 실현변동성, 0, 1)."""
    x = ser["x"]
    n = len(x)
    s12 = np.full(n, np.nan)
    med = np.full(n, np.nan)
    for i in range(n):
        if i >= 12:
            seg = x[i - 12:i]
            s12[i] = seg.std(ddof=1)
        if i >= 60:
            s60 = [x[j - 12:j].std(ddof=1) for j in range(i - 59, i + 1) if j >= 12]
            med[i] = float(np.median(s60))
    w = np.ones(n)
    ok = (~np.isnan(s12)) & (~np.isnan(med)) & (s12 > 0)
    w[ok] = np.clip(med[ok] / s12[ok], 0.0, 1.0)
    return w, ok


def w_drawdown(ser, out=-10.0, back=-5.0):
    px = ser["price"]
    peak = np.maximum.accumulate(px)
    f = 100.0 * np.log(px / peak)
    n = len(f)
    w = np.ones(n)
    state = 1
    for t in range(n):
        if state == 1 and f[t] <= out:
            state = 0
        elif state == 0 and f[t] >= back:
            state = 1
        if t + 1 < n:
            w[t + 1] = state
    return w


def w_credit(ser, baa, win=120):
    """직전 120개월 안 BAA 등급 금리 백분위가 높을수록 노출을 줄인다: w = 1 - rank."""
    r = trailing_rank(baa, win)
    w = np.clip(1.0 - r, 0.0, 1.0)
    ok = ~np.isnan(r)
    w[~ok] = 1.0
    return w, ok


def w_term(ser, dgs10, dtb3, win=120):
    """10년 - 3개월 월평균. 기간프리미엄이 높을수록(정상 곡선) 노출을 늘린다: w = rank."""
    spread = dgs10 - dtb3
    r = trailing_rank(spread, win)
    w = np.clip(r, 0.0, 1.0)
    ok = ~np.isnan(r)
    w[~ok] = 1.0
    return w, ok


def w_momentum(ser, span=12):
    px = ser["price"]
    n = len(px)
    w = np.ones(n)
    for i in range(n):
        if i < span + 12:
            continue
        r = 100.0 * np.log(px[i] / px[i - span])
        sd = np.diff(np.log(px[i - 12:i + 1])).std(ddof=1) * np.sqrt(span)
        if sd <= 0:
            continue
        z = r / (100.0 * sd)
        if i + 1 < n:
            w[i + 1] = float(np.clip(0.5 + 0.5 * z, 0.0, 1.0))
    return w


def rseries(ser, w, idx, cost=COST):
    x, cash = ser["x"][idx], ser["cash"][idx]
    ww = w[idx]
    prev = np.concatenate(([1.0], ww[:-1]))
    return cash + ww * x - cost * np.abs(ww - prev)


def cdd(ser, idx, target_mdd, grid=None):
    grid = np.arange(0.0, 1.0001, 0.001) if grid is None else grid
    mdds = np.array([D.mdd(g * ser["x"][idx] + ser["cash"][idx]) for g in grid])
    g = float(grid[int(np.argmin(np.abs(mdds - target_mdd)))])
    return g, g * ser["x"][idx] + ser["cash"][idx]


def judge(ser, w, lo=0, hi=9999 * 12, block=BLOCK, reps=REPS, seed=702000, cost=COST):
    idx = D.seg_idx(ser, lo, hi)
    ok = idx[np.isfinite(w[idx])]
    idx = ok
    r = rseries(ser, w, idx, cost)
    b = ser["cash"][idx] + ser["x"][idx]
    sr, sr_b0 = D.sharpe(r), D.sharpe(b)
    mdd_r = D.mdd(r)
    gs, r_cs = float(np.mean(w[idx])), float(np.mean(w[idx])) * ser["x"][idx] + ser["cash"][idx]
    gd, r_cdd = cdd(ser, idx, mdd_r)
    boot = D.block_bootstrap(ser, w, idx, reps=reps, block=block, seed=seed, cost=cost)
    p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
    half = len(idx) // 2
    i1, i2 = idx[:half], idx[half:]
    h1 = D.sharpe(rseries(ser, w, i1, cost)) - D.sharpe(ser["cash"][i1] + ser["x"][i1])
    h2 = D.sharpe(rseries(ser, w, i2, cost)) - D.sharpe(ser["cash"][i2] + ser["x"][i2])
    return {
        "start": fmt(ser["month"][idx[0]]), "end": fmt(ser["month"][idx[-1]]), "n": int(len(idx)),
        "dsr": float(sr - sr_b0), "p": p, "q05": float(np.percentile(boot, 5)),
        "half1": float(h1), "half2": float(h2),
        "sr": float(sr), "sr_b0": float(sr_b0), "sr_cs": float(D.sharpe(r_cs)),
        "sr_cdd": float(D.sharpe(r_cdd)), "g_cs": gs, "g_cdd": gd,
        "cagr": D.cagr(r), "cagr_b0": D.cagr(b), "mdd": mdd_r, "mdd_b0": D.mdd(b),
        "mean_w": float(np.mean(w[idx])), "turn": float(np.mean(np.abs(np.diff(w[idx])))),
        "cash": 1.0 - float(np.mean(w[idx])),
    }


def holm(ps):
    idx = np.argsort(ps, kind="stable")
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, j in enumerate(idx):
        run = max(run, min(1.0, (m - rank) * float(ps[j])))
        adj[j] = run
    return adj


def ess(rows):
    """주 결과(ΔSR)의 고유값 ESS와 평균 상관 중 큰 쪽을 유효 시험 수로 남긴다."""
    from itertools import combinations
    v = np.array([r["_r"] for r in rows])
    cs = [float(np.corrcoef(a, b)[0, 1]) for a, b in combinations(v, 2)]
    m = len(cs)
    rbar = float(np.mean(cs))
    return max(1.0, min(m, m / (1.0 + (m - 1.0) * max(0.0, rbar)))), rbar
