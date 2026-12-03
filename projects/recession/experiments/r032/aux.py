"""r032 판정 밖 분해(aux).

사전등록 prereg.md ## r032 §4. 판정 문턱과 판정량은 손대지 않는다.
1) 같은 원점 창(1993-01~2024-09)에서 r030의 거시 증분(f2)을 다시 계산해 EBP 증분(f)과 나란히 본다.
2) EBP만 넣은 모형(M1+EBP)의 증분.
3) 수준 고정·재중심 분해: EBP가 포괄률을 낮춰 손실을 줄인 것인지.
"""
import importlib.util
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
spec = importlib.util.spec_from_file_location("r32", os.path.join(HERE, "run.py"))
R32 = importlib.util.module_from_spec(spec)
sys.modules["r32"] = R32
spec.loader.exec_module(R32)

def load_r030():
    r27 = os.path.join(R32.ROOT, "projects", "recession", "experiments", "r027")
    path = os.path.join(os.path.dirname(HERE), "r030", "run.py")
    spec = importlib.util.spec_from_file_location("r030run", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["r030run"] = mod
    spec.loader.exec_module(mod)
    return mod


def main():
    R30 = load_r030()
    month, y, F1, F2, ebp = R32.build()
    ok = np.isfinite(ebp)
    month, y, F1, F2, ebp = month[ok], y[ok], F1[ok], F2[ok], ebp[ok]
    n = len(y)
    one = np.ones((n, 1))
    X1 = np.column_stack([one, F1])
    X2 = np.column_stack([one, F1, F2])
    X3 = np.column_stack([one, F1, F2, ebp])
    X1e = np.column_stack([one, F1, ebp])

    k0, k1 = R32.mk("1993-01"), R32.mk("2024-09")
    origins = [i for i in range(n) if k0 <= month[i] <= k1 and i >= R32.MIN_TRAIN]

    L = {k: [] for k in ("M0", "M1", "M2", "M3", "M1e")}
    ys, q1, q2, q3 = [], [], [], []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        q0 = float(np.quantile(ytr, R32.TAU))
        b1, e1 = R32.fit_q(ytr, X1[tr])
        b2, e2 = R32.fit_q(ytr, X2[tr])
        b3, e3 = R32.fit_q(ytr, X3[tr])
        be, ee = R32.fit_q(ytr, X1e[tr])
        p1 = float(X1[i] @ b1) + e1
        p2 = float(X2[i] @ b2) + e2
        p3 = float(X3[i] @ b3) + e3
        pe = float(X1e[i] @ be) + ee
        L["M0"].append(float(R32.pinball(y[i], q0)))
        L["M1"].append(float(R32.pinball(y[i], p1)))
        L["M2"].append(float(R32.pinball(y[i], p2)))
        L["M3"].append(float(R32.pinball(y[i], p3)))
        L["M1e"].append(float(R32.pinball(y[i], pe)))
        ys.append(y[i])
        q1.append(p1)
        q2.append(p2)
        q3.append(p3)

    ys = np.array(ys)
    q1, q2, q3 = np.array(q1), np.array(q2), np.array(q3)
    M0, M1, M2, M3, M1e = (np.array(L[k]) for k in ("M0", "M1", "M2", "M3", "M1e"))

    # 1) 같은 창에서 거시 증분(f2)과 EBP 증분(f) 비교
    f2 = 1.0 - M2.mean() / M1.mean()
    f = 1.0 - M3.mean() / M2.mean()
    f0 = 1.0 - M3.mean() / M0.mean()
    fe = 1.0 - M1e.mean() / M1.mean()

    # 2) 수준 고정: M2 기울기 + M1 잔차 분위
    b2_fixed, e2_fixed = R32.fit_q(y[:origins[0]], X2[:origins[0]])
    # 각 원점별로 M3의 기울기만 M2에 적용한 수준 고정 처리는 아래에서 직접 계산
    L_fixed = []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        b3, _ = R32.fit_q(ytr, X3[tr])
        b2, e2 = R32.fit_q(ytr, X2[tr])
        # M3 기울기 + M2 잔차 분위
        p = float(X3[i] @ b3) + e2
        L_fixed.append(float(R32.pinball(y[i], p)))
    L_fixed = np.array(L_fixed)
    f_fixed = 1.0 - L_fixed.mean() / M2.mean()

    # 3) 같은 포괄률로 재중심: M2와 M3의 평균 예측 차이를 M3에 더해 포괄률을 M2에 맞춤
    shift = float(q2.mean() - q3.mean())
    L_re = np.array([float(R32.pinball(ys[j], q3[j] + shift)) for j in range(len(ys))])
    f_re = 1.0 - L_re.mean() / M2.mean()

    out = {
        "note": "판정 밖 분해. 문턱과 판정량은 r032 run.py 그대로다.",
        "n_origins": len(origins),
        "origin_start": R32.ym(int(month[origins[0]])),
        "origin_end": R32.ym(int(month[origins[-1]])),
        "same_window_macro_increment_f2": float(f2),
        "same_window_ebp_increment_f": float(f),
        "f0_M3_vs_constant": float(f0),
        "ebp_only_increment_f_M1e_vs_M1": float(fe),
        "level_fixed_f": float(f_fixed),
        "recentered_f": float(f_re),
        "pinball": {"M0": float(M0.mean()), "M1": float(M1.mean()), "M2": float(M2.mean()),
                    "M3": float(M3.mean()), "M1_plus_EBP": float(M1e.mean())},
        "coverage": {"M1": float(np.mean(ys <= q1)), "M2": float(np.mean(ys <= q2)),
                     "M3": float(np.mean(ys <= q3))},
        "mean_prediction": {"M1": float(q1.mean()), "M2": float(q2.mean()), "M3": float(q3.mean())},
        "corr_ebp_y": float(np.corrcoef(ebp[origins], ys)[0, 1]),
    }

    # 4) 구간 분해(판정 밖): 어느 시기에 개선이 몰려 있는가
    mo = month[origins]
    periods = [("1993-1999", "1993-01", "1999-12"), ("2000-2007Q3", "2000-01", "2007-09"),
               ("2007Q4-2009Q4", "2007-10", "2009-12"), ("2010-2019", "2010-01", "2019-12"),
               ("2020-2024Q3", "2020-01", "2024-09")]
    per = {}
    for lbl, a, b in periods:
        m = (mo >= R32.mk(a)) & (mo <= R32.mk(b))
        if m.sum() == 0:
            per[lbl] = {"n": 0}
            continue
        per[lbl] = {"n": int(m.sum()),
                    "f": float(1.0 - M3[m].mean() / M2[m].mean()),
                    "mean_loss_diff": float(M3[m].mean() - M2[m].mean()),
                    "ebp_mean": float(ebp[origins][m].mean()),
                    "y_mean": float(ys[m].mean())}
    out["period_decomposition"] = per

    # 5) EBP 기울기 기여만(수준 고정): M2 예측 + β_ebp·ebp
    Lslope = []
    for i in origins:
        tr = slice(0, i)
        ytr = y[tr]
        b2, e2 = R32.fit_q(ytr, X2[tr])
        b3, _ = R32.fit_q(ytr, X3[tr])
        p2 = float(X2[i] @ b2) + e2
        Lslope.append(float(R32.pinball(y[i], p2 + float(b3[-1]) * float(ebp[i]))))
    Lslope = np.array(Lslope)
    out["slope_only_f"] = float(1.0 - Lslope.mean() / M2.mean())

    with open(os.path.join(HERE, "aux.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
