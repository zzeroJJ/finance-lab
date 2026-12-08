"""r128~r137: 확률의 구간 판정(컨포멀)과 at-risk 이진화.

사전등록 projects/recession/prereg.md ## r128~r137.

기준 모형은 r108과 같다: 12개월 지평, 기간스프레드 단일 프로빗, 확장창, 학습행 t+12<=원점.

A군(r128~r132) 판정: 컨포멀 집합의 표본 밖 성질 세 가지를 모두 넘어야 정보 있음.
  1) 커버리지 >= 명목 - 0.03
  2) 평균 집합 크기 <= 1.30
  3) 경보 정밀도(y=1 | 경보) >= 0.30 이고 경보 발생 월 비율 >= 0.05
B군(r133~r137) 판정: ΔAUC > 0 (r108 대비), 블록(60) p < .05, 반쪽 둘 다 > 0, Holm m=5.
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
import pred3 as S  # noqa: E402

GAP = 12
ALPHA = 0.10


def base_rows():
    """r108 특징(기간스프레드)만 쓰는 원점 목록과 확률."""
    rows = Q.build()
    ps = S.predict_variant(rows, ["ts"])
    return rows, ps


def conformal(rows, ps, alpha=ALPHA, mode="split", gamma=0.02, cal=120, mondrian=False):
    """이진 결과에 대한 컨포멀 집합. 점수 s = 1-p (y=1), p (y=0)."""
    ts = [r["t"] for r in rows]
    y = {r["t"]: r["y"] for r in rows}
    out = {}
    a_t = alpha
    for i, t in enumerate(ts):
        if t not in ps:
            continue
        labeled = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(labeled) < 60:
            continue
        if mode == "rolling":
            labeled = labeled[-cal:]
        if mondrian:
            # 확장기와 침체기로 나눠 각각 60개 이상일 때 그 쪽 표본만
            cur = [j for j in labeled if rows[j]["y"] == y[t]]
            if len(cur) >= 60:
                labeled = cur
        sc = []
        for j in labeled:
            pj = ps.get(ts[j])
            if pj is None:
                continue
            sc.append(1.0 - pj if y[ts[j]] == 1 else pj)
        if len(sc) < 60:
            continue
        sc = np.array(sc)
        phat = ps[t]

        def pval(score):
            return (1.0 + float((sc >= score).sum())) / (len(sc) + 1.0)

        p1 = pval(1.0 - phat)
        p0 = pval(phat)
        S_set = set()
        if p1 > a_t:
            S_set.add(1)
        if p0 > a_t:
            S_set.add(0)
        out[t] = dict(phat=phat, S=S_set, alarm=(1 in S_set and 0 not in S_set))
        if mode == "aci":
            err = 0.0 if y[t] in S_set else 1.0
            a_t = a_t + gamma * (err - alpha)
            a_t = float(min(max(a_t, 0.01), 0.60))
    return out


def summarize(rows, conf, alpha=ALPHA):
    ts = [r["t"] for r in rows if r["t"] in conf]
    y = {r["t"]: r["y"] for r in rows}
    cov = float(np.mean([y[t] in conf[t]["S"] for t in ts]))
    size = float(np.mean([len(conf[t]["S"]) for t in ts]))
    alarms = [t for t in ts if conf[t]["alarm"]]
    prec = float(np.mean([y[t] for t in alarms])) if alarms else float("nan")
    rate = len(alarms) / len(ts) if ts else float("nan")
    n_pos = sum(y[t] for t in ts)
    covered_pos = sum(1 for t in ts if y[t] == 1 and 1 in conf[t]["S"])
    return dict(n=len(ts), start=Q.ym(ts[0]), end=Q.ym(ts[-1]), coverage=cov, size=size,
                alarm_prec=prec, alarm_rate=rate, pos=int(n_pos),
                pos_covered=int(covered_pos),
                pos_rate=float(n_pos / len(ts)) if ts else float("nan"))


def at_risk(rows, feats, q=0.20):
    """학습창 분위로 이진화. 약한 상태(하위 q)를 1로. 각 원점마다 학습창에서만 문턱을 잡는다."""
    ts = [r["t"] for r in rows]
    keep = [i for i, r in enumerate(rows) if all(r.get(f) is not None and not (isinstance(r[f], float) and np.isnan(r[f])) for f in feats)]
    sub = [rows[i] for i in keep]
    Xs, Xb = [], []
    y = np.array([r["y"] for r in sub], dtype=float)
    tt = np.array([r["t"] for r in sub])
    ps = {}
    for i in range(len(sub)):
        tr = [j for j in range(i) if tt[j] + GAP <= tt[i]]
        if len(tr) < R.MIN_TRAIN or len(set(y[tr])) < 2:
            continue
        rowb = []
        for f in feats:
            trv = np.array([sub[j][f] for j in tr], dtype=float)
            thr = float(np.quantile(trv, q))
            weak_is_low = not (f == "ts")
            v = float(sub[i][f])
            rowb.append(1.0 if (v <= thr if weak_is_low else v <= thr) else 0.0)
        Xtr = np.array([[1.0] + [1.0 if float(sub[j][f]) <= float(np.quantile([sub[k][f] for k in tr], q)) else 0.0 for f in feats] for j in tr])
        b = Q.fit_probit(Xtr, y[tr])
        ps[tt[i]] = float(Q._cdf(np.array([[1.0] + rowb] @ b))[0])
    return ps


def pca_factors(rows, k=3):
    """가용 거시 변수에서 첫 k개 주성분을 만든다(원점 t까지의 값만, 표준화는 학습창 통계)."""
    names = ["ipyoy", "cpiyoy", "unrate", "permityoy", "claimsyoy"]
    rows3 = S.build_features()
    by_t = {r["t"]: r for r in rows3}
    ts = [r["t"] for r in rows]
    fac = {}
    for i, t in enumerate(ts):
        hist = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(hist) < R.MIN_TRAIN:
            continue
        M = []
        ok = True
        for j in hist:
            v = []
            for n in names:
                x = by_t[ts[j]].get(n)
                if x is None or (isinstance(x, float) and np.isnan(x)):
                    ok = False
                    break
                v.append(float(x))
            if not ok:
                break
            M.append(v)
        if not ok or len(M) < 60:
            continue
        M = np.array(M)
        mu, sd = M.mean(0), M.std(0) + 1e-9
        Z = (M - mu) / sd
        _, _, Vt = np.linalg.svd(Z, full_matrices=False)
        x = np.array([by_t[t].get(n, np.nan) for n in names], dtype=float)
        if np.isnan(x).any():
            continue
        fac[t] = list(((x - mu) / sd) @ Vt[:k].T)
    return fac
