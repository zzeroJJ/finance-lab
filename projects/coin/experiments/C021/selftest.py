"""C021 자기검정과 C020 대조 — 주입 회수, 위양성률, 두 거래소 계열 상관."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/'
            'projects/coin/experiments/C021')
C020 = HERE.parent / 'C020'
sys.path.insert(0, str(HERE))
import run as R21  # noqa: E402
sys.path.insert(0, str(C020))
import run as R20  # noqa: E402

OUT = {}


def inject(b_ann, seed=20261121):
    """b를 다음 날 손익에 주입: 기대 연 수익 = b_ann(연율) 기준 f 가중."""
    spot, frames, con = R21.load()
    d = R21.panel(spot, frames)
    d = d.copy()
    d['basis'] = b_ann
    f = R21.weights(d)
    d['Sret'] = d['Sret'] + f.shift(1).fillna(0.0) * (b_ann / 365.0)
    net, _, _ = R21.book(d, f)
    p = R21.perf(net)
    return dict(b_ann=b_ann, cagr=round(p['cagr'], 4), mdd=round(p['mdd'], 4),
                sr_m=round(p['sr_m'], 3))


for b in (0.0, 0.05, 0.10):
    OUT[f'inject_{int(b*100)}'] = inject(b)

# 위양성률: b를 무작위로 섞어(신호 무정보) p_main < .05 비율
rng = np.random.default_rng(20261122)
spot, frames, con = R21.load()
d0 = R21.panel(spot, frames)
fp, reps = 0, 60
for i in range(reps):
    d = d0.copy()
    d['basis'] = rng.permutation(d0['basis'].values)
    f = R21.weights(d)
    net, _, _ = R21.book(d, f)
    p = R21.perf(net)
    _, _, _, pm = R21.boot_test(p['months'], seeds=[20261122])
    fp += pm < 0.05
OUT['placebo'] = dict(reps=reps, fp_rate=round(fp / reps, 3))

# C020(Deribit)과 같은 창 대조
a = pd.read_csv(HERE / 'book_daily.csv', index_col=0, parse_dates=True)['net']
try:
    b20 = pd.read_csv(C020 / 'book_daily.csv', index_col=0, parse_dates=True)
    b20 = b20.iloc[:, 0]
except Exception:  # noqa: BLE001
    spot20, frames20, con20 = R20.load()
    d20 = R20.panel(spot20, frames20)
    b20, _, _ = R20.book(d20, R20.weights(d20))
x = pd.concat([a, b20], axis=1, keys=['binance', 'deribit']).dropna()
x = x[(x.index >= a.index[0])]
OUT['vs_c020'] = dict(n=int(len(x)), start=str(x.index[0].date()), end=str(x.index[-1].date()),
                      corr_daily=round(float(x.binance.corr(x.deribit)), 3),
                      corr_monthly=round(float(((1 + x).resample('ME').prod() - 1)
                                               .corr().iloc[0, 1]), 3),
                      binance_cagr=round(float((1 + x.binance).prod() ** (365 / len(x)) - 1), 4),
                      deribit_cagr=round(float((1 + x.deribit).prod() ** (365 / len(x)) - 1), 4))

(HERE / 'selftest.txt').write_text(json.dumps(OUT, indent=1, ensure_ascii=False))
print(json.dumps(OUT, indent=1, ensure_ascii=False))
