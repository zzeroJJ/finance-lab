#!/usr/bin/env python3
"""C036 자료 수집 — 업비트 KRW-BTC 일봉 + FRED USDKRW(DEXKOUS).

공개 API만 쓴다. 저장소에는 넣지 않고 cache/raw 에만 둔다.
"""
import csv
import hashlib
import json
import os
import time
import urllib.request
from pathlib import Path

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
UPBIT = RAW / 'upbit_btc_krw_1d.csv'
FX = RAW / 'fx_usdkrw_fred.csv'


def get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            if i == tries - 1:
                raise
            time.sleep(1.5 * (i + 1))


def fetch_upbit():
    rows = {}
    to = ''
    for _ in range(60):
        url = 'https://api.upbit.com/v1/candles/days?market=KRW-BTC&count=200'
        if to:
            url += '&to=' + to
        js = get(url)
        if not js:
            break
        for c in js:
            d = c['candle_date_time_utc'][:10]
            rows[d] = dict(date=d, close=c['trade_price'], kst=c['candle_date_time_kst'],
                           vol=c['candle_acc_trade_volume'])
        oldest = min(c['candle_date_time_utc'] for c in js)
        nxt = oldest  # 'to' 는 배타적 상한이라 가장 오래된 봉 시각을 넘긴다
        if to == nxt:
            break
        to = nxt
        time.sleep(0.15)
        if oldest[:10] <= '2017-10-01':
            break
    ds = sorted(rows)
    with UPBIT.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['date', 'close_krw', 'close_kst_label'])
        for d in ds:
            w.writerow([d, f"{rows[d]['close']:.8f}", rows[d]['kst']])
    return ds


def fetch_fx():
    key = os.environ.get('FRED_API_KEY', '')
    url = ('https://api.stlouisfed.org/fred/series/observations?series_id=DEXKOUS'
           '&api_key=' + key + '&file_type=json&observation_start=2017-01-01')
    js = get(url)
    obs = [o for o in js['observations'] if o['value'] != '.']
    with FX.open('w', newline='') as f:
        w = csv.writer(f)
        w.writerow(['date', 'krw_per_usd'])
        for o in obs:
            w.writerow([o['date'], o['value']])
    return [o['date'] for o in obs]


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if __name__ == '__main__':
    ud = fetch_upbit()
    fd = fetch_fx()
    print('upbit', len(ud), ud[0], ud[-1], sha(UPBIT))
    print('fx   ', len(fd), fd[0], fd[-1], sha(FX))
