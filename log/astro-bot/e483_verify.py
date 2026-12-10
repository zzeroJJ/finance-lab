"""e483 독립 재계산 — pandas 경로로 f와 마스크일·비마스크일 평균을 다시 낸다.

driver.py와 다른 방식: pandas DataFrame, qcut 층화, numpy 루프 없이 벡터 연산.
"""
import importlib.util
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).parent
ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
EXP = ROOT / "projects/astro/experiments/e483_mask_spread"
spec = importlib.util.spec_from_file_location("d", EXP / "driver.py")
drv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drv)

dates, S, vol, ok, U, m, sha_sp, sha_v, info = drv.build()

spy = pd.read_csv(ROOT / "data/raw/spy_yahoo_1d.csv")
spy["date"] = pd.to_datetime(spy["date"]).dt.date
df = pd.DataFrame({"date": pd.to_datetime([str(d) for d in dates]).date})
df["S"] = S
df["vol"] = vol
df["mask"] = U
df = df.dropna(subset=["S"])

lo_w, hi_w = df["S"].quantile([0.01, 0.99])
df["Sw"] = df["S"].clip(lo_w, hi_w)
df["dec"] = pd.qcut(df["vol"], 10, labels=False, duplicates="drop")

rows = []
for d, g in df.groupby("dec"):
    a = g.loc[g["mask"], "Sw"]
    b = g.loc[~g["mask"], "Sw"]
    if len(a) < 5 or len(b) < 5:
        continue
    rows.append(a.mean() - b.mean())
f_indep = float(np.mean(rows))

# 두 날 창 S를 pandas shift로 다시 만들기(독립 경로)
s2 = spy.set_index("date")
lnhl = np.log(s2["high"] / s2["low"])
r = lnhl.reindex(df["date"]).values
hi = s2["high"].reindex(df["date"]).values
lo = s2["low"].reindex(df["date"]).values
K2 = 3.0 - 2 * np.sqrt(2.0)


def pair(h1, l1, h2, l2):
    beta = np.log(h1 / l1) ** 2 + np.log(h2 / l2) ** 2
    gam = np.log(np.maximum(h1, h2) / np.minimum(l1, l2)) ** 2
    al = (np.sqrt(2 * beta) - np.sqrt(beta)) / K2 - np.sqrt(gam / K2)
    return 2 * (np.exp(al) - 1) / (1 + np.exp(al)) * 1e4


prev_a = pair(np.roll(hi, 1), np.roll(lo, 1), hi, lo)
next_b = pair(hi, lo, np.roll(hi, -1), np.roll(lo, -1))
S_alt = 0.5 * (prev_a + next_b)
S_alt[0] = np.nan
S_alt[-1] = np.nan
dS = float(np.nanmax(np.abs(S_alt - df["S"].values)))

print({"f_indep": f_indep, "f_driver": float(drv.fstat(drv.np.clip(S, lo_w, hi_w), vol, U, ok)[0]),
       "diff": abs(f_indep - float(drv.fstat(np.clip(S, lo_w, hi_w), vol, U, ok)[0])),
       "max_abs_S_diff_vs_driver": dS,
       "n": int(len(df)), "n_mask": int(df["mask"].sum())})
