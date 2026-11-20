"""r021 자기검정: 36개월 블록 재배치 세상에서 조건 A(ΔSR>0, 5분위>0, p<.05)가 참인 비율.

사전등록 §5. 명목 .05 에서 .01~.08이면 통과.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run as R  # noqa: E402

REPS = 60
BOOT = 300
BLOCK = 36
SEED = 421337


def main():
    months, px, x, cash = R.build()
    f = R.signal(px)
    w = R.weights(f)
    valid = ~np.isnan(x) & ~np.isnan(f)
    start = int(np.argmax(valid))
    w2, x2, c2 = w[start:], x[start:], cash[start:]
    r0, v0 = R.account(w2, x2, c2)
    b0 = (c2 + np.nan_to_num(x2))[v0]
    rng = np.random.default_rng(SEED)
    n = len(r0)
    hits = 0
    dsrs = []
    for i in range(REPS):
        idx = np.sort(R.blocks(n, BLOCK, rng))
        w3 = w2[idx]
        r, v = R.account(w3, x2, c2)
        b = (c2 + np.nan_to_num(x2))[v]
        dsr = R.sr(r) - R.sr(b)
        dsrs.append(float(dsr))
        boot = R.boot_dsr(w3, x2, c2, reps=BOOT, block=BLOCK, seed=SEED + i)
        q05 = float(np.percentile(boot, 5))
        p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))
        if dsr > 0 and q05 > 0 and p < 0.05:
            hits += 1
    out = {"reps": REPS, "boot_per_rep": BOOT, "block": BLOCK,
           "false_positive_rate": hits / REPS,
           "null_dsr_mean": float(np.mean(dsrs)),
           "null_dsr_sd": float(np.std(dsrs, ddof=1)),
           "seed": SEED}
    with open(os.path.join(HERE, "selftest.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
