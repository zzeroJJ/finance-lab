"""r128~r137: 확률의 구간 판정(컨포멀)과 at-risk 이진화.

사전등록 projects/recession/prereg.md ## r128~r137.

기준 모형은 r108과 같다: 12개월 지평, 기간스프레드 단일 프로빗, 확장창, 학습행 t+12<=원점.

A군(r128~r132) 판정: 세 조건 모두.
  1) 커버리지 >= 명목 - 0.03
  2) 평균 집합 크기 <= 1.30
  3) 경보 정밀도(y=1 | 경보) >= 0.30 이고 경보 발생률 >= 0.05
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


def base(rows):
    """기간스프레드 단일 프로빗(r108)."""
    return S.predict_variant(rows, ["ts"])


def conformal(rows, ps, alpha=ALPHA, mode="split", gamma=0.02, cal=120, mondrian=False):
    """이진 결과 컨포멀 집합. 점수 s = 1-p (y=1), p (y=0)."""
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
            same = [j for j in labeled if rows[j]["y"] == y[t]]
            if len(same) >= 60:
                labeled = same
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

        sset = set()
        if pval(1.0 - phat) > a_t:
            sset.add(1)
        if pval(phat) > a_t:
            sset.add(0)
        out[t] = dict(phat=phat, S=sset, alarm=(1 in sset and 0 not in sset))
        if mode == "aci":
            err = 0.0 if y[t] in sset else 1.0
            a_t = float(min(max(a_t + gamma * (err - alpha), 0.01), 0.60))
    return out


def summarize(rows, conf, alpha=ALPHA):
    ts = [r["t"] for r in rows if r["t"] in conf]
    y = {r["t"]: r["y"] for r in rows}
    cov = float(np.mean([y[t] in conf[t]["S"] for t in ts]))
    size = float(np.mean([len(conf[t]["S"]) for t in ts]))
    alarms = [t for t in ts if conf[t]["alarm"]]
    prec = float(np.mean([y[t] for t in alarms])) if alarms else float("nan")
    rate = len(alarms) / len(ts)
    npos = sum(y[t] for t in ts)
    return dict(n=len(ts), start=Q.ym(ts[0]), end=Q.ym(ts[-1]), coverage=cov, size=size,
                alarm_prec=prec, alarm_rate=rate, pos=int(npos),
                pos_covered=int(sum(1 for t in ts if y[t] == 1 and 1 in conf[t]["S"])),
                pos_rate=float(npos / len(ts)))


def _design(rows, feats, atrisk=False, q=0.20, factor_k=0):
    """원점별 설계행렬을 만든다. atrisk면 학습창 20분위로 이진화한 값."""
    ts = [r["t"] for r in rows]
    cols = []
    if factor_k:
        fac = S.pca_factors(rows, k=factor_k) if hasattr(S, "pca_factors") else pca_factors(rows, factor_k)
    else:
        fac = {}
    n = len(rows)
    X = np.full((n, 1 + len(feats) + factor_k), np.nan)
    for i, t in enumerate(ts):
        tr = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(tr) < R.MIN_TRAIN:
            continue
        row = [1.0]
        ok = True
        for f in feats:
            v = rows[i].get(f)
            if v is None or (isinstance(v, float) and np.isnan(v)):
                ok = False
                break
            if atrisk:
                trv = np.array([rows[j][f] for j in tr if rows[j].get(f) is not None], dtype=float)
                if len(trv) < 60:
                    ok = False
                    break
                lo, hi = float(np.quantile(trv, q)), float(np.quantile(trv, 1 - q))
                weak = (float(v) <= lo) if f == "ts" else (float(v) >= hi)
                row.append(1.0 if weak else 0.0)
            else:
                row.append(float(v))
        if ok and factor_k:
            fv = fac.get(t)
            if fv is None:
                ok = False
            else:
                row.extend([float(x) for x in fv])
        if ok:
            X[i] = row
    return X


def _fit_atrisk(rows, feats, q=0.20):
    """이진화 값으로 학습한 프로빗(학습행도 같은 문턱으로 이진화)."""
    ts = [r["t"] for r in rows]
    n = len(rows)
    X = np.full((n, 1 + len(feats)), np.nan)
    for i, t in enumerate(ts):
        tr = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(tr) < R.MIN_TRAIN:
            continue
        row = [1.0]
        ok = True
        for f in feats:
            v = rows[i].get(f)
            if v is None or (isinstance(v, float) and np.isnan(v)):
                ok = False
                break
            trv = np.array([rows[j][f] for j in tr if rows[j].get(f) is not None], dtype=float)
            if len(trv) < 60:
                ok = False
                break
            lo, hi = float(np.quantile(trv, q)), float(np.quantile(trv, 1 - q))
            weak = (float(v) <= lo) if f == "ts" else (float(v) >= hi)
            row.append(1.0 if weak else 0.0)
        if ok:
            X[i] = row
    keep = [i for i in range(n) if not np.isnan(X[i]).any()]
    sub = [rows[i] for i in keep]
    Xs = np.array([X[i] for i in keep])
    y = np.array([r["y"] for r in sub], dtype=float)
    tt = np.array([r["t"] for r in sub])
    ps = {}
    for i in range(len(sub)):
        tr = [j for j in range(i) if tt[j] + GAP <= tt[i]]
        if len(tr) < R.MIN_TRAIN or len(set(y[tr])) < 2:
            continue
        b = Q.fit_probit(Xs[tr], y[tr])
        ps[tt[i]] = float(Q._cdf(np.array([Xs[i] @ b]))[0])
    return ps


def pca_factors(rows, k=3):
    """가용 거시 변수의 첫 k개 주성분. 표준화는 학습창 통계."""
    names = ["ipyoy", "cpiyoy", "dunemp3", "permityoy", "claimsyoy"]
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
            for nm in names:
                x = rows[j].get(nm)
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
        x = np.array([rows[i].get(nm, np.nan) for nm in names], dtype=float)
        if np.isnan(x).any():
            continue
        fac[t] = list(((x - mu) / sd) @ Vt[:k].T)
    return fac


def _fit_design(rows, X, k):
    ts = [r["t"] for r in rows]
    keep = [i for i in range(len(rows)) if not np.isnan(X[i]).any()]
    sub = [rows[i] for i in keep]
    Xs = np.array([X[i] for i in keep])
    y = np.array([r["y"] for r in sub], dtype=float)
    tt = np.array([r["t"] for r in sub])
    ps = {}
    for i in range(len(sub)):
        tr = [j for j in range(i) if tt[j] + GAP <= tt[i]]
        if len(tr) < R.MIN_TRAIN or len(set(y[tr])) < 2:
            continue
        b = Q.fit_probit(Xs[tr], y[tr])
        ps[tt[i]] = float(Q._cdf(np.array([Xs[i] @ b]))[0])
    return ps


def factor_aug(rows, k=3):
    fac = pca_factors(rows, k)
    ts = [r["t"] for r in rows]
    X = np.full((len(rows), 2 + k), np.nan)
    for i, t in enumerate(ts):
        v = rows[i].get("ts")
        fv = fac.get(t)
        if v is None or fv is None or (isinstance(v, float) and np.isnan(v)):
            continue
        X[i] = [1.0, float(v)] + [float(x) for x in fv]
    return _fit_design(rows, X, k)


def factor_aug_atrisk(rows, k=3, q=0.20):
    """요인증강 + at-risk(기간스프레드·산업생산·실업률 이진화)."""
    fac = pca_factors(rows, k)
    feats = ["ts", "ipyoy", "dunemp3"]
    ts = [r["t"] for r in rows]
    n = len(rows)
    X = np.full((n, 1 + len(feats) + k), np.nan)
    for i, t in enumerate(ts):
        tr = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(tr) < R.MIN_TRAIN:
            continue
        fv = fac.get(t)
        if fv is None:
            continue
        row = [1.0]
        ok = True
        for f in feats:
            v = rows[i].get(f)
            if v is None or (isinstance(v, float) and np.isnan(v)):
                ok = False
                break
            trv = np.array([rows[j][f] for j in tr if rows[j].get(f) is not None], dtype=float)
            if len(trv) < 60:
                ok = False
                break
            lo, hi = float(np.quantile(trv, q)), float(np.quantile(trv, 1 - q))
            weak = (float(v) <= lo) if f == "ts" else (float(v) >= hi)
            row.append(1.0 if weak else 0.0)
        if not ok:
            continue
        X[i] = row + [float(x) for x in fv]
    return _fit_design(rows, X, k)
