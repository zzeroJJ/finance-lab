"""r035~r044 공통 모듈: r034 방어 업종 교체 규칙의 일반화.

사전등록 projects/recession/prereg.md ## r035 ~ ## r044.
- 신호: r030 전개창 90분위 예측 q̂ (지평 H개월, 특징집합 base 또는 base+vix)
- p = 직전까지 q̂의 경험 백분위 (자기 자신 제외)
- w_t = 방어 자산 비중, 나머지 1-w는 공격 자산. 현금 없이 주식 노출 100%.
- r_t = w_t*r_def + (1-w_t)*r_mkt - c*|w_t - w_{t-1}|, c = 0.1 (%p)
- 대조: c* 같은 평균 방어 비중 상시, c** 같은 낙폭 상시
- 판정: ΔSR > 0, 블록(60) 부트스트랩 p < .05, 반쪽 둘 다 > 0, SR > SR(c**)
"""
import importlib.util
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
SECT = os.path.join(RAW, "sector_spdr_1d_20261113")
R27 = os.path.join(ROOT, "projects", "recession", "experiments", "r027")
R30 = os.path.join(ROOT, "projects", "recession", "experiments", "r030")
R16 = os.path.join(ROOT, "projects", "recession", "experiments", "r016")
sys.path.insert(0, R16)

import decade as D  # noqa: E402

COST = 0.1
BLOCK = 60
REPS = 2000
MIN_TRAIN = 240
START_K = D.mk("1999-01-01")


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = _load("r027run", os.path.join(R27, "run.py"))
R30RUN = _load("r030run", os.path.join(R30, "run.py"))


def monthly_px(path):
    last = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 6:
                continue
            try:
                last[D.mk(c[0])] = float(c[5])
            except ValueError:
                continue
    keys = sorted(last)
    return np.array([last[k] for k in keys])


def ret_of(path):
    keys, px = None, None
    last = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 6:
                continue
            try:
                last[D.mk(c[0])] = float(c[5])
            except ValueError:
                continue
    kk = sorted(last)
    px = np.array([last[k] for k in kk])
    return {kk[i]: 100.0 * (px[i] / px[i - 1] - 1.0) for i in range(1, len(kk)) if px[i - 1] > 0}


_R27 = None


def r027():
    global _R27
    if _R27 is None:
        _R27 = R27RUN.build()
    return _R27


def y_horizon(d, h):
    """d['ret'](월 %)에서 향후 h개월 최대낙폭(%)."""
    V = np.cumprod(1.0 + d["ret"] / 100.0)
    n = len(V)
    y = np.full(n, np.nan)
    for i in range(0, n - h):
        path = V[i:i + h + 1]
        peak = np.maximum.accumulate(path)
        y[i] = -100.0 * float((path / peak - 1.0).min())
    return y


def q_series(horizon=12, with_vix=False, min_train=MIN_TRAIN):
    d = r027()
    month = d["month"]
    y = d["y"] if horizon == 12 else y_horizon(d, horizon)
    cols = [np.ones(len(month)), d["vol12"], d["ddpeak"], d["spread"], d["cape"], d["dunemp"], d["ipyoy"]]
    if with_vix:
        cols.append(d["vix"])
    X = np.column_stack(cols)
    fin = np.isfinite(y) & np.isfinite(X).all(1)
    q = np.full(len(month), np.nan)
    for i in range(len(month)):
        tr = fin & (np.arange(len(month)) < i)
        if tr.sum() < min_train or not np.isfinite(X[i]).all():
            continue
        b, e = R30RUN.fit_q(y[tr], X[tr])
        q[i] = float(X[i] @ b) + e
    return month, q


def pct_rank_prev(q):
    n = len(q)
    p = np.full(n, np.nan)
    hist = []
    for i in range(n):
        if hist and np.isfinite(q[i]):
            p[i] = float(np.mean(np.array(hist) <= q[i]))
        if np.isfinite(q[i]):
            hist.append(q[i])
    return p


def sr(r):
    return D.sharpe(r)


def linear(center=0.5, slope=0.8, lo=0.1, hi=0.9):
    def f(p):
        return np.clip(center + slope * (p - 0.5), lo, hi)
    return f


def step(edges=(0.40, 0.70), vals=(0.15, 0.50, 0.85)):
    def f(p):
        return np.where(p < edges[0], vals[0], np.where(p < edges[1], vals[1], vals[2]))
    return f


