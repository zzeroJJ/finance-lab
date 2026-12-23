"""r347: Cb2 지연 검증 — Books·Beer 상대강도 3개월 합의 증분은 1개월 발표 지연 뒤에도 남는가.

사전등록 projects/recession/prereg.md ## r347. 판정은 A·B·C만(2026-12-20 규칙).
특징: d_m = ln(1+X_m/100) - ln(1+49업종 등가평균_m/100), F_t = d_{t-1}+d_{t-2}+d_{t-3}.
R1 = Beer 지연, R2 = Books 지연. M1 = T+Sahm+청구(r239, 동시점 확정치).
민감도(판정 밖): M1까지 전부 t-1로 민 판.
"""
import csv
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import cb2_engine_20261222 as E

PREREG = "3bed5528"
RAW = E.RAW


def read_french(col):
    rows = list(csv.DictReader(open(os.path.join(RAW, "french_49_industry_monthly.csv"), encoding="utf-8")))
    d = {}
    for r in rows:
        if r[col].strip() == "":
            continue
        m = E.key(r["month"])
        sec = float(r[col])
        allv = [float(r[c]) for c in r if c != "month" and r[c].strip() != ""]
        d[m] = float(np.log(1 + sec / 100.0) - np.log(1 + np.mean(allv) / 100.0))
    return d


def lagged3(dd):
    # F_t = d_{t-1} + d_{t-2} + d_{t-3}
    out = {}
    for m in sorted(dd):
        if all((m - k) in dd for k in (1, 2, 3)):
            out[m] = float(sum(dd[m - k] for k in (1, 2, 3)))
    return out


def lag1(d):
    return {m + 1: v for m, v in d.items()}


def lagall_sens(F1, F2):
    dgs, tb3, sahm, claims, usrec = E.core()
    dgsL, tb3L, sahmL, claimsL = lag1(dgs), lag1(tb3), lag1(sahm), lag1(claims)
    months = [m for m in range(E.START, E.END + 1)
              if m in dgsL and m in tb3L and m in sahmL and m in claimsL
              and m in F1 and m in F2
              and all((m + j) in usrec for j in range(1, 13))]
    T = np.array([dgsL[m] - tb3L[m] for m in months])
    S = np.array([sahmL[m] for m in months])
    C = np.array([claimsL[m] for m in months])
    A1 = np.array([F1[m] for m in months])
    A2 = np.array([F2[m] for m in months])
    y = np.array([int(any(usrec[m + j] == 1 for j in range(1, 13))) for m in months])
    X1 = np.column_stack([T, S, C])
    X2a = np.column_stack([T, S, C, A1])
    X2b = np.column_stack([T, S, C, A2])
    p1, p2a, p2b = [], [], []
    for i, m in enumerate(months):
        if m < E.EVAL_START or i < E.MIN_TRAIN:
            continue
        tr = slice(0, i)
        b1 = E.fit_logit(X1[tr], y[tr])
        ba = E.fit_logit(X2a[tr], y[tr])
        bb = E.fit_logit(X2b[tr], y[tr])
        p1.append(float(E.predict(b1, X1[i:i + 1])[0]))
        p2a.append(float(E.predict(ba, X2a[i:i + 1])[0]))
        p2b.append(float(E.predict(bb, X2b[i:i + 1])[0]))
    idx = [i for i, m in enumerate(months) if m >= E.EVAL_START and i >= E.MIN_TRAIN]
    ye = y[idx]
    a1 = E.auc(np.array(p1), ye)
    return dict(Beer=float(E.auc(np.array(p2a), ye) - a1),
                Books=float(E.auc(np.array(p2b), ye) - a1),
                auc_M1_lag=a1, n_months=len(months), n_eval=int(len(ye)),
                positives=int(ye.sum()))


def features():
    beer = lagged3(read_french("Beer"))
    books = lagged3(read_french("Books"))
    return beer, books


def main():
    F1, F2 = features()
    E.run("r347", 347000, lambda: (F1, F2), HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["sens"]["lagM1"] = lagall_sens(F1, F2)
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("lagM1", json.dumps(d["sens"]["lagM1"]))
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
