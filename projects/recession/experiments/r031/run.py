"""r031: 낙폭 90분위 예측을 노출 규칙으로 (기계적 몫 검사).

사전등록 projects/recession/prereg.md ## r031.
w_t = 1 - 0.8 * p_{t-1}, p = q̂의 전개창 경험 백분위. q̂은 r030 전개창 예측.
대조 1: c* = 같은 평균 노출 상시. 대조 2: c** = 같은 낙폭을 내는 상시 노출.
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
sys.path.insert(0, R27)
sys.path.insert(0, R16)

import decade as D  # noqa: E402


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = load("r027run", os.path.join(R27, "run.py"))
R30RUN = load("r030run", os.path.join(R30, "run.py"))

MIN_TRAIN = 240
SLOPE = 0.8
W_MIN = 0.2
BLOCK = 120
BOOT = 2000
SEED = 261203


def q_series():
    """전개창 q̂(90분위, %)과 그 달의 개월 코드. 학습에는 y가 있는 행만 쓴다.

    r030 build는 판정 표본으로 잘라 돌려주므로, 전체 배열은 r027 build에서 직접 받는다.
    """
    d = R27RUN.build()
    month = d["month"]
    y = d["y"]
    F1 = np.column_stack([d["vol12"], d["ddpeak"]])
    F2 = np.column_stack([d["spread"], d["cape"], d["dunemp"], d["ipyoy"]])
    one = np.ones((len(month), 1))
    X2 = np.column_stack([one, F1, F2])
    fin = np.isfinite(y) & np.isfinite(X2).all(1)
    q = np.full(len(month), np.nan)
    for i in range(len(month)):
        tr = fin & (np.arange(len(month)) < i)
        if tr.sum() < MIN_TRAIN or not np.isfinite(X2[i]).all():
            continue
        b, e = R30RUN.fit_q(y[tr], X2[tr])
        q[i] = float(X2[i] @ b) + e
    return month, q


def weights(q):
    """w_t = 1 - 0.8 * p_{t-1}. p는 직전까지 q̂들의 경험 백분위."""
    n = len(q)
    w = np.full(n, np.nan)
    hist = []
    for i in range(n):
        if hist:
            prev = q[i - 1]
            if np.isfinite(prev):
                p = float(np.mean(np.array(hist) <= prev))
                w[i] = 1.0 - SLOPE * p
        if np.isfinite(q[i]):
            hist.append(q[i])
    return np.clip(w, W_MIN, 1.0)


def sr(r):
    return D.sharpe(r)


def drawdown_matched(ser, idx, target_mdd):
    """규칙과 같은 MDD를 내는 상시 노출을 이분 탐색으로 찾는다."""
    lo, hi = 0.0, 1.5
    for _ in range(60):
        mid = (lo + hi) / 2.0
        ww = np.full(len(ser["month"]), mid)
        r = D.rseries(ser, ww, idx)
        if D.mdd(r) > target_mdd:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2.0


def block_boot_dsr(r1, r2, block, reps, seed):
    n = len(r1)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, n - block + 1, nb)
        ii = np.concatenate([np.arange(s, s + block) for s in st])[:n]
        out[k] = D.sharpe(r1[ii]) - D.sharpe(r2[ii])
    return out


def main():
    ser = D.load_us()
    month, q = q_series()
    assert np.array_equal(month, ser["month"]), "월 정렬 불일치"
    w = weights(q)

    ok = np.isfinite(w)
    idx = np.flatnonzero(ok)
    i0, i1 = int(idx[0]), int(idx[-1]) + 1
    idx = np.arange(i0, i1)
    ww = np.where(np.isfinite(w[idx]), w[idx], 1.0)

    full_w = np.ones(len(w))
    full_w[idx] = ww
    r_rule = D.rseries(ser, full_w, idx)

    wbar = float(ww.mean())
    c_star = np.full(len(w), wbar)
    r_cs = D.rseries(ser, c_star, idx)

    mdd_rule = D.mdd(r_rule)
    c_dd = drawdown_matched(ser, idx, mdd_rule)
    r_cdd = D.rseries(ser, np.full(len(w), c_dd), idx)

    dsr = sr(r_rule) - sr(r_cs)
    boot = block_boot_dsr(r_rule, r_cs, BLOCK, BOOT, SEED)
    p_boot = float((1 + int((boot <= 0).sum())) / (len(boot) + 1))

    half = len(idx) // 2
    h1 = np.arange(idx[0], idx[0] + half)
    h2 = np.arange(idx[0] + half, idx[-1])
    dsr_h = [sr(D.rseries(ser, full_w, h1)) - sr(D.rseries(ser, c_star, h1)),
             sr(D.rseries(ser, full_w, h2)) - sr(D.rseries(ser, c_star, h2))]

    cond = {
        "dsr_positive": bool(dsr > 0),
        "boot_p_below_05": bool(p_boot < .05),
        "halves_positive": bool(all(v > 0 for v in dsr_h)),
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
        "experiment": "r031",
        "window_start": D.ym_str(int(month[idx[0]])),
        "window_end": D.ym_str(int(month[idx[-1]])),
        "n_months": int(len(idx)),
        "mean_weight": wbar,
        "weight_min": float(ww.min()),
        "weight_max": float(ww.max()),
        "turnover_mean_abs": float(np.abs(np.diff(np.concatenate(([1.0], ww)))).mean()),
        "rule": {"sr": sr(r_rule), "cagr": D.cagr(r_rule), "mdd": mdd_rule,
                 "vol": float(r_rule.std(ddof=1))},
        "c_star": {"w": wbar, "sr": sr(r_cs), "cagr": D.cagr(r_cs), "mdd": D.mdd(r_cs)},
        "c_dd_matched": {"w": c_dd, "sr": sr(r_cdd), "cagr": D.cagr(r_cdd), "mdd": D.mdd(r_cdd)},
        "dsr": float(dsr),
        "boot": {"block": BLOCK, "reps": BOOT, "seed": SEED, "p": p_boot,
                 "q05": float(np.quantile(boot, .05)), "q50": float(np.quantile(boot, .50))},
        "halves_dsr": [float(v) for v in dsr_h],
        "half_split_month": D.ym_str(int(month[h1[-1]])),
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
