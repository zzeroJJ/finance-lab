"""bStocks 점검 5 — 델타중립 캐리의 실측 성과와 펀딩의 시간 구조 (등급 없음).

현물 토큰 롱 + 무기한 숏. 손익 = 펀딩 수취 + 프리미엄 수렴 - 비용.
자본배수 1.0(현물이 담보 인정)과 1.33(불인정) 두 가지로 보여 준다.
"""
import json
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

OUT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/log/coin-bot')
FEE = 0.0010          # 왕복 10bp, 두 다리 합계


def kl(sym, market, limit=500):
    base = ('https://fapi.binance.com/fapi/v1/klines' if market == 'f'
            else 'https://api.binance.com/api/v3/klines')
    k = get(f'{base}?symbol={sym}&interval=1d&limit={limit}')
    idx = pd.to_datetime([x[0] for x in k], unit='ms')
    return pd.Series([float(x[4]) for x in k], index=idx)


def funding(sym, limit=1000):
    fr = get(f'https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}&limit={limit}')
    r = pd.Series([float(x['fundingRate']) for x in fr],
                  index=pd.to_datetime([x['fundingTime'] for x in fr], unit='ms'))
    return r.groupby(r.index.floor('D')).sum().sort_index()


rows, series = [], {}
for u in ('SOXL', 'SNDK', 'GOOGL', 'INTC', 'NVDA', 'MSTR', 'TQQQ'):
    s, p, fd = kl(u + 'BUSDT', 's'), kl(u + 'USDT', 'f'), funding(u + 'USDT')
    j = pd.DataFrame({'spot': s, 'perp': p}).dropna()
    j['fund'] = fd.reindex(j.index).fillna(0.0)
    r = (j.perp.pct_change().fillna(0) * 0 + j.fund) - 0  # 펀딩 수취(숏이 받음)
    basis = (j.perp / j.spot - 1)
    r = r + basis.diff().fillna(0) * -1                  # 프리미엄 축소 = 이익
    r = r - FEE * (j.index == j.index[0])                # 진입 비용 1회
    eq = (1 + r).cumprod()
    yrs = len(r) / 365.0
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    series[u] = r
    rows.append(dict(und=u, days=len(r), start=str(r.index[0].date()), end=str(r.index[-1].date()),
                     fund_sum=round(float(j.fund.sum()) * 100, 2),
                     basis_pct=round(float(basis.iloc[-1] - basis.iloc[0]) * 100, 2),
                     cagr=round(cagr * 100, 2), cagr_133=round(cagr / 1.33 * 100, 2),
                     mdd=round(mdd * 100, 2),
                     sd_ann=round(float(r.std()) * np.sqrt(365) * 100, 2)))

t = pd.DataFrame(rows)
pd.set_option('display.width', 220)
print(t.to_string(index=False))
t.to_csv(OUT / '2026-11-22-bstocks-carry.csv', index=False)

b = pd.DataFrame(series).dropna()
print()
print('7종목 평균 상관', round(float(b.corr().values[np.triu_indices(7, 1)].mean()), 3))
eq = (1 + b.mean(axis=1)).cumprod()
print('동일가중(7종목) CAGR', round(float(eq.iloc[-1] ** (365 / len(b)) - 1) * 100, 2),
      '%  MDD', round(float((eq / eq.cummax() - 1).min()) * 100, 2), '%')

fd = funding('SOXLUSDT')
print()
print('SOXL 펀딩 요일별 평균(연율 환산)', (fd.groupby(fd.index.dayofweek).mean() * 365 * 100).round(1).to_dict())
print('SOXL 일별 펀딩 acf1', round(float(fd.autocorr(1)), 3))
