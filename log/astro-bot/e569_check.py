"""e569 독립 점검 — driver.py와 코드를 공유하지 않고 f를 다시 센다.

f = 시장별 (마스크일 평균 − 비마스크일 평균)의 가중 평균, 가중치 n1*n0/(n1+n0).
pandas groupby만 쓴다. 규칙 7에 따라 experiments/가 아니라 log/astro-bot/에 둔다.
"""
import numpy as np
import pandas as pd
from pathlib import Path
import importlib.util

ROOT = Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal"
START, END = pd.Timestamp("1990-01-02"), pd.Timestamp("2026-10-22")
SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]

spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
dates, r, m9, rfb, sha, miss = m.build()
dates = np.asarray(dates)
if dates.dtype.kind == "i":
    dates = dates.astype("datetime64[D]")
U = np.zeros(len(dates), bool)
for k in m9:
    U |= np.asarray(m9[k], bool)
mask = pd.DataFrame({"Date": pd.to_datetime(pd.Series(dates)), "mask": U}).drop_duplicates("Date")

rows = []
for s in ["gspc"] + SYMS:
    p = SP if s == "gspc" else BUNDLE / f"{s}.csv"
    df = pd.read_csv(p, parse_dates=["Date"])[["Date", "Close"]].dropna().sort_values("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)].reset_index(drop=True)
    df["gap"] = df["Date"].diff().dt.days.fillna(99)
    df["r"] = 1e4 * np.log(df["Close"] / df["Close"].shift(1))
    df = df[(df["gap"] <= 10) & df["r"].notna() & (df["r"].abs() <= 2500)]
    df = df.merge(mask, on="Date", how="left")
    df["mask"] = df["mask"].fillna(False)
    df["sym"] = s
    rows.append(df[["sym", "Date", "r", "mask"]])
d = pd.concat(rows, ignore_index=True)
d["r"] = d["r"] - d.groupby("sym")["r"].transform("mean")

g = d.groupby(["sym", "mask"])["r"].mean().unstack("mask")
g.columns = ["m0", "m1"]
hm = d.groupby(["sym", "mask"])["r"].size().unstack("mask")
g["n0"], g["n1"] = hm[False], hm[True]
g["d"] = g["m1"] - g["m0"]
g["w"] = g["n1"] * g["n0"] / (g["n1"] + g["n0"])
f_indep = float((g["d"] * g["w"]).sum() / g["w"].sum())

print("rows", len(d), "mask_rows", int(d["mask"].sum()), "share", round(d["mask"].mean(), 4))
print("f_indep", round(f_indep, 6))
print("per_market_d", {k: round(v, 3) for k, v in g["d"].items()})
print("center_max", float(abs(d.groupby("sym")["r"].mean()).max()))
