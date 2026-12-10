"""e493 독립 재계산 — driver.py와 다른 경로로 f를 다시 센다.

driver.py: numpy 배열·정수 날짜·직접 마스크 규칙.
이 스크립트: pandas DataFrame·groupby(연월)으로 마스크를 만들고 groupby(마스크)로 f를 낸다.
같은 창 S&P 마스크 프리미엄과 두 자산 사고보유도 적는다(보고용).
"""
import numpy as np
import pandas as pd
from pathlib import Path

RAW = Path.home() / "bots" / "cmwc4bsfib2bmx4s89cm8hrnc" / "finance-lab" / "data" / "raw"
START, END = "1968-04-01", "2026-02-25"

sp = pd.read_csv(RAW / "sp500_yahoo_1d_20261022.csv", usecols=["Date", "Close"]).rename(
    columns={"Date": "d", "Close": "v"})
sp["d"] = pd.to_datetime(sp["d"])
au = pd.read_csv(RAW / "lbma_gold_pm_1d.csv").rename(columns={"date": "d", "close": "v"})
au["d"] = pd.to_datetime(au["d"])

au = au.dropna().sort_values("d").drop_duplicates("d").reset_index(drop=True)
au["gap"] = au["d"].diff().dt.days
au["r"] = 1e4 * np.log(au["v"] / au["v"].shift(1))
au.loc[au["gap"] > 4, "r"] = np.nan
au.loc[au["r"].abs() > 2500, "r"] = np.nan

df = sp.merge(au[["d", "r"]], on="d", how="inner")
df = df[(df["d"] >= START) & (df["d"] <= END)].sort_values("d").reset_index(drop=True)

df["ym"] = df["d"].dt.to_period("M")
df["dom"] = df["d"].dt.day
df["mo"] = df["d"].dt.month
df["dow"] = df["d"].dt.dayofweek
df["wom"] = np.minimum((df["dom"] - 1) // 7 + 1, 5)

last = df.groupby("ym")["d"].transform("max") == df["d"]
df["TOM"] = last | (df["dom"] <= 3)
df["SANTA"] = ((df["mo"] == 12) & (df["dom"] >= 24)) | ((df["mo"] == 1) & (df["dom"] <= 2))
df["T7"] = (df["mo"] == 7) & (df["dom"] <= 5)
df["WOM1xDOWF"] = (df["wom"] == 1) & (df["dow"] == 4)
df["WOM1xDOWW"] = (df["wom"] == 1) & (df["dow"] == 2)
df["WOM5xDOWW"] = (df["wom"] == 5) & (df["dow"] == 2)
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
df["U"] = df[NAMES].any(axis=1) & df["r"].notna()

g = df.dropna(subset=["r"]).groupby("U")["r"].agg(["count", "mean"])
f = float(g.loc[True, "mean"] - g.loc[False, "mean"])
sp_r = df["U"].sum(), len(df.dropna(subset=["r"]))
print("mask/non", g["count"].to_dict())
print("mean_mask %.4f mean_non %.4f f %.4f" % (g.loc[True, "mean"], g.loc[False, "mean"], f))

# 같은 창 S&P 마스크 프리미엄(참고)
spx = sp.sort_values("d").dropna().reset_index(drop=True)
spx["rs"] = 1e4 * np.log(spx["v"] / spx["v"].shift(1))
spx = spx[(spx["d"] >= START) & (spx["d"] <= END)].merge(df[["d", "U"]], on="d", how="left")
spx["U"] = spx["U"].fillna(False)
gg = spx.dropna(subset=["rs"]).groupby("U")["rs"].agg(["count", "mean"])
print("SP same window: mask %.4f non %.4f f %.4f (n %d/%d)" % (
    gg.loc[True, "mean"], gg.loc[False, "mean"], gg.loc[True, "mean"] - gg.loc[False, "mean"],
    gg.loc[True, "count"], gg.loc[False, "count"]))


def bh(d, v):
    d = pd.to_datetime(d).values
    v = np.asarray(v, float)
    yrs = (d[-1] - d[0]) / np.timedelta64(1, "D") / 365.25
    cagr = 100 * ((v[-1] / v[0]) ** (1 / yrs) - 1)
    peak = np.maximum.accumulate(v)
    mdd = 100 * float(np.min(v / peak - 1))
    return dict(years=round(float(yrs), 3), cagr=round(float(cagr), 4),
                mdd=round(mdd, 3), mult=round(float(v[-1] / v[0]), 3))


auw = au[(au["d"] >= START) & (au["d"] <= END)]
print("gold BH", bh(auw["d"], auw["v"]))
spw = sp[(sp["d"] >= START) & (sp["d"] <= END)]
print("SP BH", bh(spw["d"], spw["v"]))
print("gold last/first", df["d"].iloc[-1].date(), df["d"].iloc[0].date(), len(df))
