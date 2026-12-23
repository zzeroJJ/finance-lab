"""동봉 자료를 최신까지 새로 받아 cache/raw 를 늘린다.

  python fetch.py               최근 75일 선물 일봉 + 현물·난이도·금리 (3~5분)
  python fetch.py --days 120    창을 넓힌다
  python fetch.py --funding     선물 펀딩까지 받는다(종목당 한 번 더, 시간 두 배)
  python fetch.py --only spot   현물·난이도·금리만 (수십 초)

받는 곳
  Binance USDⓈ-M 선물  /fapi/v1/klines(1d), fundingRate
  Binance 현물          /api/v3/klines  BTCUSDT, ETHUSDT
  Coinbase              /products/BTC-USD/candles
  mempool.space         /api/v1/mining/difficulty-adjustments
  미국 재무부            daily_treasury_bill_rates csv (13주 할인율 = DTB3)

규칙
  - 기존 파일은 덮어쓰지 않고 뒤에 덧붙인다. 과거 값이 바뀌지 않는다. 두 번 돌려도 늘지 않는다.
  - 요청 간격을 스스로 지킨다. klines 초당 3.5회, funding 초당 1.8회. 한도를 넘기면 418(차단)이 온다.
    418 이 오면 남은 시간을 알려 주고 그 자리에서 멈춘다. 20분쯤 뒤에 다시 부르면 이어서 받는다.
  - 상장폐지 종목은 API 에 없다. 그 종목 파일은 그대로 두고 새 날만 못 받는다.
"""
import calendar
import csv
import os
import re
import io
import json
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / 'cache' / 'raw'
FAPI = os.environ.get('COIN_FAPI', 'https://fapi.binance.com')
SAPI = os.environ.get('COIN_SAPI', 'https://api.binance.com')
CBA = 'https://api.exchange.coinbase.com'
MEM = 'https://mempool.space'
TRS = ('https://home.treasury.gov/resource-center/data-chart-center/interest-rates/'
       'daily-treasury-rates.csv/{y}/all?type=daily_treasury_bill_rates'
       '&field_tdr_date_value={y}&page&_format=csv')
DAY = 86400000
DAYS = 75
KL_SLEEP = 0.28
FR_SLEEP = 0.55
UA = 'coin-frontier/7'


class Banned(Exception):
    pass


class HttpBad(Exception):
    """400/404. 본문을 같이 들고 다녀 원인을 보이게 한다."""


def _get(url, timeout=25, tries=2):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA})
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            body = e.read().decode('utf-8', 'ignore')
            if e.code in (429, 418):
                raise Banned(body)
            if e.code in (400, 404):
                raise HttpBad(f'HTTP {e.code} {url} :: {body[:300]}')
            if i == tries - 1:
                raise
            time.sleep(1.5)
        except (urllib.error.URLError, TimeoutError, OSError):
            if i == tries - 1:
                raise
            time.sleep(1.5)
    return b''


def jget(url, timeout=25):
    return json.loads(_get(url, timeout=timeout).decode())


_KEY_RE = re.compile(r'^(?:\d{10,13}|\d{4}-\d{2}-\d{2})$')


def last_key(path):
    """마지막 줄의 첫 칸. NUL 로 덮인 줄과 형식이 깨진 줄은 건너뛴다.

    2026-12-08 사고: 크래시로 한 줄이 NUL 로 덮이자 쓰레기 키를 돌려줘 fetch 가
    75일 창을 통째로 다시 붙였고, 패널에 같은 행이 72개씩 중복됐다.
    """
    if not path.is_file():
        return None
    with open(path, 'rb') as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - 8192))
        tail = f.read().decode('utf-8', 'ignore').replace('\x00', '').splitlines()
    for line in reversed(tail):
        c = line.split(',')[0].strip()
        if c and _KEY_RE.match(c):
            return c
    return None


def append_rows(path, rows):
    """받은 행을 뒤에 붙인다. 날짜 키 파일은 오늘(UTC) 행을 버린다.

    2026-12-09: Binance·Coinbase 는 진행 중인 당일 봉을 돌려준다. 지금까지는
    fetch 뒤 trim_open_candle 이 걷어냈지만, trim 이 안 돌면 부분봉이 그 날짜로
    굳는다(다음 fetch 는 마지막 날 다음부터 받으므로 고쳐지지 않는다).
    """
    if not rows:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    today = time.strftime('%Y-%m-%d', time.gmtime())
    rows = [r for r in rows
            if not (_KEY_RE.match(str(r[0]).strip()) and len(str(r[0]).strip()) == 10
                    and str(r[0]).strip() >= today)]
    if not rows:
        return 0
    last = last_key(path)
    if last is not None:
        try:
            thr = float(last)
            rows = [r for r in rows if float(r[0]) > thr]
        except (TypeError, ValueError):
            rows = [r for r in rows if str(r[0]) > last]
    if not rows:
        return 0
    with open(path, 'a', newline='', encoding='utf-8') as f:
        w = csv.writer(f, lineterminator='\n')
        for r in rows:
            w.writerow(r)
    return len(rows)


