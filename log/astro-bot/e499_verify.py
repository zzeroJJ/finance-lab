"""e499 독립 점검 — 다른 경로로 f·MDE·반쪽·B&H를 다시 낸다."""
import json
import numpy as np, pandas as pd
P = "/home/rakazo/shared/finance-lab-data/raw/sp500_yahoo_1d_20261022.csv"
df = pd.read_csv(P, parse_dates=["Date"]).sort_values("Date").reset_index(drop=True)
df["r"] = np.log(df.Close).diff() * 1e4
df = df[(df.Date >= "1928-01-03") & (df.Date <= "2026-10-22")].reset_index(drop=True)
df = df.dropna(subset=["r"]).reset_index(drop=True)
df["dow"] = df.Date.dt.day_of_week
df["rk"] = df.groupby(df.Date.dt.to_period("M")).cumcount() + 1
tw = df[df.dow.isin([1, 2])]
mid = tw[tw.rk.between(6, 15)]
non = tw[~tw.rk.between(6, 15)]
f = mid.r.mean() - non.r.mean()
n1, n2 = len(mid), len(non)
se_iid = float(np.sqrt(mid.r.var(ddof=1) / n1 + non.r.var(ddof=1) / n2))
sd1, sd2 = mid.r.std(ddof=1), non.r.std(ddof=1)
pooled = float(np.sqrt(((n1-1)*sd1**2 + (n2-1)*sd2**2)/(n1+n2-2)))
se_pool = pooled*np.sqrt(1/n1+1/n2)
split = pd.Timestamp("1977-01-01")
h1m = mid[mid.Date < split]; h1n = non[non.Date < split]
h2m = mid[mid.Date >= split]; h2n = non[non.Date >= split]
bh = df.Close.iloc[-1] / df.Close.iloc[0]
yrs = (df.Date.iloc[-1] - df.Date.iloc[0]).days / 365.25
cagr = bh ** (1 / yrs) - 1
mdd = float((df.Close / df.Close.cummax() - 1).min())
out = dict(
    n=len(df), n_tue_wed=len(tw), n_mid=n1, n_nonmid=n2,
    f=float(f), mean_mid=float(mid.r.mean()), mean_non=float(non.r.mean()),
    se_iid=se_iid, se_pooled=se_pool, mde_pre_registered=2.8*se_iid, mde_pooled=2.8*se_pool,
    delta_star=6.60,
    half1=float(h1m.r.mean()-h1n.r.mean()), n_h1=len(h1m),
    half2=float(h2m.r.mean()-h2n.r.mean()), n_h2=len(h2m),
    bh_multiple=float(bh), bh_cagr=float(cagr), bh_mdd=mdd, years=float(yrs),
    weekdays={int(d): float(tw[tw.dow==d].r.mean()) for d in (1,2)},
)
print(json.dumps(out, ensure_ascii=False, indent=1))
