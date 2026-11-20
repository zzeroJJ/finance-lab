"""C019 자기검정 — 위양성률, 효과 주입 검출률, 누수 점검."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

N = 68
SD = 27.3
REPS = 200
B = 2000


def p_of(x, e, seed):
    r = R.NU * e * x
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(R.ANN))
    pb = float((R.boot_sr(r, B=B, seed=seed) >= sr).mean())
    pn = float((R.null_sr(r, B=B, seed=seed + 1) >= sr).mean())
    return max(pb, pn)


def main():
    out = {}
    rng = np.random.default_rng(20261120)
    # 1) 위양성: 프리미엄 0
    hits = 0
    for i in range(REPS):
        x = rng.normal(0, SD, N)
        e = rng.uniform(0, 1, N)
        if p_of(x, e, 900000 + i) < 0.05:
            hits += 1
    out["false_positive_rate"] = hits / REPS
    print("FP", out["false_positive_rate"])

    # 2) 효과 주입: 프리미엄 4·8 포인트
    for prem in (4, 8):
        hits = 0
        for i in range(REPS):
            x = prem + rng.normal(0, SD, N)
            e = rng.uniform(0.3, 1.0, N)
            if p_of(x, e, 910000 + i) < 0.05:
                hits += 1
        out[f"power_premium_{prem}"] = hits / REPS
        print("power", prem, out[f"power_premium_{prem}"])

    # 3) 누수 점검(실자료): e와 forward 실현변동의 상관
    dv, h1 = R.load()
    rvb, rvf = R.rv_pair(h1, R.H)
    d = R.windows(dv, rvb, rvf)
    e = (((d.K - d.RVb) / d.RVb) / R.C_SCALE).clip(0, 1)
    out["real"] = dict(
        corr_e_fwd_rv=float(np.corrcoef(e, d.RVf)[0, 1]),
        corr_e_bwd_rv=float(np.corrcoef(e, d.RVb)[0, 1]),
        corr_e_x=float(np.corrcoef(e, d.K - d.RVf ** 2 / d.K)[0, 1]),
        corr_e_K=float(np.corrcoef(e, d.K)[0, 1]),
        n=int(len(d)))
    # e를 한 칸 늦춘 값과의 비교(기계적 누수 확인)
    e_lag = e.shift(1).dropna()
    d_lag = d.iloc[1:]
    out["real"]["corr_e_lag1_x"] = float(np.corrcoef(e_lag, d_lag.K - d_lag.RVf ** 2 / d_lag.K)[0, 1])
    print("real", json.dumps(out["real"], ensure_ascii=False))

    (HERE / "selftest.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    print("saved")


if __name__ == "__main__":
    main()
