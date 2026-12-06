"""r068~r072 공통 모듈: 다자산 추세추종(TSMOM) 계좌.

사전등록 projects/recession/prereg.md ## r068~r072.
- 자산 7종: SPY, TLT, IEF, GLD, SLV, DBC, RUT(러셀2000)
- 신호: z_i = (L개월 누적수익) / (sigma_i * sqrt(L)), sigma는 V개월 월수익 표준편차
- 비중: W_i = clip(0.5 + 0.5*z_i, 0, 1) / 7, 나머지 현금(3개월 T-bill 월할)
- 비용: 0.1 %p * sum|dW_i|
- 대조: c* 같은 평균 비중 상시, c** 낙폭 맞춤 상시
- 판정: dSR > 0, 블록(60) p < .05, 반쪽 둘 다 > 0, SR(규칙) > SR(c**)
"""
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")

FILES = {
    "SPY": "spy_yahoo_1d.csv",
    "TLT": "tlt_yahoo_1d.csv",
    "IEF": "ief_yahoo_1d.csv",
    "GLD": "gld_yahoo_1d.csv",
    "SLV": "slv_yahoo_1d.csv",
    "DBC": "dbc_yahoo_1d.csv",
    "RUT": "russell2000_yahoo_1d.csv",
}
COST = 0.1
BLOCK = 60
REPS = 2000


def mk(s):
    y, m, d = (int(x) for x in s.split("-"))
    return y * 12 + m - 1


def last_month_px(path):
    """일별 종가(6번째 열) -> {월: 그 달 마지막 거래일 종가}"""
    last = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 6:
                continue
            try:
                last[mk(c[0])] = float(c[5])
            except ValueError:
                continue
    return last


