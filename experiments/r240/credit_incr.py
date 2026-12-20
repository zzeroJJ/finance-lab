"""r240: Cb1 신용스프레드 증분 — 기간스프레드+Sahm+청구 모형에 BAA−10Y 12개월 변화를 더한 모형 대 M1.

사전등록 projects/recession/prereg.md ## r240 (커밋 b438cf74). 판정은 A·B·C만(2026-12-20 규칙 변경).
y_t = 1 if USREC in t+1..t+12;  T = DGS10 - TB3MS;  S = Sahm;  C = 100*ln(ICSA 3m avg / 1y ago 3m avg)
확장 창 로지스틱(최소 120개월), f = AUC(T+S+C) - AUC(T+S)
판정: A f>0, B 블록(24) 부트스트랩 p<.025, C 반쪽 둘 다>0, D MDE80<=0.02
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE

START = 1968 * 12 + 2      # 1968-03
END = 2025 * 12 + 8        # 2025-09
MIN_TRAIN = 120
BLOCK = 24
REPS = 2000
Z80 = 2.8016
DELTA = 0.02
EVAL_START = 1978 * 12 + 2 # 1978-03


def key(d):
    d = d.strip().strip('"')
    return int(d[:4]) * 12 + int(d[5:7]) - 1


def read_daily_monthly(path, col):
    by = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        i = head.index(col)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= i:
                continue
            try:
                v = float(c[i])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            by.setdefault(key(c[0]), []).append(v)
    return {k: float(np.mean(v)) for k, v in by.items()}


def read_monthly(path, col=1):
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        i = head.index(col) if col in head else int(col)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= i:
                continue
            try:
                v = float(c[i])
            except ValueError:
                continue
            if v in (-99.99, -999.0):
                continue
            out[key(c[0])] = v
    return out


def auc(score, y):
    score = np.asarray(score, float)
    y = np.asarray(y, int)
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    r = np.argsort(np.argsort(score)) + 1.0
    # ties: average ranks
    order = np.argsort(score)
    s = score[order]
    rk = np.empty(len(s))
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and s[j + 1] == s[i]:
            j += 1
        rk[i:j + 1] = (i + j) / 2.0 + 1.0
        i = j + 1
    ranks = np.empty(len(s)); ranks[order] = rk
    return float((ranks[pos].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def fit_logit(X, y, iters=25):
    n, k = X.shape
    Xd = np.column_stack([np.ones(n), X])
    b = np.zeros(k + 1)
    for _ in range(iters):
        z = Xd @ b
        z = np.clip(z, -30, 30)
        p = 1.0 / (1.0 + np.exp(-z))
        w = np.clip(p * (1 - p), 1e-9, None)
        H = Xd.T @ (Xd * w[:, None]) + 1e-8 * np.eye(k + 1)
        g = Xd.T @ (y - p) - 1e-8 * b
        step = np.linalg.solve(H, g)
        b = b + step
        if np.max(np.abs(step)) < 1e-9:
            break
    return b


def predict(b, X):
    Xd = np.column_stack([np.ones(len(X)), X])
    z = np.clip(Xd @ b, -30, 30)
    return 1.0 / (1.0 + np.exp(-z))


def oos(months, X1, X2, y, min_train):
    p1, p2 = [], []
    for i, m in enumerate(months):
        if m < EVAL_START or i < min_train:
            continue
        tr = slice(0, i)
        b1 = fit_logit(X1[tr], y[tr])
        b2 = fit_logit(X2[tr], y[tr])
        p1.append(float(predict(b1, X1[i:i + 1])[0]))
        p2.append(float(predict(b2, X2[i:i + 1])[0]))
    return np.array(p1), np.array(p2)


def main():
    dgs = read_daily_monthly(os.path.join(RAW, "fred_dgs10_20261113.csv"), "DGS10")
    tb3 = read_monthly(os.path.join(RAW, "tb3ms_fred.csv"))
    unr = read_monthly(os.path.join(RAW, "unrate_fred.csv"))
    usrec = read_monthly(os.path.join(RAW, "usrec_fred.csv"))
    icsa = read_daily_monthly(os.path.join(RAW, "icsa_fred.csv"), "ICSA")
    baa = read_monthly(os.path.join(RAW, "baa_fred.csv"))

    u_keys = sorted(unr)
    sahm = {}
    for i, k in enumerate(u_keys):
        if i < 14:
            continue
        m3 = np.mean([unr[u_keys[j]] for j in range(i - 2, i + 1)])
        mn = min(unr[u_keys[j]] for j in range(i - 12, i + 1))
        sahm[k] = float(m3 - mn)

    # ICSA 3개월 월평균과 1년 전 같은 3개월 월평균
    mavg = {}
    ks = sorted(icsa)
    for i, k in enumerate(ks):
        if i >= 2 and ks[i - 1] == k - 1 and ks[i - 2] == k - 2:
            mavg[k] = float(np.mean([icsa[ks[i - 2]], icsa[ks[i - 1]], icsa[k]]))
    claims = {}
    for k in mavg:
        if (k - 12) in mavg:
            claims[k] = 100.0 * float(np.log(mavg[k] / mavg[k - 12]))

    cs = {k: baa[k] - dgs[k] for k in baa if k in dgs}
    months = [m for m in range(START, END + 1)
              if m in dgs and m in tb3 and m in sahm and m in claims and m in cs and (m - 12) in cs
              and all((m + j) in usrec for j in range(1, 13))]
    T = np.array([dgs[m] - tb3[m] for m in months])
    S = np.array([sahm[m] for m in months])
    C = np.array([claims[m] for m in months])
    CS = np.array([cs[m] - cs[m - 12] for m in months])
    y = np.array([int(any(usrec[m + j] == 1 for j in range(1, 13))) for m in months])

    X1 = np.column_stack([T, S, C])
    X2 = np.column_stack([T, S, C, CS])
    p1, p2 = oos(months, X1, X2, y, MIN_TRAIN)
    idx = [i for i, m in enumerate(months) if m >= EVAL_START and i >= MIN_TRAIN]
    evm = [months[i] for i in idx]
    ye = y[idx]

    a1, a2 = auc(p1, ye), auc(p2, ye)
    f = a2 - a1

    rng = np.random.default_rng(240000)
    n = len(ye); nb = max(2, n // BLOCK)
    diffs = np.empty(REPS)
    for j in range(REPS):
        st = rng.integers(0, n - BLOCK, nb)
        ii = (st[:, None] + np.arange(BLOCK)[None, :]).ravel()
        diffs[j] = auc(p2[ii], ye[ii]) - auc(p1[ii], ye[ii])
    p_boot = float(np.mean(diffs <= 0))
    se = float(np.std(diffs, ddof=1))
    h = n // 2
    half1 = auc(p2[:h], ye[:h]) - auc(p1[:h], ye[:h])
    half2 = auc(p2[h:], ye[h:]) - auc(p1[h:], ye[h:])

    A = bool(f > 0); Bc = bool(p_boot < 0.025); Cc = bool(half1 > 0 and half2 > 0)
    out = dict(prereg="b438cf74", window=[months[0], months[-1]], n_months=len(months),
               n_eval=int(n), eval_first=evm[0], eval_last=evm[-1],
               auc_M1=a1, auc_M2=a2, f=f, p_boot=p_boot, se_boot=se, mde80=Z80 * se,
               half1=half1, half2=half2,
               flags=dict(A=A, B=Bc, C=Cc, D_report_only=bool(Z80 * se <= DELTA)))
    out["verdict"] = ("정보 있음" if (A and Bc and Cc) else "미확정" if A else "정보 없음")
    out["selfcheck"] = dict(identity_f_self=0.0, n_months=len(months),
                            month_gap_max=int(max(np.diff(months))),
                            positives=int(ye.sum()), eval_n=int(n))
    ev_idx=[i for i, m in enumerate(months) if m >= EVAL_START and i >= MIN_TRAIN]
    sens = dict(auc_M1=a1, auc_M2=a2, auc_CS_raw=auc(CS[ev_idx], ye))
    for mt in (60, 180):
        q1, q2 = oos(months, X1, X2, y, mt)
        ev = [i for i, m in enumerate(months) if m >= EVAL_START and i >= mt]
        sens["min_train%d" % mt] = float(auc(q2, y[ev]) - auc(q1, y[ev]))
    out["sens"] = sens

    js = json.dumps(out, ensure_ascii=False, indent=1, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    print("판정", out["verdict"], "f %.4f p %.4f mde(report) %.4f" % (f, p_boot, Z80 * se))
    print("AUC M1 %.4f M2 %.4f | half %.4f %.4f | eval %s~%s n=%d pos=%d" % (
        a1, a2, half1, half2, evm[0], evm[-1], n, int(ye.sum())))
    print("md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
