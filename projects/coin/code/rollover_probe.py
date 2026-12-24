"""일봉 롤오버 시각 측정.

목적: 09:00 KST(00:00 UTC)에 닫히는 일봉이 몇 초 뒤에 확정되는지 잰다.
Binance·Coinbase 일봉을 5초 간격으로 찍어 새 봉이 처음 나타난 시각과
직전 봉 종가가 굳은 시각을 초 단위로 남긴다.

시계 오차는 서버 /time 응답의 왕복 중간값으로 보정한다.
  skew = (t_req + t_resp)/2 - server   (양수면 로컬이 서버보다 빠름)

쓰는 법:
  python rollover_probe.py --start 2026-11-30T23:59:50Z --end 2026-12-01T00:03:00Z \
      --out log/coin-bot/2026-12-01-rollover --step 5
"""
import argparse
import csv
import json
import os
import time
from datetime import datetime, timezone

import requests

UA = {'User-Agent': 'coin-bot rollover-probe/1.0'}
_BINANCE = os.environ.get('ROLLOVER_BINANCE_BASE', 'https://api.binance.com').rstrip('/')
BINANCE_KLINE = _BINANCE + '/api/v3/klines'
BINANCE_TIME = _BINANCE + '/api/v3/time'
COINBASE_CANDLE = 'https://api.exchange.coinbase.com/products/BTC-USD/candles'
COINBASE_TIME = 'https://api.exchange.coinbase.com/time'


def iso(ts):
    return datetime.fromtimestamp(ts, timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.%f')[:-3] + 'Z'


def get(url, params=None):
    r = requests.get(url, params=params, headers=UA, timeout=10)
    r.raise_for_status()
    return r.json()


def server_time(url, key):
    t0 = time.time()
    v = get(url)
    t1 = time.time()
    s = v[key] / 1000.0 if key == 'serverTime' else float(v[key])
    return s, ((t0 + t1) / 2) - s, t0, t1


def sample_binance():
    server, skew, t0, t1 = server_time(BINANCE_TIME, 'serverTime')
    rows = get(BINANCE_KLINE, dict(symbol='BTCUSDT', interval='1d', limit=3))
    bars = [(iso(int(r[0]) / 1000), r[4]) for r in rows]
    bars.reverse()
    return server, skew, t0, t1, bars


def sample_coinbase():
    server, skew, t0, t1 = server_time(COINBASE_TIME, 'epoch')
    rows = get(COINBASE_CANDLE, dict(granularity=86400))
    bars = [(iso(int(r[0])), f'{float(r[4]):.8f}') for r in rows[:3]]
    return server, skew, t0, t1, bars


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--start', default='2026-11-30T23:59:50Z')
    ap.add_argument('--end', default='2026-12-01T00:03:00Z')
    ap.add_argument('--step', type=float, default=5.0)
    ap.add_argument('--i0', type=int, default=0, help='첫 표본 번호. 창을 두 호출로 나눌 때 뒤 호출이 이어 쓰도록 넘긴다.')
    ap.add_argument('--out', default='log/coin-bot/2026-12-01-rollover')
    args = ap.parse_args()

    start = datetime.strptime(args.start, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).timestamp()
    end = datetime.strptime(args.end, '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=timezone.utc).timestamp()
    os.makedirs(args.out, exist_ok=True)
    path = os.path.join(args.out, 'rollover_samples.csv')
    fields = ['i', 'tick_utc', 'src', 't_req_utc', 't_resp_utc', 'server_utc', 'skew_s', 'bars']

    print(f'대기: 지금 {iso(time.time())}, 시작 {iso(start)}, 끝 {iso(end)}, 간격 {args.step}초', flush=True)
    time.sleep(max(0.0, start - time.time()))

    n = int(round((end - start) / args.step)) + 1
    new = not os.path.isfile(path)
    with open(path, 'a', newline='') as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator='\n')
        if new:
            w.writeheader()
        for k in range(n):
            i = args.i0 + k
            target = start + k * args.step
            time.sleep(max(0.0, target - time.time()))
            tick = iso(target)
            for src, fn in (('binance', sample_binance), ('coinbase', sample_coinbase)):
                # 표본을 비우지 않도록 실패는 같은 시각 안에서 한 번만 다시 시도한다.
                # 재시도가 성공하면 관측 시각은 재시도 때의 값이라 지연이 과소평가되지 않는다.
                row = None
                for attempt in (1, 2):
                    try:
                        server, skew, t0, t1, bars = fn()
                        row = dict(i=i, tick_utc=tick, src=src, t_req_utc=iso(t0), t_resp_utc=iso(t1),
                                   server_utc=iso(server), skew_s=f'{skew:+.3f}', bars=json.dumps(bars))
                        break
                    except Exception as e:  # noqa: BLE001
                        err = f'{type(e).__name__}: {e}'
                        if attempt == 1:
                            print(f'  재시도 {tick} {src}: {err}', flush=True)
                            time.sleep(0.4)
                            continue
                        row = dict(i=i, tick_utc=tick, src=src, t_req_utc=iso(time.time()), t_resp_utc='',
                                   server_utc='', skew_s='', bars=f'ERR {err}')
                w.writerow(row)
                f.flush()
            print(f'  {i + 1}/{args.i0 + n} {tick}', flush=True)
    print('끝', flush=True)


if __name__ == '__main__':
    main()
