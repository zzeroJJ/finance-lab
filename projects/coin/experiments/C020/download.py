"""C020 자료 수집 — Deribit BTC 분기물 일봉(만기 25개)과 현물 일봉.

만기 25개는 이미 확인한 이름 목록이고, 만기일은 이름에서 파싱한다.
만기 이후 봉은 Deribit이 마지막 값으로 채워서 돌려주므로, 수집 단계에서 만기일까지만 자른다.
"""
import json
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

ROOT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
OUT = ROOT / 'data' / 'raw' / 'deribit_quarterly'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://www.deribit.com/api/v2/public/'

NAMES = ['BTC-25DEC20', 'BTC-26MAR21', 'BTC-25JUN21', 'BTC-24SEP21', 'BTC-31DEC21',
         'BTC-25MAR22', 'BTC-24JUN22', 'BTC-30SEP22', 'BTC-30DEC22', 'BTC-31MAR23',
         'BTC-30JUN23', 'BTC-29SEP23', 'BTC-29DEC23', 'BTC-29MAR24', 'BTC-28JUN24',
         'BTC-27SEP24', 'BTC-27DEC24', 'BTC-28MAR25', 'BTC-27JUN25', 'BTC-26SEP25',
         'BTC-26DEC25', 'BTC-27MAR26', 'BTC-26JUN26', 'BTC-25SEP26', 'BTC-25DEC26']

MON = {m: i for i, m in enumerate(['JAN', 'FEB', 'MAR', 'APR', 'MAY', 'JUN', 'JUL',
                                   'AUG', 'SEP', 'OCT', 'NOV', 'DEC'], 1)}


def expiry_of(name):
    tail = name.split('-')[1]  # 25DEC20
    dd, mon, yy = tail[:2], tail[2:5], tail[5:]
    return datetime(2000 + int(yy), MON[mon], int(dd), 8, tzinfo=timezone.utc)


def get(url):
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=40) as r:
        return json.load(r)


def fetch(name):
    u = (BASE + f'get_tradingview_chart_data?instrument_name={name}'
               '&start_timestamp=1500000000000&end_timestamp=1800000000000&resolution=1D')
    r = get(u)['result']
    d = pd.DataFrame({'ts': r['ticks'], 'open': r['open'], 'high': r['high'],
                      'low': r['low'], 'close': r['close'], 'vol': r['volume']})
    d['date'] = pd.to_datetime(d['ts'], unit='ms', utc=True).dt.tz_localize(None).dt.normalize()
    exp = pd.Timestamp(expiry_of(name)).tz_localize(None).normalize()
    d = d[d['date'] <= exp].drop(columns=['ts'])
    return d, exp


def main():
    rows = []
    for n in NAMES:
        d, exp = fetch(n)
        pd.DataFrame({'date': d['date'].dt.strftime('%Y-%m-%d'),
                      'close': d['close'].astype(float)}).to_csv(
            OUT / f'{n}.csv', index=False)
        rows.append(dict(name=n, expiry=str(exp.date()), bars=len(d),
                         first=str(d['date'].min().date()), last=str(d['date'].max().date())))
        time.sleep(0.4)
    pd.DataFrame(rows).to_csv(OUT / '_contracts.csv', index=False)
    print(pd.DataFrame(rows).to_string(index=False))

    spot = pd.read_csv(ROOT / 'data' / 'raw' / 'btcusdt_binance_1d.csv',
                       parse_dates=['date'])
    print('spot', spot['date'].min().date(), spot['date'].max().date(), len(spot))


if __name__ == '__main__':
    main()
