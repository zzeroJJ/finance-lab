"""Binance 현물 BTCUSDT 1시간 봉 수집 — 분기물 일봉과 같은 시계에 맞추기 위해.

분기물 일봉 라벨 D의 종가는 D+1 08:00 UTC 근처(정산 시계)로 확인됐다. 두 다리를 같은
시각에 맞추려면 현물도 시간봉이 필요하다.
"""
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

OUT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/data/raw/'
           'btcusdt_spot_1h.csv')
BASE = 'https://api.binance.com/api/v3/klines'
START = 1577836800000  # 2020-01-01
rows = []
t = START
while True:
    url = f'{BASE}?symbol=BTCUSDT&interval=1h&limit=1000&startTime={t}'
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        d = json.load(r)
    if not d:
        break
    rows += [(x[0], float(x[4])) for x in d]
    t = d[-1][0] + 3600_000
    time.sleep(0.15)
    if len(rows) % 10000 < 1000:
        print(len(rows), flush=True)
d = pd.DataFrame(rows, columns=['ts', 'close']).drop_duplicates('ts')
d['ts'] = pd.to_datetime(d['ts'], unit='ms')
d.to_csv(OUT, index=False)
print('saved', len(d), d['ts'].min(), d['ts'].max())
