#!/usr/bin/env python3
"""USDⓈ-M 선물 일봉·펀딩을 data.binance.vision 공개 파일에서 받아 cache/raw 를 늘린다.

왜 이 파일이 있나
  GitHub Actions 러너(미국 eastus2)에서는 api.binance.com / fapi.binance.com 이
  HTTP 451 로 막힌다(2026-12-23 확인). data.binance.vision 은 어디서나 열린다.
  그래서 fetch.py 의 Binance 선물 부분(sync_kl·sync_fr)을 이 파일이 대신한다.
  나머지(현물 BTC·ETH, Coinbase, 난이도, DTB3)는 fetch.py --only spot 이 맡는다.

받는 것
  선물 일봉  data/futures/um/daily/klines/{SYM}/1d/{SYM}-1d-{YYYY-MM-DD}.zip
             (사흘이 넘게 비면 그 달의 monthly 파일로 먼저 채운다)
  펀딩       data/futures/um/monthly/fundingRate/BTCUSDT/BTCUSDT-fundingRate-{YYYY-MM}.zip
             월별 파일이라 그 달이 끝나야 나온다. 월 중에는 늘지 않는다(정상).

규칙
  - 기존 파일은 덮어쓰지 않고 뒤에 붙인다.
  - 일별 파일 발행은 다음 날 11:00 UTC쯤이다(2026-12-23 11:01 UTC 에 12-22 파일 확인).
    그래서 이 스크립트는 UTC 12:00 이후에 돌려야 어제 봉이 있다.
  - 목록은 S3 ListObjects(XML)에서 받는다.
"""
from __future__ import annotations

import io
import re
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / 'cache' / 'raw'
KL = RAW / 'um' / 'kl'
FR = RAW / 'um' / 'fr'
BASE = 'https://data.binance.vision'
LIST = 'https://s3-ap-northeast-1.amazonaws.com/data.binance.vision'
DAY = 86_400_000
UA = {'User-Agent': 'coin-frontier/7'}
WORKERS = 12


def _get(url: str, timeout: int = 30, tries: int = 3):
    """HTTP GET. 404 는 None 을 돌려준다(파일이 아직 없다는 뜻)."""
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            if i == tries - 1:
                raise
            time.sleep(1.0 + i)
        except (urllib.error.URLError, TimeoutError, OSError):
            if i == tries - 1:
                raise
            time.sleep(1.0 + i)
    return None


def last_key(path: Path):
    if not path.is_file():
        return None
    with open(path, 'rb') as f:
        f.seek(0, 2)
        size = f.tell()
        f.seek(max(0, size - 8192))
        tail = f.read().decode('utf-8', 'ignore').replace('\x00', '').splitlines()
    for line in reversed(tail):
        c = line.split(',')[0].strip()
        if c and c.isdigit():
            return c
    return None


def append_rows(path: Path, rows: list[list[str]]) -> int:
    if not rows:
        return 0
    last = last_key(path)
    if last is not None:
        last = int(last)
        rows = [r for r in rows if int(r[0]) > last]
    if not rows:
        return 0
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'a', newline='', encoding='utf-8') as f:
        for r in rows:
            f.write(','.join(str(x) for x in r) + '\n')
    return len(rows)


def _csv_rows(body: bytes) -> list[list[str]]:
    """zip 안의 csv 를 읽는다. 머리글 줄(open_time, … / calc_time, …)은 건너뛴다."""
    zf = zipfile.ZipFile(io.BytesIO(body))
    name = zf.namelist()[0]
    text = zf.read(name).decode('utf-8', 'ignore')
    out = []
    for ln in text.splitlines():
        if not ln.strip():
            continue
        cells = ln.split(',')
        if not cells[0].strip().isdigit():
            continue
        out.append([c.strip() for c in cells])
    return out


def list_symbols() -> list[str]:
    syms: set[str] = set()
    marker = ''
    while True:
        url = (f'{LIST}?delimiter=/&prefix=data/futures/um/daily/klines/'
               + (f'&marker={urllib.request.quote(marker)}' if marker else ''))
        body = _get(url, timeout=40)
        xml = body.decode('utf-8', 'ignore')
        syms |= set(re.findall(r'<Prefix>data/futures/um/daily/klines/([^/<]+)/</Prefix>', xml))
        if '<IsTruncated>true</IsTruncated>' not in xml:
            break
        m = re.search(r'<NextMarker>([^<]+)</NextMarker>', xml)
        if not m:
            break
        marker = m.group(1)
    return sorted(syms)


def _daily(sym: str, day: str):
    url = f'{BASE}/data/futures/um/daily/klines/{sym}/1d/{sym}-1d-{day}.zip'
    body = _get(url, timeout=20)
    if body is None:
        return None
    rows = _csv_rows(body)
    return [r for r in rows if len(r) >= 12]


def _monthly(sym: str, ym: str):
    url = f'{BASE}/data/futures/um/monthly/klines/{sym}/1d/{sym}-1d-{ym}.zip'
    body = _get(url, timeout=40)
    if body is None:
        return None
    rows = _csv_rows(body)
    return [r for r in rows if len(r) >= 12]


