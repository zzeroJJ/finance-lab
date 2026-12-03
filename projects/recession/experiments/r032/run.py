"""r032: EBP를 더한 낙폭 90분위 예측 (증분, 표본 밖 핀볼 손실).

사전등록 projects/recession/prereg.md ## r032. 판정 전에 잠근 문턱만 쓴다.
y_t = 향후 12개월 B0 최대낙폭(%). M1 = 절편 + F1(vol12, ddpeak).
M2 = M1 + F2(spread, cape, dunemp, ipyoy). M3 = M2 + F3(ebp).
분위 예측 q̂ = x'β̂ + ê_90(학습창 잔차 90분위). 판정량 f = 1 - PL3/PL2, τ=0.90.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
R27 = os.path.join(ROOT, "projects", "recession", "experiments", "r027")
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, R27)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = load("r027run", os.path.join(R27, "run.py"))

MIN_TRAIN = 240
TAU = 0.90
BLOCK = 18
REPS = 2000
SEED = 303203
ORIGIN_START = "1993-01"
ORIGIN_END = "2024-09"


def mk(code):
    y, m = code.split("-")
    return int(y) * 12 + int(m) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def pinball(y, q, tau=TAU):
    u = y - q
    return np.where(u >= 0, tau * u, (tau - 1.0) * u)


def fit_q(y, X, tau=TAU):
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    return b, float(np.quantile(e, tau))


def read_ebp(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 3 or not c[2]:
                continue
            try:
                y, mo = c[0].split("-")[:2]
                out[int(y) * 12 + int(mo) - 1] = float(c[2])
            except ValueError:
                continue
    return out


def build():
    d = R27RUN.build()
    idx = d["idx"]
    month = d["month"][idx]
    y = d["y"][idx]
    F1 = np.column_stack([d["vol12"][idx], d["ddpeak"][idx]])
    F2 = np.column_stack([d["spread"][idx], d["cape"][idx], d["dunemp"][idx], d["ipyoy"][idx]])
    ebp_raw = read_ebp(os.path.join(RAW, "ebp_fed_m.csv"))
    ebp = np.array([ebp_raw.get(int(m), np.nan) for m in month])
    return month, y, F1, F2, ebp


def main():
    month, y, F1, F2, ebp = build()
    ok = np.isfinite(ebp)
    month, y, F1, F2, ebp = month[ok], y[ok], F1[ok], F2[ok], ebp[ok]
    n = len(y)
    one = np.ones((n, 1))
    X1 = np.column_stack([one, F1])
    X2 = np.column_stack([one, F1, F2])
    X3 = np.column_stack([one, F1, F2, ebp])

    k0, k1 = mk(ORIGIN_START), mk(ORIGIN_END)
    origins = [i for i in range(n) if k0 <= month[i] <= k1 and i >= MIN_TRAIN]
    L = {"M0": [], "M1": [], "M2": [], "M3": []}
    ys, q1, q2, q3 = [], [], [], []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        q0 = float(np.quantile(ytr, TAU))
        b1, e1 = fit_q(ytr, X1[tr])
        b2, e2 = fit_q(ytr, X2[tr])
        b3, e3 = fit_q(ytr, X3[tr])
        p1 = float(X1[i] @ b1) + e1
        p2 = float(X2[i] @ b2) + e2
        p3 = float(X3[i] @ b3) + e3
        L["M0"].append(float(pinball(y[i], q0)))
        L["M1"].append(float(pinball(y[i], p1)))
        L["M2"].append(float(pinball(y[i], p2)))
        L["M3"].append(float(pinball(y[i], p3)))
        ys.append(y[i])
        q1.append(p1)
        q2.append(p2)
        q3.append(p3)

    L0 = np.array(L["M0"])
    L1 = np.array(L["M1"])
    L2 = np.array(L["M2"])
    L3 = np.array(L["M3"])
    ys = np.array(ys)
    q1, q2, q3 = np.array(q1), np.array(q2), np.array(q3)

    f = 1.0 - L3.mean() / L2.mean()
    f0 = 1.0 - L3.mean() / L0.mean()
    f2 = 1.0 - L2.mean() / L0.mean()

    m = len(L3)
    nb = int(np.ceil(m / BLOCK))
    rng = np.random.default_rng(SEED)
    fs = np.empty(REPS)
    d = L3 - L2
    for r in range(REPS):
        starts = rng.integers(0, m - BLOCK + 1, nb)
        ii = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:m]
        fs[r] = -d[ii].mean() / L2[ii].mean()
    p_boot = float(np.mean(fs <= 0.0))

    half = m // 2
    fh = [1.0 - L3[:half].mean() / L2[:half].mean(),
          1.0 - L3[half:].mean() / L2[half:].mean()]
    fh0 = [1.0 - L3[:half].mean() / L0[:half].mean(),
           1.0 - L3[half:].mean() / L0[half:].mean()]

    cond = {
        "f_positive": bool(f > 0),
        "boot_p_below_05": bool(p_boot < .05),
        "halves_positive": bool(all(v > 0 for v in fh)),
        "f0_positive": bool(f0 > 0),
    }
    core = cond["f_positive"] and cond["f0_positive"]
    soft = cond["boot_p_below_05"] and cond["halves_positive"]
    if core and soft:
        verdict = "정보 있음"
    elif core:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    out = {
        "experiment": "r032",
        "tau": TAU,
        "origin_start": ym(int(month[origins[0]])),
        "origin_end": ym(int(month[origins[-1]])),
        "n_origins": int(m),
        "n_origins_planned": 381,
        "train_min": MIN_TRAIN,
        "train_max": int(origins[-1]),
        "sample_start": ym(int(month[0])),
        "sample_end": ym(int(month[-1])),
        "window_end_target": ym(int(month[-1]) + 12),
        "y_mean_eval": float(ys.mean()),
        "y_q90_eval": float(np.quantile(ys, TAU)),
        "pinball_M0": float(L0.mean()),
        "pinball_M1": float(L1.mean()),
        "pinball_M2": float(L2.mean()),
        "pinball_M3": float(L3.mean()),
        "f": float(f),
        "f0": float(f0),
        "f2": float(f2),
        "boot": {"block": BLOCK, "reps": REPS, "seed": SEED, "p": p_boot,
                 "q05": float(np.quantile(fs, .05)), "q50": float(np.quantile(fs, .50))},
        "halves_f": [float(v) for v in fh],
        "halves_f0": [float(v) for v in fh0],
        "half_split_month": ym(int(month[origins[half]])),
        "coverage_M1": float(np.mean(ys <= q1)),
        "coverage_M2": float(np.mean(ys <= q2)),
        "coverage_M3": float(np.mean(ys <= q3)),
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as fh_:
        json.dump(out, fh_, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
