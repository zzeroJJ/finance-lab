"""공표 계열은 그대로 두고 11월분만 덧붙인다.

- cache/raw/r0131_daily.csv : 2026-10-31 까지 + 재계산 11월 행
- cache/raw/sleeve_positions_1y.csv : 2026-10-31 까지 + 재계산 11월 행
"""
from pathlib import Path

import pandas as pd

PKG = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier/cache/raw')
NEW = Path('/tmp/slv/out')
CUT = pd.Timestamp('2026-10-31')

pub = pd.read_csv(PKG / 'r0131_daily.csv', index_col=0, parse_dates=True).iloc[:, 0]
new = pd.read_csv(NEW / 'r0131_daily.csv', index_col=0, parse_dates=True).iloc[:, 0]
add = new.loc[new.index > CUT]
out = pd.concat([pub, add])
assert out.index.is_unique
out.rename('0').to_csv(PKG / 'r0131_daily.csv', index_label='date', float_format='%.10g')
print('r0131_daily', pub.index[-1].date(), '->', out.index[-1].date(), 'n', len(out), '추가', len(add))

pos = pd.read_csv(PKG / 'sleeve_positions_1y.csv', parse_dates=['date'])
npos = pd.read_csv(NEW / 'sleeve_positions_1y.csv', parse_dates=['date'])
addp = npos[npos['date'] > CUT]
outp = pd.concat([pos, addp]).sort_values(['date', 'w'], ascending=[True, False])
outp.to_csv(PKG / 'sleeve_positions_1y.csv', index=False)
print('sleeve_positions', pos['date'].max().date(), '->', outp['date'].max().date(),
      '행', len(pos), '->', len(outp), '추가', len(addp))
print('11월 누적 R0131', round(float((1 + add).prod() - 1) * 100, 2), '%')
