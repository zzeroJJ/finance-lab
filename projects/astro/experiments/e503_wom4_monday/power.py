"""e503 검정력 점검 — 점값은 보지 않고 SD·SE·MDE·일수만 출력한다."""
import numpy as np
import pandas as pd

KST = None
SP = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/data/raw/sp500_yahoo_1d_20261022.csv"
df = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
df = df[(df.Date >= "1928-01-03") & (df.Date <= "2026-10-22")].reset_index(drop=True)
close = df.Close.to_numpy(float)
y = 1e4 * np.log(close[1:] / close[:-1])
d = df.Date.to_numpy()[1:]
gap = (df.Date.diff().dt.days.to_numpy()[1:])
ok = (gap <= 10) & (np.abs(y) <= 2500)
y = y[ok]; d = d[ok]
dd = pd.to_datetime(d)
dow = dd.dayofweek.to_numpy()
dom = dd.day.to_numpy()
mon = dow == 0
w4 = (dom >= 22) & (dom <= 28)
m = mon & w4
n = len(y); n1 = int(m.sum()); n0 = int((mon & ~w4).sum())
sd = float(np.std(y, ddof=1))
sd1 = float(np.std(y[m], ddof=1)); sd0 = float(np.std(y[mon & ~w4], ddof=1))
se_iid = float(np.sqrt(sd1 ** 2 / n1 + sd0 ** 2 / n0))

rng = np.random.default_rng(503001)
B = 2000; L = 21
nb = int(np.ceil(n / L))
starts = rng.integers(0, n, size=(B, nb))
idx = (starts[:, :, None] + np.arange(L)[None, None, :]) % n
idx = idx.reshape(B, -1)[:, :n]
seb = []
for b in range(B):
    yy = y[idx[b]]; mm = m[idx[b]]
    a = yy[mm]; c = yy[~mm & (dow[idx[b]] == 0)]
    if len(a) < 10 or len(c) < 10:
        continue
    seb.append(np.sqrt(np.var(a, ddof=1) / len(a) + np.var(c, ddof=1) / len(c)))
se_boot = float(np.mean(seb))
print("n", n, "n1", n1, "n0", n0)
print("sd_all", round(sd, 4), "sd1", round(sd1, 4), "sd0", round(sd0, 4))
print("se_iid", round(se_iid, 4), "se_boot", round(se_boot, 4))
print("MDE_iid", round(2.8 * se_iid, 4), "MDE_boot", round(2.8 * se_boot, 4))
print("half1_n1", int(m[dd < "1977-01-01"].sum()), "half2_n1", int(m[dd >= "1977-01-01"].sum()))
