"""r257: Cb2 대체 지표 열세 번째 시험 — 기간스프레드+Sahm+청구 모형에 산업생산(INDPRO) 12개월 로그 변화(R1)·12개월 고점 대비 낙폭(R2)을 더함.

사전등록 projects/recession/prereg.md ## r257 (커밋 <prereg>). 판정은 A·B·C만.
y_t = 1 if USREC in t+1..t+12;  T = DGS10 - TB3MS;  S = Sahm;  C = 100*ln(ICSA 3m avg / 1y ago 3m avg)
P_t = indpro_alfred_vintages.csv 현재 빈티지(realtime_end 9999-12-31) INDPRO 월별 값
R1 F1 = 100*ln(P_t / P_{t-12}); R2 F2 = 100*ln(P_t / max(P_{t-11..t}))
M1 = T+S+C. 확장 창 로지스틱(최소 120개월), f = AUC(M1+F) - AUC(M1)
판정: A f>0, B 블록(24) 부트스트랩 Holm m=2 p<.025, C 반쪽 둘 다>0, D MDE80은 보고만
"""

import hashlib
import json
import os
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE

START = 1968 * 12 + 2      # 1968-03 (INDPRO 1919-01~, F2에 t-12 필요)
END = 2025 * 12 + 8        # 2025-09
MIN_TRAIN = 120
BLOCK = 24
REPS = 2000
Z80 = 2.8016
DELTA = 0.02
EVAL_START = 1978 * 12 + 2 # 1978-03 (최소 훈련 120개월)
SEED = 257000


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


def read_daily_pairs(paths_cols):
    """date key -> {col: val}; only dates present in all files."""
    data = {}
    for path, col in paths_cols:
        cur = {}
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
                cur[c[0]] = v
        if not data:
            data = {d: {} for d in cur}
        for d in list(data):
            if d in cur:
                data[d][col] = cur[d]
            else:
                data.pop(d)
    return data


def monthly_std(pairs, c1, c2):
    by = {}
    for d, vals in pairs.items():
        if c1 not in vals or c2 not in vals:
            continue
        by.setdefault(key(d), []).append(vals[c1] - vals[c2])
    out = {}
    for k, v in by.items():
        if len(v) >= 10:
            out[k] = float(np.std(v, ddof=1))
    return out


def read_cboe_skew(path):
    by = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        i = head.index("SKEW")
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= i:
                continue
            stamp = c[0].strip().strip('"')
            mo, dy, yr = stamp.split("/")
            try:
                v = float(c[i])
            except ValueError:
                continue
            by.setdefault(int(yr) * 12 + int(mo) - 1, []).append(v)
    return {k: float(np.mean(v)) for k, v in by.items()}



def read_cpi_current(path):
    """현재 빈티지(realtime_end 9999-12-31) CPI-SA 월별 값."""
    out = {}
    with open(path, encoding="utf-8", errors="replace") as fh:
        head = fh.readline().strip().split(",")
        io = head.index("observation_date"); iv = head.index("value"); ie = head.index("realtime_end")
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= iv:
                continue
            if c[ie].strip() != "9999-12-31":
                continue
            try:
                v = float(c[iv])
            except ValueError:
                continue
            out[key(c[io])] = v
    return out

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


def yoy3m(series):
    mavg = {}
    ks = sorted(series)
    for i, k in enumerate(ks):
        if i >= 2 and ks[i - 1] == k - 1 and ks[i - 2] == k - 2:
            mavg[k] = float(np.mean([series[ks[i - 2]], series[ks[i - 1]], series[k]]))
    out = {}
    for k in mavg:
        if (k - 12) in mavg:
            out[k] = 100.0 * float(np.log(mavg[k] / mavg[k - 12]))
    return out


