import sys
from pathlib import Path

import numpy as np
import pandas as pd

ANN = 365.0


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    y = len(r) / ANN
    return (float(eq.iloc[-1] ** (1 / y) - 1), float((eq / eq.cummax() - 1).min()), len(r))


new = pd.read_csv('/tmp/slv/out/r0131_daily.csv', index_col=0, parse_dates=True).iloc[:, 0]
pub = pd.read_csv('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier/cache/raw/r0131_daily.csv',
                  index_col=0, parse_dates=True).iloc[:, 0]
lo, hi = pd.Timestamp('2020-04-13'), pd.Timestamp('2026-10-31')
print('공표 계열 창', pub.index[0].date(), pub.index[-1].date(), 'n', len(pub))
print('재계산 창   ', new.index[0].date(), new.index[-1].date(), 'n', len(new))
for name, s in (('공표', pub), ('재계산', new)):
    c, m, n = perf(s.loc[lo:hi])
    print(f'{name} 2020-04-13~2026-10-31  CAGR {c*100:.2f}%  MDD {m*100:.2f}%  n {n}')
j = new.loc[lo:hi].index.intersection(pub.loc[lo:hi].index)
d = (new.loc[j] - pub.loc[j])
print('겹치는 날', len(j), '일평균차 bp', round(float(d.mean() * 1e4), 2),
      '최대차 bp', round(float(d.abs().max() * 1e4), 1), '상관', round(float(np.corrcoef(new.loc[j], pub.loc[j])[0, 1]), 6))
print('11월 재계산', len(new.loc['2026-11-01':]), '일', round((1 + new.loc['2026-11-01':]).prod() - 1, 4))
