#!/usr/bin/env python3
"""C090 자료: Bitstamp BTC/USD 일별 종가 2011-08-18~2016-12-26 수집 → 공유 raw 등록.

공개 OHLC 엔드포인트(키 없음). 1,000봉씩 6회. 저장: <SHARED>/btc_spot_bitstamp_1d.csv (date,close)
"""
import csv, hashlib, json, time, urllib.request
from datetime import datetime, timezone
from pathlib import Path

SHARED = Path('/home/rakazo/shared/finance-lab-data/raw')
OUT = SHARED / 'btc_spot_bitstamp_1d.csv'
STOP = 1482710400  # 2016-12-26

rows = {}
start = 1313625600  # 2011-08-18
while start < STOP:
    u = f'https://www.bitstamp.net/api/v2/ohlc/btcusd/?step=86400&limit=1000&start={start}'
    with urllib.request.urlopen(u, timeout=30) as r:
        oh = json.load(r)['data']['ohlc']
    if not oh:
        break
    for x in oh:
        d = datetime.fromtimestamp(int(x['timestamp']), tz=timezone.utc).strftime('%Y-%m-%d')
        rows[d] = float(x['close'])
    last = int(oh[-1]['timestamp'])
    if last <= start:
        break
    start = last + 86400
    time.sleep(0.4)

with OUT.open('w', newline='') as f:
    w = csv.writer(f)
    w.writerow(['date', 'close'])
    for d in sorted(rows):
        w.writerow([d, rows[d]])

b = OUT.read_bytes()
print(f'{OUT}  rows {len(rows)}  {sorted(rows)[0]}~{sorted(rows)[-1]}  sha256 {hashlib.sha256(b).hexdigest()}')
