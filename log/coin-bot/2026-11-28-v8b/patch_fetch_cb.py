"""fetch.py 보강: Coinbase 400 에서 멈추지 않게, 그리고 400 이면 본문을 보이게."""
from pathlib import Path

p = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/v7/coin-frontier/fetch.py')
s = p.read_text(encoding='utf-8')

# 1) 400 본문을 살려서 올린다
old = """        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', 'ignore')
            if e.code in (429, 418):
                raise Banned(body)
            if e.code in (400, 404):
                raise"""
new = """        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', 'ignore')
            if e.code in (429, 418):
                raise Banned(body)
            if e.code in (400, 404):
                raise HttpBad(f'HTTP {e.code} {url} :: {body[:300]}')"""
assert old in s
s = s.replace(old, new, 1)

old = """class Banned(Exception):
    pass
"""
new = """class Banned(Exception):
    pass


class HttpBad(Exception):
    \"\"\"400/404. 본문을 같이 들고 다녀 원인을 보이게 한다.\"\"\"
"""
assert old in s
s = s.replace(old, new, 1)

# 2) Coinbase: UTC 로 계산하고, 미래 start 를 막고, 400 이면 start 없이 재시도
old = """    last = last_key(p).split(',')[0]
    rows = []
    start = time.strftime('%Y-%m-%dT00:00:00Z',
                          time.gmtime(time.mktime(time.strptime(last, '%Y-%m-%d')) - DAY))
    for _ in range(10):
        got = jget(f'{CBA}/products/{product}/candles?granularity=86400&start={start}')
        if not got:
            break"""
new = """    last = last_key(p).split(',')[0]
    rows = []
    start = _cb_start(last)
    for _ in range(10):
        got = _cb_candles(product, start)
        if not got:
            break"""
assert old in s
s = s.replace(old, new, 1)

old = """        last = time.strftime('%Y-%m-%d', time.gmtime(int(new[-1][0])))
        start = time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(int(new[-1][0]) + DAY))
        if len(got) < 300:
            break
        time.sleep(0.4)
    return append_rows(p, rows)"""
new = """        last = time.strftime('%Y-%m-%d', time.gmtime(int(new[-1][0])))
        start = _cb_start(last)
        if len(got) < 300:
            break
        time.sleep(0.4)
    return append_rows(p, rows)


def _cb_start(last):
    \"\"\"마지막 날 다음 날 00:00 UTC. 서버 시계보다 앞서면 하루 전으로 당긴다.\"\"\"
    t = calendar.timegm(time.strptime(last, '%Y-%m-%d')) + DAY
    now = int(time.time())
    if t > now:
        t = max(0, now - DAY)
    return time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(t))


def _cb_candles(product, start):
    \"\"\"start 를 붙여 부르고, 400 이면 start 없이(최근 300봉) 다시 부른다.\"\"\"
    url = f'{CBA}/products/{product}/candles?granularity=86400&start={start}'
    try:
        return jget(url)
    except HttpBad as e:
        print(f'  ! Coinbase start 거부: {e}', flush=True)
        print('    start 없이 최근 300봉으로 다시 부른다', flush=True)
        return jget(f'{CBA}/products/{product}/candles?granularity=86400')"""
assert old in s
s = s.replace(old, new, 1)

# 3) import calendar
old = "import csv\n"
new = "import calendar\nimport csv\n"
assert old in s
s = s.replace(old, new, 1)

# 4) 현물 네 줄을 각각 감싼다. 하나 죽어도 나머지는 받는다
old = """        if only in ('all', 'spot'):
            print(f'  현물 BTC {sync_spot("spot_btcusdt_binance_1d.csv", "BTCUSDT")}행, '
                  f'ETH {sync_spot("spot_ethusdt_binance_1d.csv", "ETHUSDT")}행', flush=True)
            print(f'  Coinbase BTC {sync_coinbase()}행', flush=True)
            print(f'  난이도 {sync_difficulty()}행', flush=True)
            print(f'  DTB3 {sync_dtb3()}행', flush=True)"""
new = """        if only in ('all', 'spot'):
            jobs = [('현물 BTC', lambda: sync_spot('spot_btcusdt_binance_1d.csv', 'BTCUSDT')),
                    ('현물 ETH', lambda: sync_spot('spot_ethusdt_binance_1d.csv', 'ETHUSDT')),
                    ('Coinbase BTC', sync_coinbase),
                    ('난이도', sync_difficulty),
                    ('DTB3', sync_dtb3)]
            for name, fn in jobs:
                try:
                    print(f'  {name} {fn()}행', flush=True)
                except Banned:
                    raise
                except Exception as e:  # noqa: BLE001
                    print(f'  ! {name} 실패: {e.__class__.__name__}: {e}', flush=True)
                    print(f'    {name} 는 이전 값 그대로 둔다. 나머지는 계속 받는다', flush=True)"""
assert old in s
s = s.replace(old, new, 1)

p.write_text(s, encoding='utf-8')
print('fetch.py 패치 완료')
