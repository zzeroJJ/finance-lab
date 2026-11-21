"""bStocks 점검 3 — 펀딩의 모양, 유동성, 프리미엄.

평균이 높아도 소수 사건에 몰려 있으면 캐리로 쓸 수 없다. 중위·상위 기여·거래대금을 같이 본다.
"""
import json
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

OUT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/log/coin-bot')
SYMS = ['AGPU', 'GPRO', 'PDD', 'CYPH', 'GEV', 'KSTR', 'AAOI', 'GOOGL', 'INTC',
        'SOXL', 'NVDA', 'TSLA', 'MSTR', 'SNDK', 'TQQQ', 'NBIS']

rows = []
for u in SYMS:
    perp, spot = u + 'USDT', u + 'BUSDT'
    fr = get(f'https://fapi.binance.com/fapi/v1/fundingRate?symbol={perp}&limit=1000')
    r = pd.Series([float(x['fundingRate']) for x in fr],
                  index=pd.to_datetime([x['fundingTime'] for x in fr], unit='ms'))
    tot = r.sum()
    top1 = r.nlargest(max(1, int(len(r) * 0.01))).sum()
    d = r.groupby(r.index.floor('D')).sum()
    pv = get(f'https://fapi.binance.com/fapi/v1/ticker/24hr?symbol={perp}')
    sv = get(f'https://api.binance.com/api/v3/ticker/24hr?symbol={spot}')
    rows.append(dict(
        und=u, n=len(r),
        ann_mean=round(float(r.sum() / len(r) * 3 * 365), 4),
        ann_median=round(float(r.median() * 3 * 365), 4),
        top1_share=round(float(top1 / tot), 3) if tot else None,
        neg_days=round(float((d < 0).mean()), 3),
        perp_vol_M=round(float(pv['quoteVolume']) / 1e6, 2),
        spot_vol_M=round(float(sv['quoteVolume']) / 1e6, 2),
    ))
    time.sleep(0.05)

t = pd.DataFrame(rows)
pd.set_option('display.width', 200)
print(t.to_string(index=False))
t.to_csv(OUT / '2026-11-22-bstocks-shape.csv', index=False)
print()
print('스팟 거래대금 5M 이상 & 30일 연율 > 8.5%:',
      t[(t.spot_vol_M >= 5)].und.tolist())
