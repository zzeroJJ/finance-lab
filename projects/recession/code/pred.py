"""r103~r107: 실시간 빈티지로 침체 확률을 만들고 계좌로 옮긴다.

사전등록 projects/recession/prereg.md ## r103~r107.
- 특징은 원점 t월 말에 실제로 공표돼 있던 값만 쓴다(ALFRED 빈티지).
  공표 규약: 산업생산·실업률·CPI는 t월 말에 t-1월 값까지 나와 있다. 금리는 t월 값.
- 표적 y_t = 향후 12개월(t+1~t+12) 안에 NBER 침체가 시작하면 1. 학습행은 t+12 <= 원점.
- 모형: 확장창 프로빗, IRLS + 리지 1.0. 출력 p̂가 연속값 f다.
- 계좌: w = clip(1 - 1.6*p̂, 0.1, 1.0), r = w*x + (1-w)*cash - 0.1*|dw|
- 판정: ΔSR>0, 블록(120) p<.05, 반쪽 둘 다>0, SR>SR(c**)
"""
import os
import sys
from math import erf, sqrt

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import projx as P  # noqa: E402

MIN_TRAIN = 180
RIDGE = 1.0
GAP = 12
ORIGIN_START = 1975 * 12
ORIGIN_END = 2025 * 12 + 7


def mk(s):
    y, m = s.split("-")
    return int(y) * 12 + int(m) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def read_fred(path, col=1):
    out = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= col:
                continue
            try:
                out[mk(c[0][:7])] = float(c[col])
            except ValueError:
                continue
    return out


def read_vintage_long(path):
    """realtime_start,realtime_end,observation_date,value -> {obs: {rt: 값}}"""
    out = {}
    with open(path, encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 4:
                continue
            try:
                v = float(c[3])
            except ValueError:
                continue
            ob = mk(c[2][:7])
            out.setdefault(ob, {})[mk(c[0][:7])] = v
    return out


def read_vintage_wide(path):
    """observation_date,UNRATE_<빈티지일>... -> {obs: {rt: 값}}"""
    out = {}
    with open(path, encoding="utf-8") as fh:
        head = next(fh).strip().split(",")
        rts = [mk(h.split("_")[1][:4] + "-" + h.split("_")[1][4:6]) for h in head[1:]]
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                ob = mk(c[0][:7])
            except ValueError:
                continue
            d = {}
            for rt, s in zip(rts, c[1:]):
                try:
                    d[rt] = float(s)
                except ValueError:
                    continue
            if d:
                out[ob] = d
    return out


def vint(vd, t, ob):
    """원점 t월 말에 알 수 있던 ob 관측월 값. 그 빈티지가 없으면 None."""
    d = vd.get(ob)
    if not d:
        return None
    cand = [rt for rt in d if rt <= t]
    if not cand:
        return None
    return d[max(cand)]


def vint_latest(vd, t, start_ob, back=4):
    """가장 최근 관측월 값(공표 지연 감안해 back개월까지 거슬러 본다)."""
    for k in range(back + 1):
        v = vint(vd, t, start_ob - k)
        if v is not None:
            return v, start_ob - k
    return None, None


def recession_starts(nber):
    out = {}
    for k in sorted(nber):
        if nber[k] == 1 and nber.get(k - 1, 0) == 0:
            out[k] = 1
    return out


def build(span_end=ORIGIN_END):
    nber = read_fred(os.path.join(RAW, "usrec_fred.csv"))
    dgs10 = read_fred(os.path.join(RAW, "DGS10.csv"))
    dtb3 = read_fred(os.path.join(RAW, "DTB3.csv"))
    baa = read_fred(os.path.join(RAW, "baa_fred.csv"))
    ip = read_vintage_long(os.path.join(RAW, "indpro_alfred_vintages.csv"))
    cpi = read_vintage_long(os.path.join(RAW, "cpiaucsl_alfred_vintages.csv"))
    une = read_vintage_wide(os.path.join(RAW, "unrate_alfred_vintages_20261116.csv"))
    starts = recession_starts(nber)

    rows = []
    for t in range(ORIGIN_START - 24, span_end + 1):
        if t not in dgs10 or t not in dtb3 or t not in baa:
            continue
        ipv, ipob = vint_latest(ip, t, t - 1)
        ipv12, _ = vint_latest(ip, t, t - 13)
        unv, _ = vint_latest(une, t, t - 1)
        unv3, _ = vint_latest(une, t, t - 4)
        cpv, _ = vint_latest(cpi, t, t - 1)
        cpv12, _ = vint_latest(cpi, t, t - 13)
        if None in (ipv, ipv12, unv, unv3, cpv, cpv12):
            continue
        y = 0
        for k in range(t + 1, t + GAP + 1):
            if k in starts:
                y = 1
                break
        rows.append(dict(t=t,
                         ts=dgs10[t] - dtb3[t],
                         ipyoy=100.0 * (ipv / ipv12 - 1.0),
                         dunemp3=unv - unv3,
                         baa10y=baa[t] - dgs10[t],
                         cpiyoy=100.0 * (cpv / cpv12 - 1.0),
                         y=y, nber=nber.get(t, 0), ip_obs=ipob))
    return rows


def _cdf(x):
    return np.array([0.5 * (1.0 + erf(v / sqrt(2.0))) for v in np.atleast_1d(x)])


def fit_probit(X, y):
    b = np.zeros(X.shape[1])
    for _ in range(80):
        e = X @ b
        p = _cdf(e)
        w = np.maximum(p * (1 - p), 1e-5)
        z = e + (y - p) / w
        A = X.T @ (X * w[:, None]) + RIDGE * np.eye(X.shape[1])
        rhs = X.T @ (w * z)
        try:
            bn = np.linalg.solve(A, rhs)
        except np.linalg.LinAlgError:
            break
        if np.max(np.abs(bn - b)) < 1e-9:
            return bn
        b = bn
    return b


def predict(rows, feats):
    """확장창 예측. rows는 시간순. 반환 (t 배열, p̂ 배열)."""
    X = np.array([[1.0] + [r[f] for f in feats] for r in rows])
    y = np.array([r["y"] for r in rows], dtype=float)
    ts = np.array([r["t"] for r in rows])
    ps = {}
    for i, r in enumerate(rows):
        train = [j for j in range(i) if ts[j] + GAP <= ts[i]]
        if len(train) < MIN_TRAIN or len(set(y[train])) < 2:
            continue
        b = fit_probit(X[train], y[train])
        ps[ts[i]] = float(_cdf(np.array([X[i] @ b]))[0])
    return ps
