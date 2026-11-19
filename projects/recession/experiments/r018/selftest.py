"""r018 자기검정: 신호와 무관한 노출 계열에서 조건 A가 참으로 나오는 비율.

사전등록 §4. 명목 .05에서 .02~.08이면 통과.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from run import BLOCK, account, bootstrap_ci, build, rearrangement_null, weights  # noqa: E402

REPS = 200
SEED = 771119


def main():
    months, f, x, rf = build()
    w = weights(f)
    rng = np.random.default_rng(SEED)
    hits = 0
    rows = []
    for i in range(REPS):
        # 신호를 60개월 순환 이동: 분포·자기상관은 그대로, 수익과의 정렬만 깬다.
        shift = 60 + int(rng.integers(0, 60))
        w_s = np.roll(w, shift)
        obs, null = rearrangement_null(w_s, x, rf, k=300, seed=SEED + i)
        p_null = float((1 + int(np.sum(null >= obs))) / (1 + len(null)))
        lo, _ = bootstrap_ci(w_s, x, rf, k=400, seed=SEED + 1000 + i)
        ok = bool(obs > 0 and lo > 0 and p_null < 0.05)
        hits += int(ok)
        rows.append({"i": i, "shift": shift, "delta_sr": obs, "p": p_null, "lo": lo, "A": ok})
    out = {"reps": REPS, "false_positive_rate": hits / REPS, "seed": SEED, "rows": rows}
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "selftest.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps({k: v for k, v in out.items() if k != "rows"}, indent=2))


if __name__ == "__main__":
    main()
