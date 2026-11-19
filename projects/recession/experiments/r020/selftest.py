"""r020 자기검정: 36개월 블록 재배치 세상에서 조건 A 가 참인 비율과 귀무 평균 DeltaSR."""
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
SEED = 420119


def main():
    months, sig, w, x, cash, counts = R.build()
    rng = np.random.default_rng(SEED)
    hits = 0
    rows = []
    for i in range(REPS):
        idx = np.sort(R.blocks(len(w), BLOCK, rng))
        w2 = w[idx]
        r = R.account(w2, x, cash)
        b0 = cash + x
        dsr = R.sr(r) - R.sr(b0)
        boot = R.boot_dsr(w2, x, cash, reps=BOOT, block=BLOCK, seed=SEED + i)
        q05 = float(np.percentile(boot, 5))
        p = (1 + int((boot <= 0.0).sum())) / (len(boot) + 1)
        rows.append(dsr)
        if dsr > 0 and q05 > 0 and p < 0.05:
            hits += 1
    out = {"reps": REPS, "boot_per_rep": BOOT, "block": BLOCK,
           "false_positive_rate": hits / REPS,
           "null_dsr_mean": float(np.mean(rows)), "null_dsr_sd": float(np.std(rows, ddof=1)),
           "seed": SEED}
    with open(os.path.join(HERE, "selftest.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
