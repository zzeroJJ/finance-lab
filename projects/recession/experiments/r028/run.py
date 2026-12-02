"""r028: r027 낙폭 예측의 표본 밖 검증 (전개창, Clark-West).

사전등록 projects/recession/prereg.md ## r028. 판정 전에 잠근 문턱만 쓴다.
y_t = 향후 12개월 B0 계좌 최대낙폭(%). M1 = 절편 + F1(vol12, ddpeak). M2 = M1 + F2(spread, cape, dunemp, ipyoy).
판정량 f = 1 - SSE2/SSE1, Clark-West 조정 MSPE 단측 HAC(18), 반쪽 둘 다 f > 0.
"""
import bisect
import importlib.util
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", "..", ".."))
R27 = os.path.join(ROOT, "projects", "recession", "experiments", "r027")
sys.path.insert(0, R27)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = load("r027run", os.path.join(R27, "run.py"))

MIN_TRAIN = 240
HAC = 18
ORIGIN_START = "1970-01"
ORIGIN_END = "2024-09"


def mk(code):
    """YYYY-MM -> 개월 코드."""
    y, m = code.split("-")
    return int(y) * 12 + int(m) - 1


def fit_predict(Xtr, ytr, Xte):
    """절편 포함 OLS. Xte는 (k, p) 또는 (p,)."""
    A = np.column_stack([np.ones(len(ytr)), Xtr])
    coef, *_ = np.linalg.lstsq(A, ytr, rcond=None)
    B = np.column_stack([np.ones(len(Xte)), Xte])
    return B @ coef


def nw_var(x, L=HAC):
    n = len(x)
    xd = x - x.mean()
    s = float(xd @ xd) / n
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        g = float(xd[l:] @ xd[:-l]) / n
        s += 2.0 * w * g
    return s


def cw_test(d):
    """Clark-West 조정 손실차 d의 평균 > 0 단측 검정(HAC)."""
    n = len(d)
    m = float(d.mean())
    se = math.sqrt(max(nw_var(d), 0.0) / n)
    t = m / se if se > 0 else float("nan")
    p = 0.5 * math.erfc(t / math.sqrt(2.0)) if np.isfinite(t) else float("nan")
    return {"mean": m, "t": t, "p": p, "se": se, "n": n}


def main():
    d = R27RUN.build()
    idx = d["idx"]
    month = d["month"]
    n = len(idx)
    y = d["y"][idx]
    F1 = np.column_stack([d["vol12"][idx], d["ddpeak"][idx]])
    F2 = np.column_stack([d["spread"][idx], d["cape"][idx], d["dunemp"][idx], d["ipyoy"][idx]])
    X1 = F1
    X2 = np.column_stack([F1, F2])

    ms = [int(month[i]) for i in idx]
    o0, o1 = mk(ORIGIN_START), mk(ORIGIN_END)
    origins = [j for j in range(n) if o0 <= ms[j] <= o1]

    rows = []
    for j in origins:
        cut = ms[j] - 12
        k = bisect.bisect_right(ms, cut)
        if k < MIN_TRAIN:
            continue
        ytr = y[:k]
        yhat0 = float(ytr.mean())
        yhat1 = float(fit_predict(X1[:k], ytr, X1[j:j + 1])[0])
        yhat2 = float(fit_predict(X2[:k], ytr, X2[j:j + 1])[0])
        rows.append((j, k, yhat0, yhat1, yhat2))

    jj = np.array([r[0] for r in rows])
    kk = np.array([r[1] for r in rows])
    yt = y[jj]
    e0 = yt - np.array([r[2] for r in rows])
    e1 = yt - np.array([r[3] for r in rows])
    e2 = yt - np.array([r[4] for r in rows])
    h1 = np.array([r[3] for r in rows])
    h2 = np.array([r[4] for r in rows])

    sse0 = float(e0 @ e0)
    sse1 = float(e1 @ e1)
    sse2 = float(e2 @ e2)
    f = 1.0 - sse2 / sse1
    f0 = 1.0 - sse2 / sse0
    f1 = 1.0 - sse1 / sse0

    dcw = e1 * e1 - e2 * e2 + (h1 - h2) ** 2
    cw = cw_test(dcw)
    # 판정 밖 서술: 조정 없는 손실차(DM 계열)
    dm = cw_test(e1 * e1 - e2 * e2)

    half = len(jj) // 2
    fh = [1.0 - float(e2[:half] @ e2[:half]) / float(e1[:half] @ e1[:half]),
          1.0 - float(e2[half:] @ e2[half:]) / float(e1[half:] @ e1[half:])]
    cwh = [cw_test(dcw[:half]), cw_test(dcw[half:])]

    a = bool(f > 0) and bool(cw["p"] < .05) and all(v > 0 for v in fh)
    if a:
        verdict = "정보 있음"
    elif f > 0:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    out = {
        "experiment": "r028",
        "origin_start": ORIGIN_START,
        "origin_end": ORIGIN_END,
        "window_end_target": "%04d-%02d" % ((ms[jj[-1]] + 12) // 12, (ms[jj[-1]] + 12) % 12 + 1),
        "n_origins": int(len(jj)),
        "n_origins_planned": 657,
        "train_min": int(kk.min()),
        "train_max": int(kk.max()),
        "sample_start": "%04d-%02d" % (ms[0] // 12, ms[0] % 12 + 1),
        "sample_end": "%04d-%02d" % (ms[-1] // 12, ms[-1] % 12 + 1),
        "y_mean_eval": float(yt.mean()),
        "y_sd_eval": float(yt.std(ddof=1)),
        "sse0": sse0, "sse1": sse1, "sse2": sse2,
        "f": f, "f0": f0, "f1": f1,
        "cw": cw, "dm_unadj": dm,
        "halves_f": fh, "halves_cw": cwh,
        "share_months_m2_better": float(np.mean(np.abs(e2) < np.abs(e1))),
        "share_months_m1_better_than_mean": float(np.mean(np.abs(e1) < np.abs(e0))),
        "half_split_month": "%04d-%02d" % (ms[jj[half]] // 12, ms[jj[half]] % 12 + 1),
        "conditions": {"f_positive": bool(f > 0), "cw_p_below_05": bool(cw["p"] < .05),
                       "halves_positive": bool(all(v > 0 for v in fh))},
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh_:
        json.dump(out, fh_, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
