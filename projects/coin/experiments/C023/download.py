"""C023 자료 수집 — bStocks 토큰 현물(*BUSDT), TRADIFI 무기한, 펀딩 8시간.

유니버스는 두 집합의 교집합이고 스팟 상태가 TRADING인 종목. BREAK·정지 종목은 뺀다.
원자료는 data/raw/binance_bstocks/ 에 종목별 CSV로 남긴다.
"""
import json
import time
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
OUT = ROOT / 'data' / 'raw' / 'binance_bstocks'
OUT.mkdir(parents=True, exist_ok=True)
UA = {'User-Agent': 'coin-bot/1.0'}


def get(url, tries=3):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=40) as r:
                return json.load(r)
        except Exception:  # noqa: BLE001
            if i == tries - 1:
                raise
            time.sleep(1.0 + i)


def universe():
    spot = get('https://api.binance.com/api/v3/exchangeInfo')
    st = {}
    for s in spot['symbols']:
        sym = s['symbol']
        base = s['baseAsset']
        if sym.endswith('USDT') and base.endswith('B') and len(base) > 2 and s['status'] == 'TRADING':
            st[base[:-1]] = sym
    per = get('https://fapi.binance.com/fapi/v1/exchangeInfo')
    pp = {s['symbol'][:-4]: s for s in per['symbols']
          if s.get('contractType') == 'TRADIFI_PERPETUAL' and s['symbol'].endswith('USDT')}
    rows = []
    for u in sorted(set(st) & set(pp)):
        rows.append(dict(und=u, spot=st[u], perp=pp[u]['symbol'],
                         perp_onboard=pp[u]['onboardDate']))
    return pd.DataFrame(rows)


def klines(sym, market):
    base = ('https://fapi.binance.com/fapi/v1/klines' if market == 'f'
            else 'https://api.binance.com/api/v3/klines')
    k = get(f'{base}?symbol={sym}&interval=1d&limit=1000')
    df = pd.DataFrame(k, columns=['t', 'o', 'h', 'l', 'c', 'v', 'ct', 'qv', 'n', 'tb', 'tq', 'ig'])
    df['date'] = pd.to_datetime(df['t'], unit='ms')
    for c in ('o', 'h', 'l', 'c', 'v', 'qv'):
        df[c] = df[c].astype(float)
    return df[['date', 'c', 'qv']]


def funding(sym):
    rec, start = [], 0
    while True:
        k = get(f'https://fapi.binance.com/fapi/v1/fundingRate?symbol={sym}'
                f'&startTime={start}&limit=1000')
        if not k:
            break
        rec.extend(k)
        if len(k) < 1000:
            break
        start = k[-1]['fundingTime'] + 1
    if not rec:
        return pd.Series(dtype=float)
    d = pd.DataFrame(rec)
    idx = pd.to_datetime(d['fundingTime'], unit='ms').dt.floor('D')
    return pd.Series(d['fundingRate'].astype(float).values, idx).groupby(level=0).sum().sort_index()


def main():
    u = universe()
    u.to_csv(OUT / '_universe.csv', index=False)
    print('유니버스', len(u))
    rows = []
    for i, r in u.iterrows():
        try:
            sp = klines(r.spot, 's')
            rp = klines(r.perp, 'f')
            fd = funding(r.perp)
            sp.to_csv(OUT / f'{r.und}_spot.csv', index=False)
            rp.to_csv(OUT / f'{r.und}_perp.csv', index=False)
            fd.to_csv(OUT / f'{r.und}_funding.csv', header=['rate'])
            rows.append(dict(und=r.und, spot=r.spot, perp=r.perp,
                             spot_days=len(sp), perp_days=len(rp), fund_rows=len(fd),
                             spot_first=str(sp['date'].min().date()) if len(sp) else '',
                             spot_last=str(sp['date'].max().date()) if len(sp) else '',
                             spot_qv_M=round(float(sp['qv'].tail(30).mean()) / 1e6, 2) if len(sp) else 0.0))
            print(f'{i + 1:3d}/{len(u)} {r.und:6s} spot {len(sp):4d} perp {len(rp):4d} fund {len(fd):4d}')
        except Exception as e:  # noqa: BLE001
            print(f'{i + 1:3d}/{len(u)} {r.und:6s} ERR {repr(e)[:60]}')
            rows.append(dict(und=r.und, spot=r.spot, perp=r.perp, spot_days=0,
                             perp_days=0, fund_rows=0, spot_first='', spot_last='',
                             spot_qv_M=0.0))
        time.sleep(0.08)
    pd.DataFrame(rows).to_csv(OUT / '_coverage.csv', index=False)
    print('완료', len(rows))


if __name__ == '__main__':
    main()
