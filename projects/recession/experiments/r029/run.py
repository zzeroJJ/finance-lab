"""r029: 금융 사이클(신용량·주택가격 갭)의 낙폭 증분 — 분기, 표본 밖.

사전등록 projects/recession/prereg.md ## r029. 판정 전에 잠근 문턱만 쓴다.
y_q = t월 말에서 출발하는 향후 12개월 B0 계좌 최대낙폭(%).
M1 = 절편 + F1(vol12, ddpeak). M2 = M1 + F2(cgap, hgap).
판정량 f = 1 - SSE2/SSE1, Clark-West 조정 MSPE 단측 HAC(8), 반쪽 둘 다 f > 0, f0 > 0.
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
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, R27)


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


R27RUN = load("r027run", os.path.join(R27, "run.py"))

LAMBDA = 400000.0
HP_MIN = 40
MIN_TRAIN = 60
HAC = 8
ORIGIN_START = 1985 * 12 + 0
ORIGIN_END = 2025 * 12 + 8      # 2025-09
CUT_MONTHS = 12                  # 12개월 지평


def mk(date):
    """YYYY-MM-DD -> 개월 코드."""
    y, m = date.split("-")[:2]
    return int(y) * 12 + int(m) - 1


def lbl(code):
    return "%04d-%02d" % (code // 12, code % 12 + 1)


def read_bis(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2 or not c[1]:
                continue
            try:
                out[mk(c[0])] = float(c[1])
            except ValueError:
                continue
    return out


def hp_trend(y, lam=LAMBDA):
    """2면 HP 추세(검증용)."""
    n = len(y)
    D = np.zeros((n - 2, n))
    for i in range(n - 2):
        D[i, i] = 1.0
        D[i, i + 1] = -2.0
        D[i, i + 2] = 1.0
    A = np.eye(n) + lam * (D.T @ D)
    return np.linalg.solve(A, y)


def hp_last_recursive(series):
    """1면 HP: 각 시점 t에서 [0..t]만으로 추세를 적합해 마지막 값을 취한다."""
    n = len(series)
    out = np.full(n, np.nan)
    for t in range(HP_MIN - 1, n):
        out[t] = hp_trend(series[:t + 1])[-1]
    return out


def fit_predict(Xtr, ytr, Xte):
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
    n = len(d)
    m = float(d.mean())
    se = math.sqrt(max(nw_var(d, HAC), 0.0) / n)
    t = m / se if se > 0 else float("nan")
    p = 0.5 * math.erfc(t / math.sqrt(2.0)) if np.isfinite(t) else float("nan")
    return {"mean": m, "t": t, "p": p, "se": se, "n": n}


def main():
    d = R27RUN.build()
    month = d["month"]
    ret, V, y, vol12, ddpeak = d["ret"], d["V"], d["y"], d["vol12"], d["ddpeak"]

    # 월 -> 인덱스 사전
    pos = {int(m): i for i, m in enumerate(month)}

    credit = read_bis(os.path.join(RAW, "bis_credit_gdp_us_q.csv"))
    house = read_bis(os.path.join(RAW, "bis_house_price_real_us_q.csv"))
    cq = sorted(credit)
    hq = sorted(house)

    cgap_pr = {k: np.nan for k in cq}
    hgap_pr = {k: np.nan for k in hq}
    cs = np.array([credit[k] for k in cq], float)
    hs = np.array([house[k] for k in hq], float)
    ct = hp_last_recursive(cs)
    ht = hp_last_recursive(hs)
    for i, k in enumerate(cq):
        if np.isfinite(ct[i]):
            cgap_pr[k] = cs[i] - ct[i]
    for i, k in enumerate(hq):
        if np.isfinite(ht[i]):
            hgap_pr[k] = hs[i] - ht[i]

    # 학습 풀: 12개월 지평과 예측변수가 모두 있는 모든 분기(창 제한 없음).
    # 원점 창(§2의 1985-Q1~2025-Q3)은 평가에만 쓴다. 학습은 "y가 실현된 분기(q-4 이전)"다.
    pool = []
    for k in cq:
        i = pos.get(k)
        if i is None or i + CUT_MONTHS >= len(month):
            continue
        if not np.isfinite(y[i]) or not np.isfinite(vol12[i]) or not np.isfinite(ddpeak[i]):
            continue
        if not np.isfinite(cgap_pr[k]) or not np.isfinite(hgap_pr.get(k, np.nan)):
            continue
        pool.append((k, i))
    pool.sort()
    origins = [(k, i) for k, i in pool if ORIGIN_START <= k <= ORIGIN_END]

    rows = []
    for k, i in origins:
        cut_i = pos.get(k - CUT_MONTHS)
        # 학습표본: y가 실현된(즉 t-12 이전) 원점
        train = [(kk, ii) for kk, ii in pool if kk <= k - CUT_MONTHS]
        if len(train) < MIN_TRAIN:
            continue
        ytr = np.array([y[ii] for _, ii in train], float)
        X1 = np.array([[vol12[ii], ddpeak[ii]] for _, ii in train], float)
        X2 = np.array([[vol12[ii], ddpeak[ii], cgap_pr[kk], hgap_pr[kk]] for kk, ii in train], float)
        x1 = np.array([[vol12[i], ddpeak[i]]], float)
        x2 = np.array([[vol12[i], ddpeak[i], cgap_pr[k], hgap_pr[k]]], float)
        rows.append({
            "q": k, "n_train": len(train),
            "y": float(y[i]),
            "yhat0": float(ytr.mean()),
            "yhat1": float(fit_predict(X1, ytr, x1)[0]),
            "yhat2": float(fit_predict(X2, ytr, x2)[0]),
            "cgap": float(cgap_pr[k]), "hgap": float(hgap_pr[k]),
        })

    yt = np.array([r["y"] for r in rows], float)
    h0 = np.array([r["yhat0"] for r in rows], float)
    h1 = np.array([r["yhat1"] for r in rows], float)
    h2 = np.array([r["yhat2"] for r in rows], float)
    e0, e1, e2 = yt - h0, yt - h1, yt - h2

    sse0, sse1, sse2 = float(e0 @ e0), float(e1 @ e1), float(e2 @ e2)
    f = 1.0 - sse2 / sse1
    f0 = 1.0 - sse2 / sse0
    f1 = 1.0 - sse1 / sse0

    dcw = e1 * e1 - e2 * e2 + (h1 - h2) ** 2
    cw = cw_test(dcw)
    dm = cw_test(e1 * e1 - e2 * e2)

    half = len(rows) // 2
    fh = [1.0 - float(e2[:half] @ e2[:half]) / float(e1[:half] @ e1[:half]),
          1.0 - float(e2[half:] @ e2[half:]) / float(e1[half:] @ e1[half:])]
    cwh = [cw_test(dcw[:half]), cw_test(dcw[half:])]

    cond = {
        "f_positive": bool(f > 0),
        "cw_p_below_05": bool(cw["p"] < .05),
        "halves_positive": bool(all(v > 0 for v in fh)),
        "f0_positive": bool(f0 > 0),
    }
    if all(cond.values()):
        verdict = "정보 있음"
    elif cond["f_positive"] and cond["f0_positive"]:
        verdict = "미확정"
    else:
        verdict = "정보 없음"

    out = {
        "experiment": "r029",
        "origin_start_planned": "1985-01",
        "origin_end_planned": "2025-09",
        "n_origins_planned": 163,
        "n_origins": len(rows),
        "origin_first": lbl(rows[0]["q"]),
        "origin_last": lbl(rows[-1]["q"]),
        "window_end": lbl(rows[-1]["q"] + 12),
        "train_min": int(min(r["n_train"] for r in rows)),
        "train_max": int(max(r["n_train"] for r in rows)),
        "sample_y_start": lbl(rows[0]["q"] - 7),
        "y_mean_eval": float(yt.mean()),
        "y_sd_eval": float(yt.std(ddof=1)),
        "sse0": sse0, "sse1": sse1, "sse2": sse2,
        "f": f, "f0": f0, "f1": f1,
        "cw": cw, "dm_unadj": dm,
        "halves_f": fh, "halves_cw": cwh,
        "half_split_origin": lbl(rows[half]["q"]),
        "share_m2_better": float(np.mean(np.abs(e2) < np.abs(e1))),
        "share_m1_better_than_mean": float(np.mean(np.abs(e1) < np.abs(e0))),
        "cgap_last": rows[-1]["cgap"], "hgap_last": rows[-1]["hgap"],
        "conditions": cond,
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w", encoding="utf-8") as fh_:
        json.dump(out, fh_, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
