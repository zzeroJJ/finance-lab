"""bStocks 점검 4 — 헤지 품질: 현물 토큰과 무기한의 프리미엄·상관·펀딩 시간대."""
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


def kl(sym, market):
    base = ('https://fapi.binance.com/fapi/v1/klines' if market == 'f'
            else 'https://api.binance.com/api/v3/klines')
    k = get(f'{base}?symbol={sym}&interval=1d&limit=500')
    idx = pd.to_datetime([x[0] for x in k], unit='ms')
    return pd.Series([float(x[4]) for x in k], index=idx)


rows = []
detail = {}
for u in ('SOXL', 'SNDK', 'GOOGL', 'INTC', 'NVDA'):
    s = kl(u + 'BUSDT', 's')
    p = kl(u + 'USDT', 'f')
    j = pd.DataFrame({'spot': s, 'perp': p}).dropna()
    prem = j.perp / j.spot - 1
    rs, rp = j.spot.pct_change().dropna(), j.perp.pct_change().dropna()
    both = pd.concat([rs, rp], axis=1).dropna()
    detail[u] = dict(prem_mean_bp=round(float(prem.mean()) * 1e4, 2),
                     prem_sd_bp=round(float(prem.std()) * 1e4, 1),
                     prem_min_bp=round(float(prem.min()) * 1e4, 1),
                     prem_max_bp=round(float(prem.max()) * 1e4, 1),
                     corr=round(float(both.iloc[:, 0].corr(both.iloc[:, 1])), 4),
                     n=int(len(j)))
    rows.append((u, len(j), detail[u]))

for u, n, d in rows:
    print(f'{u:6s} n {n:4d} 프리미엄 평균 {d["prem_mean_bp"]:7.2f}bp sd {d["prem_sd_bp"]:6.1f}bp '
          f'최소 {d["prem_min_bp"]:8.1f} 최대 {d["prem_max_bp"]:8.1f} 상관 {d["corr"]:.4f}')

print()
print('=== SOXL 펀딩의 UTC 시간대 분포')
fr = get('https://fapi.binance.com/fapi/v1/fundingRate?symbol=SOXLUSDT&limit=500')
r = pd.Series([float(x['fundingRate']) for x in fr],
              index=pd.to_datetime([x['fundingTime'] for x in fr], unit='ms'))
print(r.groupby(r.index.hour).agg(['mean', 'count']).round(6).to_string())
print('0인 비율', round(float((r == 0).mean()), 3))

(OUT / '2026-11-22-bstocks-hedge.json').write_text(
    json.dumps({u: d for u, n, d in rows}, indent=1, ensure_ascii=False))
