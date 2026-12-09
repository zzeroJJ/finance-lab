"""q127 사후 진단(등급 무관): 국가 단면 모멘텀 신호의 단면 상관(IC)과 상위 3 대 하위 3 등가중 롱숏.
results.md §3에 적은 사후 수치를 재현한다. 판정에는 쓰지 않았다."""
import os, sys, importlib.util as IU
from pathlib import Path
import numpy as np, pandas as pd
os.environ["C0_EXE_LAG"]="0"; os.environ["C0_END"]="2026-11-30"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "code"))
_spec = IU.spec_from_file_location("q127run", str(Path(__file__).resolve().parent / "run.py"))
R = IU.module_from_spec(_spec); _spec.loader.exec_module(R)
import equity_daily as E, c0_lib as A, sleeves as S
A.COST_BPS = 0.0
D = E.load_q54().daily_assets(S.tb_month())
tb_d = pd.Series(np.asarray(D["tb"], float), index=pd.DatetimeIndex(D["tb"].index))
tb_m = R.month_ret(tb_d)
rdf = R.country_panel(tb_d)
months = pd.PeriodIndex(tb_m.index, freq="M")
EX = pd.DataFrame({t: R.month_ret(rdf[t]).reindex(months) for t in rdf.columns})
tb12 = (1 + tb_m.reindex(months)).rolling(12, min_periods=12).apply(np.prod, raw=True) - 1
cu12 = (1 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True) - 1
F = cu12.sub(tb12, axis=0)
med = F.median(axis=1); mad = F.sub(med, axis=0).abs().median(axis=1); sd = F.std(axis=1)
Z = F.sub(med, axis=0).div(mad.where(mad > 1e-12, sd), axis=0)
nxt = EX.shift(-1)
lo, hi = pd.Period("2004-01", "M"), pd.Period("2026-11", "M")
ics = []
for m in Z.index:
    if not (lo <= m <= hi):
        continue
    z, r = Z.loc[m].dropna(), nxt.loc[m].dropna()
    j = z.index.intersection(r.index)
    if len(j) >= 10:
        ics.append(float(np.corrcoef(z[j], r[j])[0, 1]))
ics = pd.Series(ics)
print("IC mean %.3f t %.2f n %d frac_pos %.2f" % (ics.mean(), ics.mean() / (ics.std() / np.sqrt(len(ics))), len(ics), (ics > 0).mean()))
rk = Z.rank(axis=1, ascending=False)
w = (rk <= 3).astype(float) / 3.0 - (rk > Z.shape[1] - 3).astype(float) / 3.0
ls = (w * nxt).sum(axis=1)
ls = ls[(ls.index >= lo) & (ls.index <= hi)].dropna()
print("top3/bot3 LS ann %.2f%% vol %.1f%% sharpe %.2f" % (((1 + ls.mean()) ** 12 - 1) * 100, ls.std() * np.sqrt(12) * 100, ls.mean() / ls.std() * np.sqrt(12)))
print("country ann mean:", {k: round(v, 1) for k, v in (((1 + EX[(EX.index >= lo) & (EX.index <= hi)].mean()) ** 12 - 1) * 100).items()})
