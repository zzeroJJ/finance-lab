"""r006 자기검정 (§7). S 결합 검출력과 위양성.

위양성은 code/selftest_screen.py의 false_positive_r006 값을 그대로 인용한다.
여기서는 검출력을 잰다: 신호 하나를 이후 12개월 변동성의 5%를 설명하는 인공 변수로
바꾸고, S 결합(Holm 3)이 그 패밀리를 잡는 비율.
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
sys.path.insert(0, str(EXP / "r004"))
sys.path.insert(0, str(EXP / "r005"))
import run_batch as rb  # noqa: E402
from run_screen import targets  # noqa: E402

SEED = 20261116
REPS = 200
COMMON = "1993-01"
HORIZON = 12


def main():
    months, mi, r_mkt_all, r_rf_all, sig = rb.build_signals()
    lo = next(i for i, m in enumerate(months) if m >= COMMON)
    nfit = len(months) - lo - HORIZON
    X, names = {}, []
    for name, f, _t, _ in sig:
        seg = f[lo : lo + nfit]
        X[name] = (seg - seg.mean()) / seg.std(ddof=1)
        names.append(name)
    y = targets(r_mkt_all, lo, len(months) - 1)[1][:nfit]
    n = len(y)

    Y = np.empty((n, n))
    Y[0] = y
    for s in range(1, n):
        Y[s] = np.roll(y, s)
    Yc = Y - Y.mean(axis=1, keepdims=True)

    base_b, base_sd = [], []
    for nm in names:
        x = X[nm]
        xc = x - x.mean()
        denom = (xc * xc).sum()
        b = float((xc * (y - y.mean())).sum() / denom)
        nb = (Yc * xc[None, :]).sum(axis=1) / denom
        base_b.append(b)
        base_sd.append(nb.std(ddof=1))
    S_obs = float(np.mean(np.array(base_b) / np.array(base_sd)))

    rng = np.random.default_rng(SEED + 11)
    hits = 0
    shifts = []
    for _ in range(REPS):
        rho = np.sqrt(0.05)
        noise = rng.standard_normal(n)
        x_syn = rho * ((y - y.mean()) / y.std(ddof=1)) + np.sqrt(1 - rho**2) * noise
        x_syn = (x_syn - x_syn.mean()) / x_syn.std(ddof=1)
        Xs = dict(X)
        Xs[names[0]] = x_syn
        bs, sds = [], []
        for nm in names:
            x = Xs[nm]
            xc = x - x.mean()
            denom = (xc * xc).sum()
            b = float((xc * (y - y.mean())).sum() / denom)
            nb = (Yc * xc[None, :]).sum(axis=1) / denom
            bs.append(b)
            sds.append(nb[1:].std(ddof=1))
        S = float(np.mean(np.array(bs) / np.array(sds)))
        # 같은 이동에서 S_null
        S_null = np.zeros(n - 1)
        for k, nm in enumerate(names):
            x = Xs[nm]
            xc = x - x.mean()
            nb = (Yc * xc[None, :]).sum(axis=1)[1:] / (xc * xc).sum()
            S_null += nb / sds[k]
        S_null /= len(names)
        p = (1.0 + float((S_null >= S).sum())) / (1.0 + len(S_null))
        hits += p < 0.05
        shifts.append(S - S_obs)

    out = {
        "seed": SEED,
        "reps": REPS,
        "n": int(n),
        "S_obs_real": round(S_obs, 4),
        "injected_r2": 0.05,
        "mean_S_shift": round(float(np.mean(shifts)), 4),
        "S_null_sd_reference": 0.821,
        "detection_rate": hits / REPS,
        "note": "주입 신호 하나는 S를 1/7만 움직이지만, 신호 간 상관이 높아 SD(S)도 0.82로 작지 않다. 검출률과 MDE 공식(2.487×SD)이 어긋나면 공식이 보수적이라는 뜻이다.",
    }
    (HERE / "selftest.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
