"""r034: 낙폭 90분위 예측으로 방어주 비중만 바꾸는 규칙 (현금 0, 주식 노출 100%).

사전등록 projects/recession/prereg.md ## r034.
신호 q̂은 r030 전개창 90분위 예측. p = 직전까지 q̂의 경험 백분위.
w_def,t = clip(0.5 + 0.8*(p_{t-1} - 0.5), 0.1, 0.9), 나머지는 SPY.
대조 1: c* = 같은 평균 방어 비중 상시. 대조 2: c** = 같은 낙폭을 내는 상시 방어 비중.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
R27 = os.path.join(ROOT, "projects", "recession", "experiments", "r027")
R30 = os.path.join(ROOT, "projects", "recession", "experiments", "r030")
R16 = os.path.join(ROOT, "projects", "recession", "experiments", "r016")
SECT = os.path.join(ROOT, "data", "raw", "sector_spdr_1d_20261113")
sys.path.insert(0, R16)

import decade as D  # noqa: E402

MIN_TRAIN = 240
COST = 0.1
BLOCK = 60
BOOT = 2000
SEED = 341204
START_K = D.mk("1999-01-01")


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = load("r027run", os.path.join(R27, "run.py"))
R30RUN = load("r030run", os.path.join(R30, "run.py"))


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
    return keys, np.array([last[k] for k in keys])


def month_returns(keys, px):
    out = {}
    for i in range(1, len(keys)):
        if px[i - 1] > 0:
            out[keys[i]] = 100.0 * (px[i] / px[i - 1] - 1.0)
    return out


def ret_of(path):
    return month_returns(*monthly_px(path))


def q_series():
    d = R27RUN.build()
    month = d["month"]
    y = d["y"]
    one = np.ones((len(month), 1))
    X2 = np.column_stack([one, d["vol12"], d["ddpeak"], d["spread"], d["cape"],
                          d["dunemp"], d["ipyoy"]])
    fin = np.isfinite(y) & np.isfinite(X2).all(1)
    q = np.full(len(month), np.nan)
    for i in range(len(month)):
        tr = fin & (np.arange(len(month)) < i)
        if tr.sum() < MIN_TRAIN or not np.isfinite(X2[i]).all():
            continue
        b, e = R30RUN.fit_q(y[tr], X2[tr])
        q[i] = float(X2[i] @ b) + e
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


def main():
    month, q = q_series()
    p = pct_rank_prev(q)
    rm_all = ret_of(os.path.join(ROOT, "data", "raw", "spy_yahoo_1d.csv"))
    rd_all = ret_of(os.path.join(SECT, "XLP.csv"))

    idx = [i for i, m in enumerate(month)
           if i > 0 and np.isfinite(p[i - 1]) and m >= START_K
           and m in rm_all and m in rd_all]
    idx = np.array(idx)
    ym = [(int(m) // 12, int(m) % 12 + 1) for m in month[idx]]
    n = len(idx)

    w = np.clip(0.5 + 0.8 * (p[idx - 1] - 0.5), 0.1, 0.9)
    rm = np.array([rm_all[m] for m in month[idx]])
    rd = np.array([rd_all[m] for m in month[idx]])

    prev = np.concatenate(([0.5], w[:-1]))
    r_rule = w * rd + (1.0 - w) * rm - COST * np.abs(w - prev)
    wbar = float(w.mean())
    r_cs = wbar * rd + (1.0 - wbar) * rm
    mdd_rule = D.mdd(r_rule)

    grid = np.arange(0.0, 1.0001, 0.001)
    mdds = np.array([D.mdd(g * rd + (1.0 - g) * rm) for g in grid])
    c_dd = float(grid[int(np.argmin(np.abs(mdds - mdd_rule)))])
    r_cdd = c_dd * rd + (1.0 - c_dd) * rm

    dsr = sr(r_rule) - sr(r_cs)
    nb = int(np.ceil(n / BLOCK))
    rng = np.random.default_rng(SEED)
    bs = np.empty(BOOT)
    for k in range(BOOT):
        st = rng.integers(0, n - BLOCK + 1, nb)
        ii = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        bs[k] = sr(r_rule[ii]) - sr(r_cs[ii])
    p_boot = float((1 + int((bs <= 0).sum())) / (BOOT + 1))

    half = n // 2
    d1 = sr(r_rule[:half]) - sr(r_cs[:half])
    d2 = sr(r_rule[half:]) - sr(r_cs[half:])

    cond = {
        "dsr_positive": bool(dsr > 0),
        "boot_p_below_05": bool(p_boot < .05),
        "halves_positive": bool(d1 > 0 and d2 > 0),
        "beats_dd_matched": bool(sr(r_rule) > sr(r_cdd)),
    }
    core = cond["dsr_positive"] and cond["boot_p_below_05"]
    if core and cond["halves_positive"] and cond["beats_dd_matched"]:
        verdict = "정보 있음"
    elif core:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    out = {
        "experiment": "r034",
        "window_start": "%04d-%02d" % ym[0],
        "window_end": "%04d-%02d" % ym[-1],
        "n_months": int(n),
        "mean_w_def": wbar,
        "w_min": float(w.min()),
        "w_max": float(w.max()),
        "turnover": float(np.abs(np.diff(np.concatenate(([0.5], w)))).mean()),
        "rule": {"sr": sr(r_rule), "cagr": D.cagr(r_rule), "mdd": mdd_rule,
                 "vol": float(r_rule.std(ddof=1))},
        "c_star": {"w": wbar, "sr": sr(r_cs), "cagr": D.cagr(r_cs), "mdd": D.mdd(r_cs)},
        "c_dd": {"w": c_dd, "sr": sr(r_cdd), "cagr": D.cagr(r_cdd), "mdd": D.mdd(r_cdd)},
        "spy_buy_hold": {"sr": sr(rm), "cagr": D.cagr(rm), "mdd": D.mdd(rm)},
        "dsr": float(dsr),
        "boot": {"block": BLOCK, "reps": BOOT, "seed": SEED, "p": p_boot,
                 "q05": float(np.quantile(bs, .05)), "q50": float(np.quantile(bs, .50))},
        "halves_dsr": [float(d1), float(d2)],
        "half_split_month": "%04d-%02d" % ym[half - 1],
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
