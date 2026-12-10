"""e512 독립 점검 — driver.py와 코드를 공유하지 않고 f를 다시 센다.

f = 시장별 (4째주 월요일 평균 − 그 밖의 월요일 평균)의 가중 평균,
가중치 n1·n0/(n1+n0). pandas groupby만 쓴다.
"""
import numpy as np
import pandas as pd
from pathlib import Path

ROOT = Path.home() / "bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
BUNDLE = ROOT / "data/raw/global_index_bundle_20261022"
SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
START, END = pd.Timestamp("1980-01-02"), pd.Timestamp("2026-10-22")

rows = []
for s in SYMS:
    df = pd.read_csv(BUNDLE / f"{s}.csv", parse_dates=["Date"])[["Date", "Close"]].dropna()
    df = df.sort_values("Date").drop_duplicates("Date")
    df["gap"] = df["Date"].diff().dt.days
    df["r"] = 1e4 * np.log(df["Close"] / df["Close"].shift(1))
    df.loc[(df["gap"] > 10) | (df["r"].abs() > 2500), "r"] = np.nan
    df["sym"] = s
    rows.append(df)
d = pd.concat(rows).dropna(subset=["r"])
d = d[(d["Date"] >= START) & (d["Date"] <= END)]
d["is_mon"] = d["Date"].dt.dayofweek == 0
d["w4"] = d["is_mon"] & d["Date"].dt.day.between(22, 28)

mon = d[d["is_mon"]]
g = mon.groupby(["sym", "w4"])["r"].agg(["count", "mean"])
ds, ws, tab = [], [], []
for s in SYMS:
    a = g.loc[(s, True)]
    b = g.loc[(s, False)]
    n1, n0 = a["count"], b["count"]
    ds.append(a["mean"] - b["mean"])
    ws.append(n1 * n0 / (n1 + n0))
    tab.append((s, int(n1), round(a["mean"], 3), int(n0), round(b["mean"], 3),
                round(a["mean"] - b["mean"], 3)))
f = float(np.sum(np.array(ws) * np.array(ds)) / np.sum(ws))
print("n_rows", len(d), "n_mask_obs", int(d["w4"].sum()),
      "n_other_mon", int((d["is_mon"] & ~d["w4"]).sum()))
print("f", round(f, 6))
print("market  n1  mean4  n0  mean_other  diff")
for t in tab:
    print(*t)
