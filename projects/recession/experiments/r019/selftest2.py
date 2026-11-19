"""r019 자기검정 2: 120개월 블록 재배치 세상에서 조건 A(ΔSR>0, 5분위>0, p<.05)가 참인 비율.

명목 .05 에서 .01~.08 이면 통과. 10년 블록 재배치는 경우의 수가 적어 거칠다.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "r016"))
import decade as D  # noqa: E402

REPS = 80
BOOT = 400
BLOCK = 120
SEED = 419331


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    full = D.seg_idx(ser, 0, 9999 * 12)
    n = len(full)
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLOCK))
    hits = 0
    dsrs = []
    for i in range(REPS):
        starts = rng.integers(0, n, nb)
        idx = np.concatenate([np.arange(s0, s0 + BLOCK) % n for s0 in starts])[:n]
        w2 = w.copy()
        w2[full] = w[full][np.sort(idx)]
        d = D.delta_sr(ser, w2, full)
        dsrs.append(float(d["dsr"]))
        boot = D.block_bootstrap(ser, w2, full, BOOT, BLOCK, seed=SEED + i)
        q05 = D.pct(boot, 5)
        p = (1 + int((boot <= 0.0).sum())) / (len(boot) + 1)
        if d["dsr"] > 0 and q05 > 0 and p < 0.05:
            hits += 1
    out = {"reps": REPS, "boot_per_rep": BOOT, "block": BLOCK,
           "false_positive_rate": hits / REPS,
           "dsr_mean": float(np.mean(dsrs)), "dsr_sd": float(np.std(dsrs, ddof=1)),
           "seed": SEED}
    with open(os.path.join(HERE, "selftest2.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
