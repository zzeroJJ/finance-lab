"""C021 자료 수집 — Binance USDⓈ-M 분기물 일봉.

계약명 BTCUSDT_YYMMDD. 만기일은 이름에서 파싱한다. 상장 전 구간이 없으므로
각 계약의 첫 봉이 곧 상장일이다. 만기 뒤 값이 채워지는지도 확인해 자른다.
"""
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
OUT = ROOT / 'data' / 'raw' / 'binance_quarterly'
OUT.mkdir(parents=True, exist_ok=True)
BASE = 'https://fapi.binance.com/fapi/v1/klines'

CAND = []
for y in range(2020, 2028):
    for m in (3, 6, 9, 12):
        # 분기물 만기는 그 달 마지막 금요일. 하루 앞뒤도 후보로 넣는다.
        last = pd.Timestamp(year=y, month=m, day=1) + pd.offsets.MonthEnd(0)
        fri = last - pd.Timedelta(days=(last.dayofweek - 4) % 7)
        for delta in (0, -1, 1):
            t = fri + pd.Timedelta(days=delta)
            CAND.append('BTCUSDT_' + t.strftime('%y%m%d'))
CAND = sorted(set(CAND))


def fetch(sym):
    url = f'{BASE}?symbol={sym}&interval=1d&limit=1500'
    req = urllib.request.Request(url, headers={'User-Agent': 'coin-bot/1.0'})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def main():
    rows = []
    for sym in CAND:
        if sym[8:10] < '20':
            continue
        try:
            k = fetch(sym)
        except Exception:  # noqa: BLE001
            continue
        if not k:
            continue
        df = pd.DataFrame(k, columns=['ts', 'open', 'high', 'low', 'close', 'volume',
                                      'ct', 'qv', 'n', 'tb', 'tq', 'ig'])
        df['date'] = pd.to_datetime(df.ts, unit='ms').dt.normalize()
        df = df[['date', 'open', 'high', 'low', 'close', 'volume', 'qv']].drop_duplicates('date')
        df['close'] = df['close'].astype(float)
        exp = pd.Timestamp(f'20{sym[8:10]}-{sym[10:12]}-{sym[12:14]}')
        df = df[df.date <= exp]
        # 만기 뒤 채움 확인용: 마지막 5봉 종가가 같은지
        dup = int((df.close.diff().tail(5) == 0).sum()) if len(df) > 6 else 0
        df.to_csv(OUT / f'{sym}.csv', index=False, float_format='%.6f')
        rows.append(dict(name=sym, expiry=str(exp.date()), bars=len(df),
                         start=str(df.date.min().date()), end=str(df.date.max().date()),
                         flat_tail=dup))
        time.sleep(0.15)
    con = pd.DataFrame(rows).sort_values('expiry')
    con.to_csv(OUT / '_contracts.csv', index=False)
    print(con.to_string(index=False))
    print('contracts', len(con))


if __name__ == '__main__':
    main()