def window(month, p, rm_all, rd_all, lag=1, start_k=START_K, need=None):
    idx = []
    for i, m in enumerate(month):
        j = i - lag
        if j < 0 or j >= len(month) or not np.isfinite(p[j]) or m < start_k:
            continue
        if m not in rm_all:
            continue
        for rd in rd_all:
            if m not in rd:
                break
        else:
            idx.append(i)
    idx = np.array(idx)
    ym = [(int(m) // 12, int(m) % 12 + 1) for m in month[idx]]
    rm = np.array([rm_all[m] for m in month[idx]])
    rds = [np.array([rd[m] for m in month[idx]]) for rd in rd_all]
    return idx, ym, rm, rds


def weights(idx, p, wfn, lag=1, rebal=None):
    """가중치 계열. rebal=k 이면 k개월마다만 갱신하고 사이는 고정."""
    w = np.asarray(wfn(p[idx - lag]), dtype=float)
    if rebal:
        out = w.copy()
        for t in range(1, len(w)):
            if t % rebal != 0:
                out[t] = out[t - 1]
        w = out
    return w


def accounts(w, rm, rd, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    r_rule = w * rd + (1.0 - w) * rm - cost * np.abs(w - prev)
    wbar = float(w.mean())
    r_cs = wbar * rd + (1.0 - wbar) * rm
    return r_rule, r_cs, wbar


def block_p(diff, n, block, reps, seed):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    bs = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, n - block + 1, nb)
        ii = np.concatenate([np.arange(a, a + block) for a in st])[:n]
        bs[k] = diff[ii].mean()
    return float((1 + int((bs <= 0).sum())) / (reps + 1)), bs


def evaluate(idx, ym, rm, rds, p, wfn, cost=COST, block=BLOCK, reps=REPS, seed=341204,
             lag=1, rebal=None):
    rd = np.mean(np.vstack(rds), axis=0)
    w = weights(idx, p, wfn, lag=lag, rebal=rebal)
    r_rule, r_cs, wbar = accounts(w, rm, rd, cost)
    n = len(r_rule)
    mdd_rule = D.mdd(r_rule)

    grid = np.arange(0.0, 1.0001, 0.001)
    mdds = np.array([D.mdd(g * rd + (1.0 - g) * rm) for g in grid])
    c_dd = float(grid[int(np.argmin(np.abs(mdds - mdd_rule)))])
    r_cdd = c_dd * rd + (1.0 - c_dd) * rm

    dsr = sr(r_rule) - sr(r_cs)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    bs = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, n - block + 1, nb)
        ii = np.concatenate([np.arange(s, s + block) for s in st])[:n]
        bs[k] = sr(r_rule[ii]) - sr(r_cs[ii])
    p_boot = float((1 + int((bs <= 0).sum())) / (reps + 1))

    half = n // 2
    d1 = sr(r_rule[:half]) - sr(r_cs[:half])
    d2 = sr(r_rule[half:]) - sr(r_cs[half:])

    cond = {"dsr_positive": bool(dsr > 0),
            "boot_p_below_05": bool(p_boot < .05),
            "halves_positive": bool(d1 > 0 and d2 > 0),
            "beats_dd_matched": bool(sr(r_rule) > sr(r_cdd))}
    core = cond["dsr_positive"] and cond["boot_p_below_05"]
    if core and cond["halves_positive"] and cond["beats_dd_matched"]:
        verdict = "정보 있음"
    elif core:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    return {
        "window_start": "%04d-%02d" % ym[0],
        "window_end": "%04d-%02d" % ym[-1],
        "n_months": int(n),
        "mean_w_def": wbar,
        "w_min": float(w.min()), "w_max": float(w.max()),
        "turnover": float(np.abs(np.diff(np.concatenate(([w[0]], w)))).mean()),
        "rule": {"sr": sr(r_rule), "cagr": D.cagr(r_rule), "mdd": mdd_rule,
                 "vol": float(r_rule.std(ddof=1))},
        "c_star": {"w": wbar, "sr": sr(r_cs), "cagr": D.cagr(r_cs), "mdd": D.mdd(r_cs)},
        "c_dd": {"w": c_dd, "sr": sr(r_cdd), "cagr": D.cagr(r_cdd), "mdd": D.mdd(r_cdd)},
        "mkt_buy_hold": {"sr": sr(rm), "cagr": D.cagr(rm), "mdd": D.mdd(rm)},
        "dsr": float(dsr),
        "boot": {"block": block, "reps": reps, "seed": seed, "p": p_boot,
                 "q05": float(np.quantile(bs, .05)), "q50": float(np.quantile(bs, .50))},
        "halves_dsr": [float(d1), float(d2)],
        "half_split_month": "%04d-%02d" % ym[half - 1],
        "conditions": cond,
        "verdict": verdict,
    }


def save(exp, out, extra=None):
    import json
    if extra:
        out = dict(out, **extra)
    out = dict({"experiment": exp}, **out)
    here = os.path.join(ROOT, "projects", "recession", "experiments", exp)
    with open(os.path.join(here, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return out