def sync_symbol(sym: str, target_ms: int) -> tuple[str, int, str]:
    """한 종목을 target_ms(당일 00:00 UTC, 즉 어제까지) 로 맞춘다."""
    p = KL / f'{sym}.csv'
    if not p.is_file():
        return 'new', 0, '파일 없음(신규 상장)'
    last = last_key(p)
    if last is None:
        return 'bad', 0, '마지막 키 없음'
    last_ms = int(last)
    if last_ms >= target_ms:
        return 'ok', 0, ''
    days = (target_ms - last_ms) // DAY
    if days > 40:
        return 'gap', 0, f'{days}일 구멍'
    got = 0
    # 사흘 넘게 비면 그 사이 달(monthly)부터 채운다. 같은 달 부분은 daily 로.
    d = last_ms + DAY
    while d < target_ms:
        dt = datetime.fromtimestamp(d / 1000, timezone.utc)
        ym = dt.strftime('%Y-%m')
        month_end_ms = int(datetime(dt.year + (dt.month == 12), dt.month % 12 + 1, 1,
                                    tzinfo=timezone.utc).timestamp() * 1000)
        if month_end_ms <= target_ms:
            rows = _monthly(sym, ym)
            if rows is None:
                break
            got += append_rows(p, rows)
            d = month_end_ms
            continue
        day = dt.strftime('%Y-%m-%d')
        rows = _daily(sym, day)
        if rows is None:
            return ('part' if got else 'miss'), got, f'{day} 파일 없음'
        got += append_rows(p, rows)
        d += DAY
    # 남은 마지막 날(어제)까지 daily
    while d <= target_ms:
        day = datetime.fromtimestamp(d / 1000, timezone.utc).strftime('%Y-%m-%d')
        rows = _daily(sym, day)
        if rows is None:
            return ('part' if got else 'miss'), got, f'{day} 파일 없음'
        got += append_rows(p, rows)
        d += DAY
    return 'ok', got, ''


def sync_funding_vision(sym: str = 'BTCUSDT') -> tuple[int, str]:
    """월별 fundingRate 파일로 펀딩을 채운다. 그 달이 끝나야 파일이 나온다."""
    p = FR / f'{sym}.csv'
    last = last_key(p)
    last_ms = int(last) if last else 0
    got = 0
    now = datetime.now(timezone.utc)
    # 마지막 줄이 속한 달의 다음 달부터 지난 달까지
    start = datetime.fromtimestamp(last_ms / 1000, timezone.utc) if last_ms else datetime(2019, 9, 1, tzinfo=timezone.utc)
    y, m = start.year, start.month
    tried = []
    while (y, m) <= (now.year, now.month):
        ym = f'{y:04d}-{m:02d}'
        url = f'{BASE}/data/futures/um/monthly/fundingRate/{sym}/{sym}-fundingRate-{ym}.zip'
        body = _get(url, timeout=30)
        if body is not None:
            rows = _csv_rows(body)
            rows = [r for r in rows if len(r) >= 3 and int(r[0]) > last_ms]
            if rows:
                got += append_rows(p, rows)
                tried.append(ym)
        m += 1
        if m == 13:
            y, m = y + 1, 1
    return got, (tried[-1] if tried else '')


def main() -> int:
    t0 = time.time()
    target = (int(time.time() // 86400) - 1) * DAY     # 어제 00:00 UTC (초/86400 = 일수, *DAY = ms)
    target_day = datetime.fromtimestamp(target / 1000, timezone.utc).strftime('%Y-%m-%d')
    print(f'[vision] 목표 {target_day} (어제 UTC)  {datetime.now(timezone.utc):%Y-%m-%d %H:%M} UTC', flush=True)
    KL.mkdir(parents=True, exist_ok=True)
    FR.mkdir(parents=True, exist_ok=True)

    syms = list_symbols()
    have = sorted(p.stem for p in KL.glob('*.csv'))
    todo = sorted(set(have) | set(syms))
    print(f'[vision] 목록 {len(syms)}종목, 파일 {len(have)}종목, 처리 {len(todo)}종목', flush=True)

    counts = {'ok': 0, 'part': 0, 'miss': 0, 'gap': 0, 'new': 0, 'bad': 0}
    rows_total = 0
    misses = []
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for i, (state, n, note) in enumerate(ex.map(lambda s: sync_symbol(s, target), todo), 1):
            counts[state] = counts.get(state, 0) + 1
            rows_total += n
            if state not in ('ok',):
                misses.append((state, note))
            if i % 100 == 0:
                print(f'[vision] {i}/{len(todo)}  +{rows_total}행  {time.time() - t0:.0f}초', flush=True)

    fr_got, fr_month = sync_funding_vision('BTCUSDT')
    print(f'[vision] 선물 일봉 +{rows_total}행  상태 {counts}  {time.time() - t0:.0f}초', flush=True)
    print(f'[vision] BTCUSDT 펀딩 +{fr_got}행 (월별 파일, 최근 반영 {fr_month or "없음"})', flush=True)
    if misses:
        from collections import Counter
        c = Counter(s for s, _ in misses)
        print(f'[vision] 미완 {len(misses)}종목 {dict(c)} 예: {misses[:5]}', flush=True)
    return 0


if __name__ == '__main__':
    sys.exit(main())
