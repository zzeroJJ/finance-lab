"""r019 자기검정: 120개월 블록 재배치 세상에서 조건 A 가 참인 비율."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "r016"))
import decade as D  # noqa: E402

REPS = 200
BLOCK = 120
SEED = 419119


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    full = D.seg_idx(ser, 0, 9999 * 12)
    n = len(full)
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLOCK))
    hits = 0
    rows = []
    for i in range(REPS):
        starts = rng.integers(0, n, nb)
        idx = np.concatenate([np.arange(s0, s0 + BLOCK) % n for s0 in starts])[:n]
        idx = np.sort(idx)
        w2 = w[full][idx]
        d = D.delta_sr(ser, _expand(w2, full, w), full)
        rows.append(float(d["dsr"]))
        if d["dsr"] > 0:
            hits += 1
    out = {"reps": REPS, "block": BLOCK, "share_positive": hits / REPS,
           "q05": D.pct(np.array(rows), 5), "q95": D.pct(np.array(rows), 95),
           "mean": float(np.mean(rows)), "seed": SEED}
    with open(os.path.join(HERE, "selftest.json"), "w") as fh:
        json.dump(out, fh, indent=2)
    print(json.dumps(out, indent=2))


def _expand(w2, full, w):
    """전체 길이 배열로 되돌린다(구간 밖은 원래 가중치)."""
    out = w.copy()
    out[full] = w2
    return out


if __name__ == "__main__":
    main()
