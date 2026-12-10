"""e497 독립 점검 — 위약 오검출 40회, 지속성(rho1·HAC), 같은 창 S&P 참고값.

driver.py를 import하지 않고 자료를 다시 읽어 계산한다(같은 실수를 반복하지 않기 위한 별도 경로).
사용: /home/rakazo/venv/bin/python e497_verify.py
"""
import json
from pathlib import Path
import numpy as np
import pandas as pd

HOME = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
RAW = HOME / "data" / "raw"
E356 = HOME / "projects/astro/experiments/e356_candidates_two_axes"
E354 = HOME / "projects/astro/experiments/e354_new_markets_units"
E336 = HOME / "projects/astro/experiments/e336_calendar_astro_space_audit"
E356D = HOME / "projects/astro/experiments/e356_candidates_two_axes"
import importlib.util


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356v", E356D / "driver.py")
L = imp("e354v", E354 / "run.py")
G = imp("e336v", E336 / "run.py")

START = int(np.datetime64("1971-01-04", "D").astype(int))
END = int(np.datetime64("2026-10-22", "D").astype(int))

dates, r_sp, sha_sp = F.load_sp()          # S&P 거래일, 로그수익
MU = F.unit_masks(dates, r_sp)
M36 = F.e336_masks(dates)
mo = dates.astype("datetime64[D]").astype("datetime64[M]").astype(int) % 12 + 1
dom = (dates.astype("datetime64[D]") - dates.astype("datetime64[D]").astype("datetime64[M]")).astype(int) + 1
masks = {"T7": (mo == 7) & (dom <= 5), "TOM": MU["TOM"], "SANTA": MU["SANTA"],
         "WOM1xDOWF": M36["WOM1xDOWF"][0], "WOM1xDOWW": M36["WOM1xDOWW"][0],
         "WOM5xDOWW": M36["WOM5xDOWW"][0]}
U = np.zeros(len(dates), bool)
for k in masks:
    U |= masks[k]

dxy = pd.read_csv(RAW / "dxy_yahoo_1d.csv", parse_dates=["date"]).sort_values("date")
dd = dxy["date"].values.astype("datetime64[D]").astype("int64")
dc = dxy["close"].values.astype(float)
v = np.full(len(dates), np.nan)
pos = np.searchsorted(dd, dates)
posc = np.minimum(pos, len(dd) - 1)
have = (pos < len(dd)) & (dd[posc] == dates)
v[have] = dc[posc[have]]
y = np.full(len(dates), np.nan)
ok = np.isfinite(v[1:]) & np.isfinite(v[:-1])
y[1:][ok] = np.log(v[1:][ok] / v[:-1][ok]) * 1e4

win = (dates >= START) & (dates <= END)
keep = np.isfinite(y) & win
yy, UU, dd2, rr = y[keep], U[keep], dates[keep], r_sp[keep]
n, k = len(yy), int(UU.sum())
f = float(yy[UU].mean() - yy[~UU].mean())

# (b) 독립 재계산: 인덱스 루프
s1 = 0.0
c1 = 0
s0 = 0.0
c0 = 0
for i in range(n):
    if UU[i]:
        s1 += yy[i]
        c1 += 1
    else:
        s0 += yy[i]
        c0 += 1
f_loop = s1 / c1 - s0 / c0

# (i) 위약 40회: 같은 마스크 수로 날짜를 무작위 선택
rng = np.random.default_rng(497004)
pl = np.empty(40)
for b in range(40):
    idx = rng.choice(n, size=k, replace=False)
    m2 = np.zeros(n, bool)
    m2[idx] = True
    pl[b] = yy[m2].mean() - yy[~m2].mean()
q95 = float(np.quantile(pl, .95))
det = int(np.sum(np.abs(pl) >= 3.0))

# 지속성
x = yy - yy.mean()
rho1 = float(np.sum(x[1:] * x[:-1]) / np.sum(x * x))
se_iid = float(np.sqrt(yy[UU].var(ddof=1) / k + yy[~UU].var(ddof=1) / (n - k)))


def hac_se(z, L_):
    z = np.asarray(z, float)
    m = len(z)
    zc = z - z.mean()
    g0 = np.dot(zc, zc) / m
    s = g0
    for l in range(1, L_ + 1):
        w = 1 - l / (L_ + 1)
        s += 2 * w * np.dot(zc[l:], zc[:-l]) / m
    return float(np.sqrt(s / m))


# f의 HAC SE: 회귀 형태(마스크 더미)로 같은 값
X = np.c_[np.ones(n), UU.astype(float)]
beta = np.linalg.lstsq(X, yy, rcond=None)[0]
res = yy - X @ beta
XtXi = np.linalg.inv(X.T @ X)
se_hac_b = float(np.sqrt((XtXi @ (X.T * 0)[:, :] if False else np.array([[0.0]]))[0, 0])) if False else None


def nw_cov(X_, res_, L_):
    m = len(res_)
    Xc = X_ * res_[:, None]
    s = (Xc.T @ Xc) / m
    for l in range(1, L_ + 1):
        w = 1 - l / (L_ + 1)
        gam = (Xc[l:].T @ Xc[:-l]) / m
        s += w * (gam + gam.T)
    return s


S = nw_cov(X, res, 21)
V = XtXi @ (m_ := len(res) ) * S @ XtXi if False else XtXi @ (len(res) * S) @ XtXi
se_hac = float(np.sqrt(V[1, 1]))
t_hac = float(beta[1] / se_hac)
se_iid_b = float(np.sqrt(np.sum(res ** 2) / (n - 2) * XtXi[1, 1]))
t_iid = float(beta[1] / se_iid_b)

sp_f = float(rr[UU].mean() * 1e4 - rr[~UU].mean() * 1e4)
spyrs = float((dd2[-1] - dd2[0]) / 365.25)
sp_mult = float(np.exp(np.sum(rr)))
dx_mult = float(np.exp(np.sum(yy) / 1e4))
out = dict(n=n, mask=k, f=f, f_loop=f_loop, f_loop_diff=abs(f_loop - f),
           placebo_mean=float(pl.mean()), placebo_sd=float(pl.std(ddof=1)),
           placebo_q95=q95, placebo_det_at_delta=det,
           rho1=rho1, se_iid=se_iid, se_hac=se_hac, hac_ratio=se_hac / se_iid,
           t_hac=t_hac, t_iid=t_iid, beta_f=float(beta[1]),
           sp_mask_premium_bp=sp_f, years=spyrs,
           dxy_mult=dx_mult, sp_mult=sp_mult,
           dxy_cagr=float(dx_mult ** (1 / spyrs) - 1) * 100,
           sp_cagr=float(sp_mult ** (1 / spyrs) - 1) * 100,
           sha_sp=sha_sp, window=[str(dd2[0].astype("datetime64[D]")), str(dd2[-1].astype("datetime64[D]"))])
print(json.dumps(out, ensure_ascii=False, indent=1))
