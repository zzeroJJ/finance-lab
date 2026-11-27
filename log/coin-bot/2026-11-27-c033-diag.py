"""C033 진단: 왜 슬리브 단독이 -39%인지 본다. (실험 아님, 로그용)"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/experiments/C033_funding_sleeve')
spec = importlib.util.spec_from_file_location('c033', HERE / 'measure.py')
mod = importlib.util.module_from_spec(spec)
sys.modules['c033'] = mod
spec.loader.exec_module(mod)

P = mod.panels()
F = P['fund']
print('펀딩 패널', F.shape, F.index[0].date(), F.index[-1].date())
f7 = F.rolling(7, min_periods=4).sum()
q = f7.stack().describe(percentiles=[.01, .05, .5, .95, .99])
print('7일 펀딩 합 분포\n', q.round(5).to_string())
print('연율 환산 1%/99%:', round(float(q.loc['1%'] * 365) * 100, 1), round(float(q.loc['99%'] * 365) * 100, 1), '%')

sv = mod.sleeve(P, 2, 'fund')
ii = sv['ret'].loc[mod.LO:mod.HI].index
print('k 통계', round(float(sv['gross'].loc[ii].mean()), 4), '회전', round(float(sv['turn'].loc[ii].sum()), 1))
r = sv['ret'].loc[ii]
print('일평균', float(r.mean() * 1e4), 'bp, 일변동', float(r.std() * 1e4), 'bp')
contrib = r.groupby(r.index.to_period('Q')).sum()
print('분기 합 하위')
print((contrib.sort_values().head(6) * 100).round(1).to_string())
print('분기 합 상위')
print((contrib.sort_values().tail(4) * 100).round(2).to_string())
w = sv['last']
print('최근 보유')
print(w[w.abs() > 1e-9].round(4).to_string())
