"""r009 사전 설계 진단: 신호를 AR(1) 대리(surrogate)로만 흉내 내 검정력을 잰다.
관측 신호와 종속을 정렬하지 않는다(prereg §3-5 규칙). 실행 전에 돌린다.
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"
H = 12

ff = []
with open(RAW / "F-F_Research_Data_Factors.csv", newline="") as f:
    for row in csv.reader(f):
        if len(row) < 5:
            continue
        s = row[0].strip()
        if len(s) != 6 or not s.isdigit():
            continue
        y, m = int(s[:4]), int(s[4:])
        if 1900 < y < 2030:
            ff.append((y, m, float(row[1]), float(row[4])))
r_mkt = np.array([(a + b) / 100.0 for _, _, a, b in ff])


def targets(r):
    ys, vs, ds = [], [], []
    for t in range(len(r) - H):
        seg = np.log1p(r[t + 1:t + 1 + H])
        ys.append(seg.sum() * 100)
        vs.append(seg.std(ddof=1) * math.sqrt(12) * 100)
        cum = np.cumsum(seg)
        ds.append((cum - np.maximum.accumulate(np.concatenate(([0.0], cum)))[1:]).min() * 100)
    return np.array(ys), np.array(vs), np.array(ds)


y, v, d = targets(r_mkt)


def ar1(n, rho, rng):
    e = rng.normal(size=n)
    x = np.empty(n)
    x[0] = e[0]
    for i in range(1, n):
        x[i] = rho * x[i - 1] + math.sqrt(1 - rho * rho) * e[i]
    return x


def incr_r2(fv, yv):
    def ols(X, t):
        b, *_ = np.linalg.lstsq(X, t, rcond=None)
        return b, t - X @ b

    C = np.ones((len(yv), 1))
    _, rc = ols(C, yv)
    _, rf = ols(np.column_stack([C, fv]), yv)
    sst = ((yv - yv.mean()) ** 2).sum()
    r2c = 1 - (rc ** 2).sum() / sst
    r2f = 1 - (rf ** 2).sum() / sst
    return r2f - r2c


rng = np.random.default_rng(20261116)
out = {}
for T in (770, 666):
    for rho in (0.90, 0.95, 0.99):
        q = [incr_r2(ar1(T, rho, rng), y[:T]) for _ in range(300)]
        q = np.array(q)
        out["T%d_rho%.2f" % (T, rho)] = dict(
            median=round(float(np.median(q)), 4),
            q80=round(float(np.quantile(q, 0.80)), 4),
            q95=round(float(np.quantile(q, 0.95)), 4),
        )
print(json.dumps({
    "ff_months": len(r_mkt), "horizon": H, "diag": out,
    "dd_sd": round(float(d.std(ddof=1)), 3),
    "vol_sd": round(float(v.std(ddof=1)), 3),
}, ensure_ascii=False, indent=2))
