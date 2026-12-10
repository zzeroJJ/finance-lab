#!/usr/bin/env python3
"""C089 자료: blockchain.info 일별 해시레이트(BTC 네트워크 추정 해시파워, TH/s).

무료 공개 charts API(timespan=all, sampled=false). x=epoch초(일 경계는 UTC 00:00),
y=TH/s. 0으로 찍힌 초기 날(2009~2010)은 버린다.
"""
from __future__ import annotations

import json
import urllib.request
from pathlib import Path

import pandas as pd

SHARED = Path('/home/rakazo/shared/finance-lab-data/raw')
OUT = SHARED / 'btc_hashrate_daily.csv'
URL = 'https://api.blockchain.info/charts/hash-rate?timespan=all&format=json&sampled=false'


def main() -> int:
    raw = json.loads(urllib.request.urlopen(URL, timeout=120).read().decode())
    vals = raw['values']
    df = pd.DataFrame(vals)
    df['date'] = pd.to_datetime(df.x, unit='s').dt.normalize()
    df['hashrate_ths'] = df.y.astype(float)
    df = df[df.hashrate_ths > 0].drop_duplicates('date', keep='last')
    df = df[['date', 'hashrate_ths']].sort_values('date').reset_index(drop=True)
    df.to_csv(OUT, index=False, date_format='%Y-%m-%d')
    print(f'{OUT} {len(df)}행 {df.date.min().date()}~{df.date.max().date()}')
    print('단위', raw['unit'], '| 마지막 3행')
    print(df.tail(3).to_string(index=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
