"""r030 부록(판정 밖): 90분위 개선이 수준 이동에서 온 것인지 기울기 정보에서 온 것인지 분해한다.

- `level`: 두 모형의 예측 수준을 같게 맞춘다(M2에 M1의 잔차 90분위를 쓴다).
- `recal`: 각 모형 예측을 표본 밖에서 같은 포괄률(0.893)로 재중심한다.
사전등록 문턱은 건드리지 않는다. 판정은 run.py의 result.json이 정본이다.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("r030run", os.path.join(HERE, "run.py"))
R = importlib.util.module_from_spec(spec)
sys.modules["r030run"] = R
spec.loader.exec_module(R)

TAU = R.TAU


def main():
    month, y, F1, F2 = R.build()
    n = len(y)
    one = np.ones((n, 1))
    X1 = np.column_stack([one, F1])
    X2 = np.column_stack([one, F1, F2])

    k0, k1 = R.mk(R.ORIGIN_START), R.mk(R.ORIGIN_END)
    origins = [i for i in range(n) if k0 <= month[i] <= k1 and i >= R.MIN_TRAIN]

    q1, q2, q2s, ys = [], [], [], []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        b1, e1 = R.fit_q(ytr, X1[tr])
        b2, e2 = R.fit_q(ytr, X2[tr])
        q1.append(float(X1[i] @ b1) + e1)
        q2.append(float(X2[i] @ b2) + e2)
        q2s.append(float(X2[i] @ b2) + e1)   # 기울기는 M2, 수준은 M1
        ys.append(y[i])

    q1, q2, q2s, ys = map(np.array, (q1, q2, q2s, ys))
    L1 = R.pinball(ys, q1).mean()
    L2 = R.pinball(ys, q2).mean()
    L2s = R.pinball(ys, q2s).mean()

    # 같은 포괄률(둘 중 큰 쪽)로 재중심
    cov1, cov2 = float(np.mean(ys <= q1)), float(np.mean(ys <= q2))
    target = max(cov1, cov2)

    def recenter(qx, yv, want):
        lo, hi = -50.0, 80.0
        for _ in range(80):
            mid = (lo + hi) / 2.0
            if np.mean(yv <= qx + mid) < want:
                lo = mid
            else:
                hi = mid
        return qx + (lo + hi) / 2.0

    q1r = recenter(q1, ys, target)
    q2r = recenter(q2, ys, target)
    L1r = R.pinball(ys, q1r).mean()
    L2r = R.pinball(ys, q2r).mean()

    out = {
        "appendix": "r030 판정 밖 분해",
        "mean_q1": float(q1.mean()),
        "mean_q2": float(q2.mean()),
        "coverage_M1": cov1,
        "coverage_M2": cov2,
        "pinball_M1": float(L1),
        "pinball_M2": float(L2),
        "f_level_held": float(1.0 - L2s / L1),
        "pinball_M2_level_held": float(L2s),
        "recenter_target_coverage": target,
        "f_recentered": float(1.0 - L2r / L1r),
        "pinball_M1_recentered": float(L1r),
        "pinball_M2_recentered": float(L2r),
        "mean_q1_recentered": float(q1r.mean()),
        "mean_q2_recentered": float(q2r.mean()),
    }
    with open(os.path.join(HERE, "aux.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
