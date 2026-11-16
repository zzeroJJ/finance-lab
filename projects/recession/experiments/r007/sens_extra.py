"""r007 민감도 (판정 밖). W=12 고정, 상한·비용·부분표본 변형.

각 변형마다 모형 귀무 200회로 기계적 몫 중앙값을 다시 낸다.
"""
import json
from pathlib import Path

import importlib.util
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("rv", HERE / "run_vt.py")
rv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rv)

W = 12
NSIM = 200
VARIANTS = [
    ("cap2_cost10", 2.0, 0.0010, None),
    ("cap3_cost10", 3.0, 0.0010, None),
    ("nocap_cost10", 1e9, 0.0010, None),
    ("cap2_cost0", 2.0, 0.0, None),
    ("cap2_cost20", 2.0, 0.0020, None),
    ("cap2_cost10_post1950", 2.0, 0.0010, "1950-01"),
]


def build(cap, cost, start=None):
    ym, mkt, rf = rv.series()
    w0 = rv.sigma_hat(mkt, W)
    wt = rv.weights(w0, cap)
    keep = ~np.isnan(w0)
    if start:
        keep = keep & (np.array(ym) >= start)
    return w0, wt, keep, mkt, rf


def simulate_seed(seed, lam, sigma_m, cap, cost):
    rng = np.random.default_rng(seed)
    eps = rng.standard_normal(len(sigma_m))
    rm = lam * sigma_m + sigma_m * eps
    s = rv.sigma_hat(rm, W)
    wt = rv.weights(s, cap)
    ok = ~np.isnan(s)
    m, ww = rm[ok], wt[ok]
    turn = np.abs(np.diff(np.concatenate([[0.0], ww])))
    ex = lambda x: x.mean() / x.std(ddof=1) * np.sqrt(12.0)
    return ex(ww * m - cost * turn) - ex(m)


def main():
    ym, mkt, rf = rv.series()
    sr_bh_all = (mkt - rf)
    lam = sr_bh_all.mean() / sr_bh_all.std(ddof=1) * np.sqrt(12.0) / np.sqrt(12.0)
    out = {}
    for name, cap, cost, start in VARIANTS:
        s = rv.sigma_hat(mkt, W)
        wt = rv.weights(s, cap)
        keep = ~np.isnan(s)
        if start:
            keep = keep & (np.array(ym) >= start)
        m, rr, ww = mkt[keep], rf[keep], wt[keep]
        sigma_m = s[~np.isnan(s)] / np.sqrt(12.0)
        turn = np.abs(np.diff(np.concatenate([[0.0], ww])))
        rp = ww * m + (1.0 - ww) * rr - cost * turn
        ex = lambda x: x.mean() / x.std(ddof=1) * np.sqrt(12.0)
        dsr = ex(rp - rr) - ex(m - rr)
        null = np.array([simulate_seed(3100000 + i, lam, sigma_m, cap, cost) for i in range(NSIM)])
        med = float(np.median(null))
        out[name] = dict(n=int(keep.sum()), d_sr=float(dsr), null_med=med,
                         timing=float(dsr - med),
                         p_timing=float((1.0 + np.sum(null - med >= dsr - med)) / (1.0 + NSIM)),
                         mean_w=float(ww.mean()), max_w=float(min(ww.max(), cap)),
                         turnover=float(turn.mean()),
                         d_mdd=float(rv.stats(rp, rr)[1] - rv.stats(m, rr)[1]),
                         d_a=float((rv.stats(rp, rr)[2] - rv.stats(m, rr)[2]) * 100))
    return out


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
