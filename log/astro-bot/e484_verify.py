"""e484 독립 재계산 — 그룹 정의를 따로 만들고 pandas groupby로 f를 다시 낸다."""
import pandas as pd, numpy as np, importlib.util
from pathlib import Path
A = Path("/home/rakazo/finance-lab-shared/raw")
if not (A / "sp500_yahoo_1d_20261022.csv").exists():
    A = Path("/home/rakazo/shared/finance-lab-data/raw")
P = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro")
s = importlib.util.spec_from_file_location("e458d", P / "experiments/e458_phpre_book_marginal/driver.py")
m = importlib.util.module_from_spec(s); s.loader.exec_module(m)
dates, r, mk, rfb, sha, miss = m.build()
NAMES = m.NAMES
d = pd.Series(dates, dtype="int64").astype("datetime64[D]")
ret = pd.Series(r, index=d)
flag = {}
for k in NAMES:
    flag[k] = pd.Series(mk[k], index=d)
F = pd.DataFrame(flag)
cnt = F.sum(axis=1)
g2 = cnt >= 2; g1 = cnt == 1; nm = cnt == 0
prem2 = ret[g2].mean() - ret[nm].mean()
prem1 = ret[g1].mean() - ret[nm].mean()
print("n", len(ret), int(g2.sum()), int(g1.sum()), int(nm.sum()))
print("f_indep", round(float(prem2 - prem1), 6))
print("prem2", round(float(prem2), 4), "prem1", round(float(prem1), 4))
cut = pd.Timestamp("2007-01-01")
x = ret.index
h1 = x < np.datetime64("2007-01-01"); h2 = ~h1
f = lambda m_: float((ret[g2 & m_].mean() - ret[nm & m_].mean()) - (ret[g1 & m_].mean() - ret[nm & m_].mean()))
print("halves", round(f(h1), 4), round(f(h2), 4))