def cash_monthly():
    """3개월 T-bill 연율(%) -> 월 수익(%)"""
    last = {}
    with open(os.path.join(RAW, "tb3ms_fred.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                last[mk(c[0][:10])] = float(c[1])
            except ValueError:
                continue
    return {k: v / 12.0 for k, v in last.items()}


def build():
    """공통 월 격자, 자산별 월수익(%), 현금 월수익(%), 시작·끝 월키."""
    px = {k: last_month_px(os.path.join(RAW, f)) for k, f in FILES.items()}
    keys = None
    for k, d in px.items():
        ks = set(d)
        keys = ks if keys is None else (keys & ks)
    keys = sorted(keys)
    cash = cash_monthly()
    keys = [k for k in keys if k in cash]
    names = list(FILES)
    R = np.zeros((len(keys), len(names)))
    for j, nm in enumerate(names):
        for i, k in enumerate(keys):
            R[i, j] = 100.0 * (px[nm][k] / px[nm][keys[i - 1]] - 1.0) if i else np.nan
    rf = np.array([cash[k] for k in keys])
    return keys, names, R, rf


def zscores(R, look, volwin):
    """z_i(t): t까지 look개월 누적수익 / (vol*sqrt(look)). R[i]는 i번째 달 수익."""
    n, m = R.shape
    z = np.full((n, m), np.nan)
    for i in range(n):
        if i + 1 < max(look, volwin) + 1:
            continue
        win_l = R[i - look + 1:i + 1]
        win_v = R[i - volwin + 1:i + 1]
        if not (np.isfinite(win_l).all() and np.isfinite(win_v).all()):
            continue
        tot = np.prod(1.0 + win_l / 100.0, axis=0) - 1.0
        sd = win_v.std(axis=0, ddof=1)
        with np.errstate(divide="ignore", invalid="ignore"):
            z[i] = (tot * 100.0) / (sd * np.sqrt(look))
    return z


def sr(r):
    r = np.asarray(r, dtype=float)
    s = r.std(ddof=1)
    return 0.0 if s == 0 else float(r.mean() / s * np.sqrt(12.0))


def mdd(r):
    V = np.cumprod(1.0 + np.asarray(r, float) / 100.0)
    peak = np.maximum.accumulate(V)
    return -100.0 * float((V / peak - 1.0).min())


def cagr(r):
    r = np.asarray(r, dtype=float)
    V = float(np.prod(1.0 + r / 100.0))
    return 100.0 * (V ** (12.0 / len(r)) - 1.0)


def block_p(diff, block=BLOCK, reps=REPS, seed=341204):
    rng = np.random.default_rng(seed)
    n = len(diff)
    nb = int(np.ceil(n / block))
    bs = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, n - block + 1, nb)
        ii = np.concatenate([np.arange(a, a + block) for a in st])[:n]
        bs[k] = diff[ii].mean()
    return float((1 + int((bs <= 0).sum())) / (reps + 1)), bs


def run(look, volwin, k=0.5, keys=None, R=None, rf=None, force_start=None):
    if R is None:
        keys, names, R, rf = build()
    z = zscores(R, look, volwin)
    W = np.clip(0.5 + k * z, 0.0, 1.0) / R.shape[1]
    ok = np.isfinite(W).all(1)
    ii = np.flatnonzero(ok)
    # 비중은 t월 말 결정, t+1월 수익
    ii = ii[(ii >= 1) & (ii + 1 < len(R))]
    if force_start is not None:
        kk = np.array(keys)
        ii = ii[kk[ii + 1] >= force_start]
    Wr = W[ii]
    Rf = R[ii + 1]
    rf_f = rf[ii + 1]
    prev = np.vstack([Wr[0], Wr[:-1]])
    turn = np.abs(Wr - prev).sum(1)
    expo = Wr.sum(1)
    r_rule = (Wr * Rf).sum(1) + (1.0 - expo) * rf_f - COST * turn
    wbar = Wr.mean(0)
    r_cs = (wbar[None, :] * Rf).sum(1) + (1.0 - wbar.sum()) * rf_f
    # 낙폭 맞춤 상시: 정적 c*와 현금 사이 스케일
    grid = np.arange(0.0, 2.5001, 0.001)
    mdd_rule = mdd(r_rule)
    mdds = np.array([mdd(g * r_cs + (1.0 - g) * rf_f) for g in grid])
    g_dd = float(grid[int(np.argmin(np.abs(mdds - mdd_rule)))])
    r_cdd = g_dd * r_cs + (1.0 - g_dd) * rf_f
    diff = r_rule - r_cs
    p, _ = block_p(diff)
    h = len(diff) // 2
    dsr = sr(r_rule) - sr(r_cs)
    return {
        "start": keys[ii[0] + 1], "end": keys[ii[-1] + 1], "n": int(len(diff)),
        "dSR": float(dsr), "p": float(p),
        "half1": float(sr(r_rule[:h]) - sr(r_cs[:h])),
        "half2": float(sr(r_rule[h:]) - sr(r_cs[h:])),
        "sr_rule": sr(r_rule), "sr_cs": sr(r_cs), "sr_cdd": sr(r_cdd),
        "cagr_rule": cagr(r_rule), "mdd_rule": mdd(r_rule),
        "cagr_cs": cagr(r_cs), "mdd_cs": mdd(r_cs),
        "g_dd": g_dd, "expo_mean": float(expo.mean()),
        "expo_min": float(expo.min()), "expo_max": float(expo.max()),
        "turnover": float(turn.mean()),
        "_r": r_rule, "_rcs": r_cs,
    }


def fmt_m(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def ess(series):
    M = np.vstack(series)
    C = np.corrcoef(M)
    lam = np.linalg.eigvalsh(C)
    lam = np.clip(lam, 0, None)
    ess_eig = float(lam.sum() ** 2 / (lam ** 2).sum())
    m = C.shape[0]
    rbar = (C.sum() - m) / (m * (m - 1))
    ess_corr = float(m / (1.0 + (m - 1) * rbar))
    return ess_eig, ess_corr, float(rbar)


def holm(ps):
    idx = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run_max = 0.0
    for rank, j in enumerate(idx):
        val = (m - rank) * ps[j]
        run_max = max(run_max, min(1.0, val))
        adj[j] = run_max
    return adj
