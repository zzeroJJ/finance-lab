"""C034 사후 진단(판정에 쓰지 않음). f 가 낮을 때 다음 수익이 어땠는가.

f 는 상한 1 에서 질량이 커서 사분위가 두 칸으로 접힌다. 그래서 f<0.80 / 0.80~0.95 / 0.95 이상
세 칸으로 나눈다. 경계는 진단용이고 판정 문턱이 아니다.
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw/r0131_daily.csv')
MIN_OBS = 60

df = pd.read_csv(RAW)
df.columns = ['date', 'r']
df['date'] = pd.to_datetime(df['date'])
r = df['r'].to_numpy()


def path(w):
    s = pd.Series(r)
    vol = s.rolling(w, min_periods=w).std(ddof=1) * math.sqrt(365.0)
    star = vol.expanding(min_periods=MIN_OBS).median()
    return (star / vol).clip(lower=0.0, upper=1.0).to_numpy()


out = {}
for w in (10, 20, 60):
    f = path(w)
    fa = np.concatenate([[np.nan], f[:-1]])
    pos = np.where(~np.isnan(fa))[0]
    ret = r[pos]
    fwd20 = np.array([r[i + 1:i + 21].sum() if i + 21 <= len(r) else np.nan for i in pos])
    groups = {'f<0.80': fa[pos] < 0.80,
              'f 0.80~0.95': (fa[pos] >= 0.80) & (fa[pos] < 0.95),
              'f>=0.95': fa[pos] >= 0.95}
    out[f'W{w}'] = {
        'corr_f_next_day': float(np.corrcoef(fa[pos], ret)[0, 1]),
        'groups': {k: {'days': int(v.sum()),
                       'next_day_bp': float(ret[v].mean() * 1e4),
                       'next_20d_bp': float(np.nanmean(fwd20[v]) * 1e4)} for k, v in groups.items()},
        'days_f_below_1': int((fa[pos] < 1.0).sum()),
        'days_total': int(len(pos)),
    }
    print(f'W{w}', json.dumps(out[f'W{w}'], ensure_ascii=False))

Path(__file__).resolve().parent.joinpath('diag.json').write_text(
    json.dumps(out, indent=2, ensure_ascii=False))
