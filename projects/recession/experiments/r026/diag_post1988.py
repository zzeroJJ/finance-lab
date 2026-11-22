"""r026 서술 부록: 1988-10~2026-09 구간만 따로 (판정 밖)."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "r016"))
import decade as D  # noqa: E402

sys.path.insert(0, HERE)   # r016 의 run.py 가 앞에 있어 이 폴더를 다시 앞으로
import run as R  # noqa: E402

LO = 1988 * 12 + 9
HI = 2026 * 12 + 8


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    idx = D.seg_idx(ser, LO, HI)
    rule = R.stats(ser, w, idx)
    cstar = float(w[idx].mean())
    st1 = R.stats(ser, np.full(len(w), cstar), idx)
    grid = np.round(np.arange(0.0, 1.0001, 0.005), 3)
    best = None
    for c in grid:
        st = R.stats(ser, np.full(len(w), c), idx, cost=0.0)
        d = abs(st["mdd"] - rule["mdd"])
        if best is None or d < best[0]:
            best = (d, float(c), st)
    _, c2, st2 = best
    out = {"window": D.ym_str(ser["month"][idx[0]]) + "~" + D.ym_str(ser["month"][idx[-1]]),
           "n": int(len(idx)), "rule": rule, "c_star": cstar, "c_star_stats": st1,
           "c_star2": c2, "c_star2_stats": st2,
           "dsr_vs_cstar": rule["sr"] - st1["sr"],
           "dsr_vs_cstar2": rule["sr"] - st2["sr"]}
    with open(os.path.join(HERE, "diag_post1988.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
