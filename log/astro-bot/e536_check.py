"""e536 독립 점검 — driver.py와 코드를 공유하지 않고 f를 다시 센다.

마스크: 직전 관측일부터 달력일 간격이 2 또는 4~10 (휴장 직후 첫 세션).
f = 시장별 (첫 세션 평균 − 그 밖 평균)의 가중 평균, 가중치 n1·n0/(n1+n0).
"""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
BUNDLE = ROOT / "data/raw/e307_idx15_20261113"
START, END = pd.Timestamp("1980-01-02"), pd.Timestamp("2026-10-22")

rows = []
for p in sorted(BUNDLE.glob("*.csv")):
    if p.stem == "hashes":
        continue
    s = p.stem
    df = pd.read_csv(p, parse_dates=["Date"])[["Date", "Volume"]].dropna()
    df = df.sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)].reset_index(drop=True)
    df["pgap"] = df["Date"].diff().dt.days
    df["v0"] = df["Volume"].shift(1)
    ok = (df["Volume"] > 0) & (df["v0"] > 0) & (df["pgap"] <= 10)
    df["y"] = 100 * np.log(df["Volume"] / df["v0"])
    df.loc[~ok, "y"] = np.nan
    df["mask"] = df["pgap"].isin([2] + list(range(4, 11)))
    df["sym"] = s
    rows.append(df)

d = pd.concat(rows).dropna(subset=["y"])
st = d.groupby("sym")["y"].agg(["count", "mean", "var"]).rename(columns={"count": "n"})
msk = d[d["mask"]].groupby("sym")["y"].agg(["count", "mean", "var"]).rename(
    columns={"count": "n1", "mean": "a", "var": "v1"})
oth = d[~d["mask"]].groupby("sym")["y"].agg(["count", "mean"]).rename(
    columns={"count": "n0", "mean": "b"})
t = st.join(msk).join(oth)
keep = t[(t["n1"] >= 100) & (t["n"] >= 2000)].dropna()
w = keep["n1"] * keep["n0"] / keep["n"]
f = float((w * (keep["a"] - keep["b"])).sum() / w.sum())
print("markets", list(keep.index))
print("rows", len(d[d["sym"].isin(keep.index)]), "mask_days", int(keep["n1"].sum()),
      "share", round(100 * keep["n1"].sum() / len(d[d["sym"].isin(keep.index)]), 4))
print("a_minus_b", {k: round(v, 4) for k, v in (keep["a"] - keep["b"]).items()})
print("f", round(f, 6))
print("mean_mask", round(float(d[d["mask"] & d["sym"].isin(keep.index)]["y"].mean()), 4),
      "mean_other", round(float(d[~d["mask"] & d["sym"].isin(keep.index)]["y"].mean()), 4))