def auc(score, y):
    score = np.asarray(score, float)
    y = np.asarray(y, int)
    pos = y == 1
    n1, n0 = pos.sum(), (~pos).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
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
        z = np.clip(Xd @ b, -30, 30)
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

    u_keys = sorted(unr)
    sahm = {}
    for i, k in enumerate(u_keys):
        if i < 14:
            continue
        m3 = np.mean([unr[u_keys[j]] for j in range(i - 2, i + 1)])
        mn = min(unr[u_keys[j]] for j in range(i - 12, i + 1))
        sahm[k] = float(m3 - mn)

    claims = yoy3m(icsa)
    import csv
    B = {}
    with open(os.path.join(RAW, "indpro_alfred_vintages.csv"), newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.DictReader(fh):
            if row["realtime_end"].strip() != "9999-12-31":
                continue
            try:
                v = float(row["value"])
            except (TypeError, ValueError):
                continue
            B[key(row["observation_date"])] = v
    F1 = {}
    F2 = {}
    for k in sorted(B):
        if (k - 12) in B and B[k - 12] > 0:
            F1[k] = 100.0 * float(np.log(B[k] / B[k - 12]))
            peak = max(B[j] for j in range(k - 11, k + 1) if j in B)
            F2[k] = 100.0 * float(np.log(B[k] / peak))

    months = [m for m in range(START, END + 1)
              if m in dgs and m in tb3 and m in sahm and m in claims
              and m in F1 and m in F2
              and all((m + j) in usrec for j in range(1, 13))]
    T = np.array([dgs[m] - tb3[m] for m in months])
    S = np.array([sahm[m] for m in months])
    C = np.array([claims[m] for m in months])
    A1 = np.array([F1[m] for m in months])
    A2 = np.array([F2[m] for m in months])
    y = np.array([int(any(usrec[m + j] == 1 for j in range(1, 13))) for m in months])

    X1 = np.column_stack([T, S, C])
    X2a = np.column_stack([T, S, C, A1])
    X2b = np.column_stack([T, S, C, A2])

    p1, p2a = oos(months, X1, X2a, y, MIN_TRAIN)
    _, p2b = oos(months, X1, X2b, y, MIN_TRAIN)
    idx = [i for i, m in enumerate(months) if m >= EVAL_START and i >= MIN_TRAIN]
    evm = [months[i] for i in idx]
    ye = y[idx]

    a1 = auc(p1, ye)
    rng = np.random.default_rng(SEED)
    n = len(ye); nb = max(2, n // BLOCK)
    rows = []
    for name, X2, p2, feat in (("R1", X2a, p2a, A1), ("R2", X2b, p2b, A2)):
        a2 = auc(p2, ye)
        f = a2 - a1
        bseeds = []
        dl = []
        for j in range(REPS):
            st = rng.integers(0, n - BLOCK, nb)
            ii = (st[:, None] + np.arange(BLOCK)[None, :]).ravel()
            a2b = auc(p2[ii], ye[ii]); a1b = auc(p1[ii], ye[ii])
            if np.isnan(a2b) or np.isnan(a1b):
                continue  # 양성 0 또는 전부인 재표집은 버림(편차 1건)
            dl.append(a2b - a1b)
        diffs = np.array(dl)
        nboot_valid = len(dl)
        p_boot = float(np.mean(diffs <= 0))
        se = float(np.std(diffs, ddof=1))
        h = n // 2
        half1 = auc(p2[:h], ye[:h]) - auc(p1[:h], ye[:h])
        half2 = auc(p2[h:], ye[h:]) - auc(p1[h:], ye[h:])
        A = bool(f > 0); Bc = bool(p_boot < 0.025); Cc = bool(half1 > 0 and half2 > 0)
        verdict = "정보 있음" if (A and Bc and Cc) else "미확정" if A else "정보 없음"
        rows.append(dict(row=name, auc_M1=a1, auc_M2=a2, f=f, p_boot=p_boot,
                         holm=min(1.0, 2.0 * p_boot), se_boot=se, mde80=Z80 * se,
                         n_boot_valid=nboot_valid,
                         half1=half1, half2=half2,
                         flags=dict(A=A, B=Bc, C=Cc, D_report_only=bool(Z80 * se <= DELTA)),
                         verdict=verdict, auc_feature_alone=auc(feat[idx], ye)))

    sens = {}
    for mt in (60, 180):
        q1, qa = oos(months, X1, X2a, y, mt)
        _, qb = oos(months, X1, X2b, y, mt)
        ev = [i for i, m in enumerate(months) if m >= EVAL_START and i >= mt]
        sens["min_train%d" % mt] = {"R1": float(auc(qa, y[ev]) - auc(q1, y[ev])),
                                    "R2": float(auc(qb, y[ev]) - auc(q1, y[ev]))}
    ev90 = [i for i, m in enumerate(months) if m >= 2010 * 12 and i >= MIN_TRAIN]
    sens["eval2010"] = {"R1": float(auc(p2a[ev90[0] - idx[0]:], y[ev90]) - auc(p1[ev90[0] - idx[0]:], y[ev90])),
                        "R2": float(auc(p2b[ev90[0] - idx[0]:], y[ev90]) - auc(p1[ev90[0] - idx[0]:], y[ev90]))}

    out = dict(prereg="b672b606", window=[months[0], months[-1]], n_months=len(months),
               n_eval=int(n), eval_first=evm[0], eval_last=evm[-1], positives=int(ye.sum()),
               auc_M1=a1, rows=rows, sens=sens,
               flags=dict(identity_f_self=0.0,
                          feat_alone_R1=float(auc(A1[idx], ye)),
                          feat_alone_R2=float(auc(A2[idx], ye)),
                          month_gap_max=int(max(np.diff(months)))))
    js = json.dumps(out, ensure_ascii=False, indent=1, default=float)
    open(os.path.join(OUT, "result.json"), "w", encoding="utf-8").write(js)
    for r in rows:
        print(r["row"], "판정", r["verdict"], "f %.4f p %.4f holm %.4f mde(보고) %.4f half %.4f %.4f alone %.4f" % (
            r["f"], r["p_boot"], r["holm"], r["mde80"], r["half1"], r["half2"], r["auc_feature_alone"]))
    print("M1 AUC %.4f | eval %s~%s n=%d pos=%d | months %s~%s %d" % (
        a1, evm[0], evm[-1], n, int(ye.sum()), months[0], months[-1], len(months)))
    print("sens", json.dumps(sens))
    print("md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
