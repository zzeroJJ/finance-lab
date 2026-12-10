"""e485 독립 재계산 — driver.py와 다른 경로(pandas groupby, 경계 누적합으로 구간 길이)."""
import importlib.util, hashlib
from pathlib import Path
import numpy as np, pandas as pd

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"
s = importlib.util.spec_from_file_location("e458d", E458)
E = importlib.util.module_from_spec(s); s.loader.exec_module(E)

dates, r, m, rfb, sha_sp, miss = E.build()
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
U = np.zeros(len(dates), bool)
for k in NAMES9:
    U |= m[k]
df = pd.DataFrame({"d": dates, "y": r - rfb, "U": U})
lo = int(np.datetime64("1928-01-03", "D").astype("int64"))
hi = int(np.datetime64("2026-10-22", "D").astype("int64"))
df = df[(df.d >= lo) & (df.d <= hi)].reset_index(drop=True)
# 구간 길이: U가 바뀌는 지점의 누적합으로 그룹을 만들고 그룹 크기를 붙인다
uf = df.U.astype(int)
grp = (uf.diff().fillna(0) != 0).cumsum()
L = uf.groupby(grp).transform("size")
df["L"] = np.where(df.U, L, 0)
a = df[df.U & (df.L == 1)].y
b = df[df.U & (df.L >= 2)].y
f = a.mean() - b.mean()
sha_tr = hashlib.sha256((ROOT / "data/raw/sp500_yahoo_1d_20261022.csv").read_bytes()).hexdigest()
print(f"n_days {len(df)} n_mask {int(df.U.sum())} len1 {len(a)} len2p {len(b)}")
print(f"mean1 {a.mean():.10f} mean2 {b.mean():.10f} f {f:.10f} sha {sha_tr}")
print(f"diff_vs_driver {abs(f - (-5.963227538692227)):.12f}")
