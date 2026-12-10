"""e503 독립 재계산 + 자기검정 기록. driver.py를 import하지 않고 pandas groupby로 다시 센다."""
import json
import numpy as np
import pandas as pd

ROOT = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
SP = f"{ROOT}/data/raw/sp500_yahoo_1d_20261022.csv"
BUNDLE = f"{ROOT}/data/raw/global_index_bundle_20261022"
WHITE = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
         "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]

df = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date")
df = df[(df.Date >= "1928-01-03") & (df.Date <= "2026-10-22")].reset_index(drop=True)
df["y"] = 1e4 * np.log(df.Close / df.Close.shift(1))
df["gap"] = df.Date.diff().dt.days
df = df.dropna(subset=["y"])
df = df[(df.gap <= 10) & (df.y.abs() <= 2500)].copy()
df["dow"] = df.Date.dt.day_of_week
df["dom"] = df.Date.dt.day
mon = df[df.dow == 0]
mask = mon[(mon.dom >= 22) & (mon.dom <= 28)]
ctrl = mon[~((mon.dom >= 22) & (mon.dom <= 28))]
f = mask.y.mean() - ctrl.y.mean()
se = np.sqrt(mask.y.var(ddof=1) / len(mask) + ctrl.y.var(ddof=1) / len(ctrl))
f1 = mask[mask.Date < "1977-01-01"].y.mean() - ctrl[ctrl.Date < "1977-01-01"].y.mean()
f2 = mask[mask.Date >= "1977-01-01"].y.mean() - ctrl[ctrl.Date >= "1977-01-01"].y.mean()

rows = []
for nm in WHITE:
    d = pd.read_csv(f"{BUNDLE}/{nm}.csv", parse_dates=["Date"])
    d = d.sort_values("Date")[["Date", "Close"]].dropna().reset_index(drop=True)
    d["y"] = 1e4 * np.log(d.Close / d.Close.shift(1))
    d["gap"] = d.Date.diff().dt.days
    d = d.dropna(subset=["y"])
    d = d[(d.gap <= 10) & (d.y.abs() <= 2500)]
    d = d[(d.Date >= "1980-01-02") & (d.Date.dt.day_of_week == 0)]
    d["y"] = d.y - d.y.mean()
    d["m"] = (d.Date.dt.day >= 22) & (d.Date.dt.day <= 28)
    rows.append(d[["y", "m", "Date"]].assign(market=nm))
P = pd.concat(rows)
pf = P[P.m].y.mean() - P[~P.m].y.mean()

saved = json.load(open(f"{ROOT}/projects/astro/experiments/e503_wom4_monday/result.json"))
out = {
    "independent_f": float(f), "driver_f": saved["f_bp"], "diff_f": abs(float(f) - saved["f_bp"]),
    "independent_se_iid": float(se), "driver_se_iid": saved["se_iid"],
    "diff_se": abs(float(se) - saved["se_iid"]),
    "independent_f_first": float(f1), "independent_f_second": float(f2),
    "diff_halves": [abs(float(f1) - saved["halves"]["f_first"]), abs(float(f2) - saved["halves"]["f_second"])],
    "independent_panel_f": float(pf), "driver_panel_f": saved["panel"]["f_bp"],
    "diff_panel": abs(float(pf) - saved["panel"]["f_bp"]),
    "counts": [len(mask), len(ctrl), len(mon), len(df)],
    "driver_counts": saved["mask"],
}
out["h_all_diffs_lt_1e-9"] = all([out["diff_f"] < 1e-9, out["diff_se"] < 1e-9,
                                  out["diff_panel"] < 1e-9] + [d < 1e-9 for d in out["diff_halves"]])
json.dump(out, open(f"{ROOT}/log/astro-bot/e503_verify.json", "w"), indent=1, ensure_ascii=False)
print(json.dumps(out, indent=1, ensure_ascii=False))
