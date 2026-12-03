"""r030: 낙폭의 조건부 90분위 예측 (꼬리, 표본 밖 핀볼 손실).

사전등록 projects/recession/prereg.md ## r030. 판정 전에 잠근 문턱만 쓴다.
y_t = 향후 12개월 B0 최대낙폭(%). M1 = 절편 + F1(vol12, ddpeak). M2 = M1 + F2(spread, cape, dunemp, ipyoy).
분위 예측 q̂ = x'β̂ + ê_90(학습창 잔차 90분위). 판정량 f = 1 - PL2/PL1, τ=0.90.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
R27 = os.path.join(ROOT, "projects", "recession", "experiments", "r027")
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
SEED = 301203
ORIGIN_START = "1970-01"
ORIGIN_END = "2024-09"


def mk(code):
    y, m = code.split("-")
    return int(y) * 12 + int(m) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def pinball(y, q, tau=TAU):
    u = y - q
    return np.where(u >= 0, tau * u, (tau - 1.0) * u)


def fit_q(y, X):
    """절편 포함 OLS, 잔차의 tau 분위. 반환 (beta, e_tau)."""
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    e = y - X @ b
    return b, float(np.quantile(e, TAU))


def q_pred(y, X, x_new):
    b, e = fit_q(y, X)
    return float(x_new @ b), e


def build():
    d = R27RUN.build()
    idx = d["idx"]
    month = d["month"][idx]
    y = d["y"][idx]
    F1 = np.column_stack([d["vol12"][idx], d["ddpeak"][idx]])
    F2 = np.column_stack([d["spread"][idx], d["cape"][idx], d["dunemp"][idx], d["ipyoy"][idx]])
    return month, y, F1, F2


def main():
    month, y, F1, F2 = build()
    n = len(y)
    one = np.ones((n, 1))
    X1 = np.column_stack([one, F1])
    X2 = np.column_stack([one, F1, F2])

    k0, k1 = mk(ORIGIN_START), mk(ORIGIN_END)
    origins = [i for i in range(n) if k0 <= month[i] <= k1 and i >= MIN_TRAIN]
    losses = {"M0": [], "M1": [], "M2": []}
    ys, q1, q2 = [], [], []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        # M0: 상수 분위
        q0 = float(np.quantile(ytr, TAU))
        # M1, M2: 회귀 + 잔차 분위
        b1, e1 = fit_q(ytr, X1[tr])
        b2, e2 = fit_q(ytr, X2[tr])
        p1 = float(X1[i] @ b1) + e1
        p2 = float(X2[i] @ b2) + e2
        losses["M0"].append(float(pinball(y[i], q0)))
        losses["M1"].append(float(pinball(y[i], p1)))
        losses["M2"].append(float(pinball(y[i], p2)))
        ys.append(y[i])
        q1.append(p1)
        q2.append(p2)

    L0 = np.array(losses["M0"])
    L1 = np.array(losses["M1"])
    L2 = np.array(losses["M2"])
    ys = np.array(ys)
    q1 = np.array(q1)
    q2 = np.array(q2)

    f = 1.0 - L2.mean() / L1.mean()
    f0 = 1.0 - L2.mean() / L0.mean()
    f1 = 1.0 - L1.mean() / L0.mean()

    # 블록 부트스트랩: 원점별 핀볼 손실을 18개월 블록으로 재표집
    m = len(L2)
    nb = int(np.ceil(m / BLOCK))
    rng = np.random.default_rng(SEED)
    fs = np.empty(REPS)
    d = L2 - L1
    for r in range(REPS):
        starts = rng.integers(0, m - BLOCK + 1, nb)
        ii = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:m]
        fs[r] = -d[ii].mean() / L1[ii].mean()
    p_boot = float(np.mean(fs <= 0.0))

    # 반쪽 분할
    half = m // 2
    fh = [1.0 - L2[:half].mean() / L1[:half].mean(),
          1.0 - L2[half:].mean() / L1[half:].mean()]
    fh0 = [1.0 - L2[:half].mean() / L0[:half].mean(),
           1.0 - L2[half:].mean() / L0[half:].mean()]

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
        "experiment": "r030",
        "tau": TAU,
        "origin_start": ym(month[origins[0]]),
        "origin_end": ym(month[origins[-1]]),
        "n_origins": int(m),
        "train_min": MIN_TRAIN,
        "train_max": int(origins[-1]),
        "sample_start": ym(month[0]),
        "sample_end": ym(month[-1]),
        "window_end_target": ym(int(month[-1]) + 12),
        "y_mean_eval": float(ys.mean()),
        "y_q90_eval": float(np.quantile(ys, TAU)),
        "pinball_M0": float(L0.mean()),
        "pinball_M1": float(L1.mean()),
        "pinball_M2": float(L2.mean()),
        "f": float(f),
        "f0": float(f0),
        "f1": float(f1),
        "boot": {"block": BLOCK, "reps": REPS, "seed": SEED, "p": p_boot,
                 "q05": float(np.quantile(fs, .05)), "q50": float(np.quantile(fs, .50))},
        "halves_f": [float(v) for v in fh],
        "halves_f0": [float(v) for v in fh0],
        "half_split_month": ym(int(month[origins[half]])),
        "coverage_M1": float(np.mean(ys <= q1)),
        "coverage_M2": float(np.mean(ys <= q2)),
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh_:
        json.dump(out, fh_, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
