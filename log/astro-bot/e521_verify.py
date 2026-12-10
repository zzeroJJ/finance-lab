"""e521 독립 재계산 — driver.py와 다른 구현(pandas groupby)으로 f·반쪽을 다시 낸다."""
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
t = pd.read_csv(ROOT / "data/raw/spy_yahoo_1d.csv", parse_dates=["date"])
t = t[(t.volume > 0) & (t.close > 0)].sort_values("date").drop_duplicates("date")
t = t[(t.date >= "1993-01-29") & (t.date <= "2026-10-22")].reset_index(drop=True)
t["y"] = 100.0 * np.log(t.volume / t.volume.shift(1))
t.loc[t.date.diff().dt.days > 10, "y"] = np.nan
t.loc[t.y.abs() > 300, "y"] = np.nan

d = t.date
mo = d.dt.month
dom = d.dt.day
dow = d.dt.dayofweek
wom = np.minimum((dom - 1) // 7 + 1, 5)
last = (mo != mo.shift(-1)) | (d.index == len(t) - 1)
m = pd.DataFrame({
    "T7": (mo == 7) & (dom <= 5),
    "TOM": last | (dom <= 3),
    "SANTA": ((mo == 12) & (dom >= 24)) | ((mo == 1) & (dom <= 2)),
    "WOM1xDOWF": (wom == 1) & (dow == 4),
    "WOM1xDOWW": (wom == 1) & (dow == 2),
    "WOM5xDOWW": (wom == 5) & (dow == 2),
})
U = m.any(axis=1)
ok = t.y.notna()

def f_of(mask, sub):
    s = t.loc[ok & sub]
    a = s.loc[mask[ok & sub], "y"].mean()
    b = s.loc[~mask[ok & sub], "y"].mean()
    return a - b, int(mask[ok & sub].sum())

f, nm = f_of(U, pd.Series(True, index=t.index))
f1, _ = f_of(U, d < "2010-01-01")
f2, _ = f_of(U, d >= "2010-01-01")
res = json.loads((ROOT / "projects/astro/experiments/e521_mask_liquidity/result.json").read_text())
print("verify f %.6f (driver %.6f, diff %.2e)" % (f, res["f"], abs(f - res["f"])))
print("verify half %+.6f / %+.6f (driver %+.4f / %+.4f)" % (f1, f2, res["half"][0], res["half"][1]))
print("verify mask days %d (driver %d)" % (nm, res["mask_days"]))
print("verify days %d (driver %d)" % (int(ok.sum()), res["days"]))
