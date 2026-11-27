"""C031 보조 확인: 슬리브가 실제로 '펀딩을 계속 받는' 구조인지.

1) 펀딩 항이 수취였던 날 비율, 연 단위 합
2) 다리별 부호
3) 종목 단위: 진입 시 펀딩 부호가 보유 초기 7일 안에 뒤집힌 비율
"""
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXP = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/experiments')
C030 = EXP / 'C030_sleeve_breadth_odd' / 'measure.py'
C031 = EXP / 'C031_sleeve_attrib' / 'measure.py'


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


M = load(C030, 'c030')          # C031 이 'measure' 로 import 하는 대상
sys.modules['measure'] = M
S = load(C031, 'c031')

P = pd.read_pickle('/tmp/c030_panels.pkl')
sv = S.sleeve_parts(P, 4)
lo, hi = M.LO, M.HI
fund, long_f, short_f = sv['fund'].loc[lo:hi], sv['long_fund'].loc[lo:hi], sv['short_fund'].loc[lo:hi]
print('일수', len(fund))
print('펀딩이 수취(-)였던 날 %.1f%%' % (100 * (fund < 0).mean()))
print('연 합계 지불기준 %.2f%% | 롱 %.2f%% | 숏 %.2f%%' % (
    100 * fund.mean() * 365, 100 * long_f.mean() * 365, 100 * short_f.mean() * 365))

F = P['fund']
W = sv['last'].loc[lo:hi]
entries = flipped = 0
for i, t in enumerate(W.index):
    w = W.loc[t]
    held = w[w.abs() > 1e-9]
    prev = pd.Series(0.0, index=w.index) if i == 0 else W.iloc[i - 1]
    for k in held.index:
        if abs(prev.get(k, 0.0)) > 1e-9:
            continue
        f0 = F.loc[t, k]
        if pd.isna(f0) or f0 == 0:
            continue
        entries += 1
        s0 = np.sign(held[k] * f0)
        win = F.loc[t:, k].dropna().iloc[:7]
        if len(win) and (np.sign(held[k] * win) == -s0).any():
            flipped += 1
print('신규 진입 종목-회 %d, 진입 후 7일 내 부호 뒤집힘 %.1f%%' % (
    entries, 100 * flipped / max(entries, 1)))

# 롱·숏 각각: 보유 중 펀딩이 유리하게 유지된 날 비율
pos = sv['last'].loc[lo:hi]
fav = tot = 0
for t in pos.index:
    w = pos.loc[t]
    f = F.loc[t].reindex(w.index)
    m = (w.abs() > 1e-9) & f.notna()
    if not m.any():
        continue
    contrib = -(w[m] * f[m])   # +면 수취
    fav += int((contrib > 0).sum())
    tot += int(m.sum())
print('보유 종목-일 중 펀딩이 수취(+)였던 비율 %.1f%% (n=%d)' % (100 * fav / max(tot, 1), tot))
