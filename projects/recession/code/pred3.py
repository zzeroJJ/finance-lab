"""r118~r127: 문헌이 기간스프레드보다 낫다고 주장한 신호들의 표본 밖 AUC 재검.

사전등록 projects/recession/prereg.md ## r118~r127.
- 표적과 학습 규약은 r108과 같다(12개월 지평, 학습행 t+12<=원점, 리지 1.0, 최소 학습 120개월).
- 판정: ΔAUC = AUC(판본) - AUC(r108 기간스프레드 단일), 블록(60) p<.05, 반쪽 둘 다>0. Holm m=10.
- 특징이 없는 달은 그 판본의 학습·평가에서 뺀다. 평가는 모든 판본이 값을 내는 공통 원점에서 한다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import pred as Q  # noqa: E402
import pred2 as R  # noqa: E402

GAP = 12


def monthly_avg(path, col="ICSA"):
    """주별/일별 파일을 월평균으로."""
    acc = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                v = float(c[1])
            except ValueError:
                continue
            acc.setdefault(Q.mk(c[0][:7]), []).append(v)
    return {k: float(np.mean(v)) for k, v in acc.items()}


def monthly_last(path, col=1):
    out = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= col:
                continue
            try:
                out[Q.mk(c[0][:7])] = float(c[col])
            except ValueError:
                continue
    return out


def quarterly(path):
    out = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                out[Q.mk(c[0][:7])] = float(c[1])
            except ValueError:
                continue
    return out


def hp_trend(y, lam=400000.0):
    """HP 추세(양측). 시계열 전체 길이에 대해 한 번만 푼다."""
    n = len(y)
    if n < 6:
        return np.asarray(y, dtype=float)
    D = np.zeros((n - 2, n))
    for i in range(n - 2):
        D[i, i] = 1.0
        D[i, i + 1] = -2.0
        D[i, i + 2] = 1.0
    A = np.eye(n) + lam * (D.T @ D)
    return np.linalg.solve(A, np.asarray(y, dtype=float))


def credit_gap_one_sided(qser):
    """분기 신용/GDP 비율의 단측 HP 갭. 분기마다 그 시점까지 자료로 추세를 다시 적합."""
    qs = sorted(qser)
    vals = np.array([qser[k] for k in qs])
    gap = {}
    for i in range(len(qs)):
        if i < 20:
            continue
        tr = hp_trend(vals[: i + 1])
        gap[qs[i]] = float(vals[i] - tr[-1])
    return gap


def build_features():
    rows = Q.build()
    # 실시간 Sahm: 3개월 평균 - 직전 12개월 최저
    une = Q.read_vintage_wide(os.path.join(RAW, "unrate_alfred_vintages_20261116.csv"))
    # 금리·신용
    dgs10 = Q.read_fred(os.path.join(RAW, "DGS10.csv"))
    dtb3 = Q.read_fred(os.path.join(RAW, "DTB3.csv"))
    nber = Q.read_fred(os.path.join(RAW, "usrec_fred.csv"))
    starts = Q.recession_starts(nber)
    # 실업수당·허가
    claims = monthly_avg(os.path.join(RAW, "icsa_fred.csv"))
    permit = monthly_last(os.path.join(RAW, "permit_fred_m.csv"))
    # 신용갭
    cg = credit_gap_one_sided(quarterly(os.path.join(RAW, "bis_credit_gdp_us_q.csv")))
    cgq = sorted(cg)

    def cg_at(t):
        cand = [k for k in cgq if k <= t]
        return cg[cand[-1]] if cand else None

    # 역전 지속: ts<0 연속 개월(상한 24)
    out = []
    run_neg = 0
    last_start = None
    for r in rows:
        t = r["t"]
        run_neg = run_neg + 1 if r["ts"] < 0 else 0
        st = [k for k in starts if k <= t]
        if st:
            last_start = st[-1]
        # Sahm
        u = []
        for k in range(1, 4):
            v, _ = Q.vint_latest(une, t, t - k)
            if v is not None:
                u.append(v)
        lows = []
        for k in range(1, 13):
            v, _ = Q.vint_latest(une, t, t - k)
            if v is not None:
                lows.append(v)
        sahm = (float(np.mean(u)) - float(np.min(lows))) if len(u) == 3 and len(lows) >= 6 else None
        # 수당·허가 yoy
        cy = None
        c0, c12 = claims.get(t), claims.get(t - 12)
        if c0 and c12:
            cy = 100.0 * (c0 / c12 - 1.0)
        py = None
        p0, p12 = permit.get(t), permit.get(t - 12)
        if p0 and p12:
            py = 100.0 * (p0 / p12 - 1.0)
        dyn = 1.0 if (st and t - st[-1] <= 12) else 0.0
        hz = float(min(t - last_start, 120)) if last_start is not None else 120.0
        out.append(dict(r,
                        sahm=sahm,
                        invdur=float(min(run_neg, 24)),
                        real10=(dgs10.get(t, np.nan) - r["cpiyoy"]),
                        cgap=cg_at(t),
                        claimsyoy=cy,
                        permityoy=py,
                        dyn=dyn,
                        hazard=hz,
                        short=dtb3.get(t, np.nan)))
    return out


VARIANTS = {
    118: (["sahm"], "실시간 Sahm 규칙"),
    119: (["invdur"], "기간스프레드 역전 지속 개월"),
    120: (["real10"], "실질 10년 금리"),
    121: (["cgap"], "BIS 신용갭(단측 HP)"),
    122: (["claimsyoy"], "신규 실업수당 3개월 평균 yoy"),
    123: (["permityoy"], "건축허가 yoy"),
    124: (["ts", "dyn"], "기간스프레드 + 직전 12개월 침체 더미"),
    125: (["ts", "hazard"], "기간스프레드 + 확장 경과 개월"),
    126: (["ts", "short"], "기간스프레드 + 단기금리 수준"),
    127: (["ts", "cgap", "sahm"], "기간스프레드 + 신용갭 + Sahm"),
}


def predict_variant(rows, feats):
    keep = [i for i, r in enumerate(rows) if all(r.get(f) is not None and not (isinstance(r.get(f), float) and np.isnan(r[f])) for f in feats)]
    sub = [rows[i] for i in keep]
    X = np.array([[1.0] + [float(r[f]) for f in feats] for r in sub])
    y = np.array([r["y"] for r in sub], dtype=float)
    ts = np.array([r["t"] for r in sub])
    ps = {}
    for i in range(len(sub)):
        tr = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(tr) < R.MIN_TRAIN or len(set(y[tr])) < 2:
            continue
        b = Q.fit_probit(X[tr], y[tr])
        ps[ts[i]] = float(Q._cdf(np.array([X[i] @ b]))[0])
    return ps
