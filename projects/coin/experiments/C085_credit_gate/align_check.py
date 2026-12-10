import numpy as np, pandas as pd
import run as R
r, cash = R.load_book(); s = R.load_spread()
z = ((s - s.rolling(R.WIN_Z, min_periods=R.WIN_Z).mean())/s.rolling(R.WIN_Z, min_periods=R.WIN_Z).std(ddof=1))
f_credit = (z/2).clip(-1, 1)
m_credit = (1 - 0.5*f_credit).clip(*R.CAP)
f_app = R.to_crypto(f_credit, r); m_app = (1 - 0.5*f_app).clip(*R.CAP)
print("credit z around:")
print(z.loc["2022-02-22":"2022-03-03"].round(4).to_string())
print("crypto dates/z(prev credit obs)/f_app/m_app:")
idx = r.index[(r.index >= "2022-02-24") & (r.index <= "2022-03-03")]
for d in idx:
    prev = s.index[s.index < d][-1]
    print(f"  {d.date()} prev_credit {prev.date()} z {z.loc[prev]:+.4f} f_credit {f_credit.loc[prev]:+.4f} "
          f"f_app {f_app.loc[d]:+.4f} m_app {m_app.loc[d]:.4f} 기대 {float(min(max(1-0.5*f_credit.loc[prev],0.5),1.5)):.4f}")
# 대조 동일성 차이가 앞 20일에만 있는지
m = pd.Series(0.8, index=r.index); mb = m.expanding(min_periods=20).mean().shift(1).fillna(1.0)
d = (R.book(r, cash, m) - R.book(r, cash, mb)).abs()
print(f"대조차 최대 {float(d.max()):.3e}  발생 일자 {d.idxmax().date()}  "
      f"20일 뒤 최대 {float(d.iloc[20:].max()):.3e}  앞 20일 합 {float(d.iloc[:20].sum()):.3e}")
