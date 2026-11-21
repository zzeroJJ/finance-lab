"""bStocks 점검 2 — 토큰화 주식 전 유니버스의 펀딩 수준.

스팟 B토큰(bStocks)과 TRADIFI 무기한을 짝지어, 펀딩을 받는 다리(숏)의 연율 수익을
전 종목에 대해 계산하고 현재 수준으로 정렬한다. 판정이 아니라 점검이므로 등급 없음.
"""
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)

RAW = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/data/raw')
OUT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/log/coin-bot')

spot = get('https://api.binance.com/api/v3/exchangeInfo')
tok = {}
for s in spot['symbols']:
    ba = s['baseAsset']
    if s['symbol'].endswith('USDT') and ba.endswith('B') and s['status'] == 'TRADING':
        tok[ba[:-1]] = s['symbol']          # TSLAB -> TSLABUSDT

f = get('https://fapi.binance.com/fapi/v1/exchangeInfo')
tr = {s['symbol']: s for s in f['symbols']
      if s.get('contractType') == 'TRADIFI_PERPETUAL'}

pairs = []
for und, spot_sym in tok.items():
    perp = und + 'USDT'
    if perp in tr:
        pairs.append((und, spot_sym, perp))
print('짝 맞는 종목', len(pairs), '/ 스팟 토큰', len(tok), '/ TRADIFI', len(tr))
print('짝 없음(참고):', sorted(set(tok) - {p[0] for p in pairs})[:10])

rows = []
for und, spot_sym, perp in pairs:
    try:
        fr = get(f'https://fapi.binance.com/fapi/v1/fundingRate?symbol={perp}&limit=1000')
    except Exception as e:  # noqa: BLE001
        print(' ', perp, 'ERR', repr(e)[:40]); continue
    if not fr:
        continue
    t = pd.to_datetime([x['fundingTime'] for x in fr], unit='ms', utc=True).tz_convert(None)
    r = pd.Series([float(x['fundingRate']) for x in fr], index=t).sort_index()
    per_day = r.groupby(r.index.floor('D')).sum()
    last = r.index[-1]
    def ann(series):
        return float(series.sum() / max(1e-9, (series.index[-1] - series.index[0]).days + 1) * 365)
    rows.append(dict(
        und=und, spot=spot_sym, perp=perp, n=len(r),
        first=str(r.index[0].date()), last=str(last.date()),
        intervals_per_day=round(len(r) / max(1, (last - r.index[0]).days + 1), 2),
        ann_full=round(ann(r), 4),
        ann_30d=round(float(per_day.iloc[-30:].mean() * 365), 4),
        ann_90d=round(float(per_day.iloc[-90:].mean() * 365), 4),
        pos_share=round(float((r > 0).mean()), 3),
    ))
    time.sleep(0.05)

t = pd.DataFrame(rows).sort_values('ann_30d', ascending=False)
t.to_csv(OUT / '2026-11-22-bstocks-funding.csv', index=False)
pd.set_option('display.width', 200)
print()
print(t.to_string(index=False))
print()
print('30일 연율 중위', round(t.ann_30d.median(), 4), '평균', round(t.ann_30d.mean(), 4),
      '> 8.5% 종목', int((t.ann_30d > 0.085).sum()), '> 5% 종목', int((t.ann_30d > 0.05).sum()))
(OUT / '2026-11-22-bstocks-funding.json').write_text(
    json.dumps(t.to_dict('records'), indent=1, ensure_ascii=False))