def um_symbols():
    info = jget(f'{FAPI}/fapi/v1/exchangeInfo', timeout=40)
    out = []
    for s in info.get('symbols', []):
        if s.get('contractType') == 'PERPETUAL' and s.get('quoteAsset') == 'USDT' \
                and s.get('status') in ('TRADING', 'SETTLING'):
            out.append(s['symbol'])
    return sorted(set(out))


def _last_ms(path):
    k = last_key(path)
    return int(k) if k and k.lstrip('-').isdigit() else None


def sync_kl(sym, floor):
    p = RAW / 'um' / 'kl' / f'{sym}.csv'
    last = _last_ms(p)
    start = max((last + DAY) if last else 0, floor)
    got = 0
    while True:
        rows = jget(f'{FAPI}/fapi/v1/klines?symbol={sym}&interval=1d&limit=1500&startTime={start}')
        time.sleep(KL_SLEEP)
        if not rows:
            break
        today_ms = int(time.time() // 86400 * 86400 * 1000)
        rows = [r for r in rows if (last or 0) < int(r[0]) < today_ms]
        if not rows:
            break
        got += append_rows(p, rows)
        last = max(last or 0, int(rows[-1][0]))
        if len(rows) < 1499:
            break
        start = last + DAY
    return got


def sync_fr(sym, floor):
    p = RAW / 'um' / 'fr' / f'{sym}.csv'
    last = _last_ms(p)
    start = max((last + 1) if last else 0, floor)
    got = 0
    while True:
        rows = jget(f'{FAPI}/fapi/v1/fundingRate?symbol={sym}&limit=1000&startTime={start}')
        time.sleep(FR_SLEEP)
        if not rows:
            break
        out = [[int(r['fundingTime']), 8, r['fundingRate']] for r in rows
               if int(r['fundingTime']) > (last or 0)]
        got += append_rows(p, out)
        last = max(last or 0, int(rows[-1]['fundingTime']))
        if len(rows) < 1000:
            break
        start = last + 1
    return got


def sync_spot(name, sym):
    p = RAW / name
    if not p.is_file():
        return 0
    last = last_key(p).split(',')[0]
    start = int(time.mktime(time.strptime(last, '%Y-%m-%d'))) * 1000 + DAY
    rows = []
    while True:
        got = jget(f'{SAPI}/api/v3/klines?symbol={sym}&interval=1d&limit=1000&startTime={start}')
        time.sleep(KL_SLEEP)
        if not got:
            break
        for r in got:
            d = time.strftime('%Y-%m-%d', time.gmtime(int(r[0]) / 1000))
            if d > last:
                rows.append([d, f'{float(r[1]):.8f}', f'{float(r[2]):.8f}', f'{float(r[3]):.8f}',
                             f'{float(r[4]):.8f}', f'{float(r[5]):.8f}'])
        if len(got) < 1000:
            break
        start = int(got[-1][0]) + DAY
    return append_rows(p, rows)


def sync_coinbase(name='spot_btcusd_coinbase_1d.csv', product='BTC-USD'):
    p = RAW / name
    if not p.is_file():
        return 0
    last = last_key(p).split(',')[0]
    rows = []
    start = _cb_start(last)
    if _cb_is_future(start):
        return 0
    for _ in range(10):
        got = _cb_candles(product, start)
        if not got:
            break
        got = sorted(got, key=lambda r: int(r[0]))
        new = [r for r in got if time.strftime('%Y-%m-%d', time.gmtime(int(r[0]))) > last]
        for r in new:
            rows.append([time.strftime('%Y-%m-%d', time.gmtime(int(r[0]))),
                         f'{r[3]:.8f}', f'{r[2]:.8f}', f'{r[1]:.8f}', f'{r[4]:.8f}', f'{r[5]:.8f}'])
        if not new:
            break
        last = time.strftime('%Y-%m-%d', time.gmtime(int(new[-1][0])))
        start = _cb_start(last)
        if _cb_is_future(start):
            break
        if len(got) < 300:
            break
        time.sleep(0.4)
    return append_rows(p, rows)


def _cb_start(last):
    """마지막 날 다음 날 00:00 UTC. DAY 는 밀리초라 여기서는 86400초를 쓴다."""
    t = calendar.timegm(time.strptime(last, '%Y-%m-%d')) + 86400
    return time.strftime('%Y-%m-%dT00:00:00Z', time.gmtime(t))


def _cb_is_future(iso):
    t = calendar.timegm(time.strptime(iso, '%Y-%m-%dT%H:%M:%SZ'))
    return t > time.time()


def _cb_candles(product, start):
    """start 를 붙여 부르고, 400 이면 start 없이(최근 300봉) 다시 부른다."""
    url = f'{CBA}/products/{product}/candles?granularity=86400&start={start}'
    try:
        return jget(url)
    except HttpBad as e:
        print(f'  ! Coinbase start 거부: {e}', flush=True)
        print('    start 없이 최근 300봉으로 다시 부른다', flush=True)
        return jget(f'{CBA}/products/{product}/candles?granularity=86400')


def sync_difficulty():
    p = RAW / 'btc_difficulty.csv'
    last = last_key(p)
    try:
        adj = jget(f'{MEM}/api/v1/mining/difficulty-adjustments', timeout=15)
    except Exception:  # noqa: BLE001
        print('  ! mempool 응답 없음. 난이도는 그대로 둔다')
        return 0
    rows = {}
    for t, _h, diff, _a in adj:
        d = time.strftime('%Y-%m-%d', time.gmtime(int(t)))
        if last and d <= last:
            continue
        rows[d] = f'{float(diff):.2f}'
    return append_rows(p, [[d, rows[d]] for d in sorted(rows)])


def _iso(us):
    m, d, y = us.split('/')
    return f'{int(y):04d}-{int(m):02d}-{int(d):02d}'


def sync_dtb3():
    p = RAW / 'cash_DTB3.csv'
    last = last_key(p)
    rows = {}
    for y in (2026, 2027):
        try:
            text = _get(TRS.format(y=y), timeout=30, tries=2).decode('utf-8', 'ignore')
        except Exception:  # noqa: BLE001
            continue
        for r in csv.DictReader(io.StringIO(text)):
            d = r.get('Date') or ''
            v = r.get('13 WEEKS BANK DISCOUNT') or ''
            if not d or not v:
                continue
            iso = _iso(d)
            if last and iso <= last:
                continue
            rows[iso] = v
    if not rows:
        print('  ! 재무부 응답 없음. DTB3 는 그대로 둔다(현금 이자만 조금 낡는다)')
        return 0
    return append_rows(p, [[d, rows[d]] for d in sorted(rows)])


def main():
    global DAYS
    only = 'all'
    if '--only' in sys.argv:
        only = sys.argv[sys.argv.index('--only') + 1]
    if '--days' in sys.argv:
        DAYS = int(sys.argv[sys.argv.index('--days') + 1])
    funding = '--funding' in sys.argv
    RAW.mkdir(parents=True, exist_ok=True)
    floor = int((time.time() - DAYS * 86400) * 1000)
    print(f'자료를 새로 받는다 (창 {DAYS}일)' + (', 펀딩 포함' if funding else ''), flush=True)
    t0 = time.time()

    try:
        if only in ('all', 'um'):
            syms = um_symbols()
            have = sorted(p.stem for p in (RAW / 'um' / 'kl').glob('*.csv'))
            todo = sorted(set(syms) | set(have))
            print(f'선물 종목 {len(syms)}개, 파일 있는 종목 {len(have)}개, 처리 {len(todo)}개', flush=True)
            n_kl = n_fr = bad = 0
            for i, sym in enumerate(todo, 1):
                try:
                    n_kl += sync_kl(sym, floor)
                except Banned:
                    raise
                except Exception:  # noqa: BLE001
                    bad += 1
                if funding:
                    try:
                        n_fr += sync_fr(sym, floor)
                    except Banned:
                        raise
                    except Exception:  # noqa: BLE001
                        bad += 1
                if i % 100 == 0:
                    print(f'  {i}/{len(todo)}  klines {n_kl}행 funding {n_fr}행 실패 {bad} '
                          f'{time.time() - t0:.0f}초', flush=True)
            print(f'  klines {n_kl}행, funding {n_fr}행, 실패 {bad}회', flush=True)
            if not funding:
                try:
                    sync_fr('BTCUSDT', floor)
                except Banned:
                    raise
                except Exception:  # noqa: BLE001
                    pass

        if only in ('all', 'spot'):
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
                    print(f'    {name} 는 이전 값 그대로 둔다. 나머지는 계속 받는다', flush=True)
    except Banned as e:
        msg = str(e)
        try:
            j = json.loads(msg)
            reset = int(str(j.get('msg', '')).split('until')[1].split()[0]) / 1000
            left = max(0, reset - time.time())
            print(f'  ! Binance 가 이 IP 를 막았다(418). {left / 60:.0f}분 뒤에 다시 부르면 이어서 받는다.')
        except Exception:  # noqa: BLE001
            print('  ! Binance 가 이 IP 를 막았다(418). 20분쯤 뒤에 다시 부른다.')
        print('  지금까지 받은 것까지만 쓴다.', flush=True)
        return 1

    print(f'끝 ({time.time() - t0:.0f}초). python run.py --no-fetch 로 이어서 계산한다.', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
