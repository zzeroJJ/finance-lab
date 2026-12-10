"""e492 보조 계산: 시장별 p_holm(m=15, 서술), 날짜 단위 f와 HAC, rho1, 동일가중 사고보유.

판정에 쓰지 않는다. 사전등록 §3·§5의 서술 항목만 계산한다.
사용: python extra.py
"""
import json
from pathlib import Path
import numpy as np
import importlib.util

D = Path(__file__).parent
s = importlib.util.spec_from_file_location("drv", D / "driver.py")
drv = importlib.util.module_from_spec(s)
s.loader.exec_module(drv)

dat = drv.build()
n = dat["n_dates"]
y, flag = drv.pool(dat, np.arange(n))


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    out = np.empty(m)
    run = 0.0
    for i, k in enumerate(order):
        run = max(run, (m - i) * ps[k])
        out[k] = min(1.0, run)
    return out


out = {}
# 시장별 p (21일 블록 부트스트랩 2,000, 서술)
mk, ps = [], []
for j, sym in enumerate(dat["syms"]):
    d2 = drv.build(subset={sym})
    yy, ff = drv.pool(d2, np.arange(n))
    bd = drv.boot(d2, Bn=2000, seed=492101 + j)
    mk.append(dict(sym=sym, f=round(drv.f_stat(yy, ff), 4),
                   p_boot=round(drv.p_boot(bd), 4),
                   se=round(float(np.nanstd(bd, ddof=1)), 4)))
    ps.append(drv.p_boot(bd))
adj = holm(ps)
for r, h in zip(mk, adj):
    r["p_holm"] = round(float(h), 4)
out["market"] = mk
out["pos"] = sum(r["f"] > 0 for r in mk)
out["sig_holm05"] = sum(r["p_holm"] < 0.05 for r in mk)

# 날짜 단위 평균 계열: 시장 평균 제거 후 날짜별 평균
mdate = np.full(n, np.nan)
starts, lens = dat["off"][:-1], dat["rows_per_date"]
for i in range(n):
    if lens[i]:
        mdate[i] = y[starts[i]:starts[i] + lens[i]].mean()
ok = np.isfinite(mdate)
U = dat["U"] & ok
f_date = mdate[U].mean() - mdate[ok & ~U].mean()
x = mdate[ok] - mdate[ok].mean()
rho1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
L = 21
g = np.concatenate([[0.0], np.cumsum(x * (U[ok].astype(float) - (~U[ok]).astype(float)))])
# 더미 회귀의 NW 분산: 잔차로 직접
Xd = U[ok].astype(float)
res = x - Xd * f_date - (0.0)
XtX = np.array([[len(x), Xd.sum()], [Xd.sum(), (Xd ** 2).sum()]])
S = np.zeros((2, 2))
for l in range(L + 1):
    w = 1.0 if l == 0 else 1.0 - l / (L + 1)
    z = np.zeros((2, 2))
    a = res[l:][:, None] * np.c_[np.ones(len(x) - l), Xd[l:]]
    b = res[:len(x) - l][:, None] * np.c_[np.ones(len(x) - l), Xd[:len(x) - l]]
    z = a.T @ b
    S += w * (z + (z.T if l else np.zeros((2, 2))))
inv = np.linalg.inv(XtX)
V = inv @ S @ inv
se_hac = float(np.sqrt(V[1, 1]))
se_iid = float(np.sqrt(np.sum(res ** 2) / (len(x) - 2) * inv[1, 1]))
out["date_level"] = dict(f=round(float(f_date), 4), n_dates=int(ok.sum()),
                         rho1=round(rho1, 5), se_hac=round(se_hac, 4),
                         se_iid=round(se_iid, 4), ratio=round(se_hac / se_iid, 4),
                         t_hac=round(float(f_date / se_hac), 4))

# 동일가중 15지수 사고보유 (일별 리밸런스, 로그수익 평균)
R = np.full((len(dat["syms"]), n), np.nan)
for j, sym in enumerate(dat["syms"]):
    d2 = drv.build(subset={sym})
    yy, _ = drv.pool(d2, np.arange(n))
    vals = d2["y"] + d2["y"].mean()
    st, ln = d2["off"][:-1], d2["rows_per_date"]
    m = np.full(n, np.nan)
    for i in np.nonzero(ln)[0]:
        m[i] = vals[st[i]]
    R[j] = m
port = np.nanmean(R, axis=0) / 1e4
okp = np.isfinite(port)
gross = np.nancumprod(1 + port)
yrs = float((dat["spd"][-1] - dat["spd"][0]).astype(int)) / 365.25
cagr = float(gross[-1] ** (1 / yrs) - 1)
peak = np.maximum.accumulate(gross)
mdd = float(np.min(gross / peak - 1))
out["ew_basket"] = dict(cagr_pct=round(100 * cagr, 3), mdd_pct=round(100 * mdd, 2),
                        years=round(yrs, 3), multiple=round(float(gross[-1]), 2))
print(json.dumps(out, indent=1, ensure_ascii=False))
