"""아직 닫히지 않은 봉을 원자료에서 걷어낸다.

v8 fetch.py 는 받아온 봉을 그대로 append 한다. 그래서 장중에 돌리면 진행 중인
당일 봉이 종가처럼 들어간다. 일봉은 00:00 UTC 에 닫히므로, 당일(UTC) 봉과
그 뒤 행을 지운다.

  python trim_open_candle.py --raw cache/raw            # 오늘 UTC 기준
  python trim_open_candle.py --raw cache/raw --day 2026-11-30
  python trim_open_candle.py --raw cache/raw --dry      # 지울 행만 센다

대상
  spot_*.csv, *_1d.csv : date 열이 YYYY-MM-DD
  um/kl/*.csv          : 0열이 봉 시작 ms
  um/fr/*.csv          : 0열이 펀딩 시각 ms. 정산 전 미래 행만 지운다.
"""
import argparse
import glob
import os
import time
from datetime import datetime, timezone


def day_start_ms(day):
    return int(datetime.strptime(day, '%Y-%m-%d').replace(tzinfo=timezone.utc).timestamp() * 1000)


def trim_by_date(path, day, dry):
    with open(path) as f:
        lines = f.read().splitlines()
    if len(lines) < 2:
        return 0
    head, body = lines[0], lines[1:]
    keep = [r for r in body if r and r.split(',')[0] < day]
    drop = len(body) - len(keep)
    if drop and not dry:
        with open(path, 'w') as f:
            f.write('\n'.join([head] + keep) + '\n')
    return drop


def trim_by_ms(path, floor, dry):
    with open(path) as f:
        lines = f.read().splitlines()
    if len(lines) < 2:
        return 0
    head, body = lines[0], lines[1:]
    keep = []
    for r in body:
        if not r:
            continue
        try:
            ts = int(r.split(',')[0])
        except ValueError:
            keep.append(r)
            continue
        if ts < floor:
            keep.append(r)
    drop = len(body) - len(keep)
    if drop and not dry:
        with open(path, 'w') as f:
            f.write('\n'.join([head] + keep) + '\n')
    return drop


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--raw', default='cache/raw')
    ap.add_argument('--day', default=datetime.now(timezone.utc).strftime('%Y-%m-%d'))
    ap.add_argument('--dry', action='store_true')
    args = ap.parse_args()
    floor = day_start_ms(args.day)
    now_ms = int(time.time() * 1000)

    n_files = n_rows = 0
    for p in sorted(glob.glob(os.path.join(args.raw, '*.csv'))):
        base = os.path.basename(p)
        if base in ('r0131_daily.csv', 'sleeve_positions_1y.csv', 'btc_difficulty.csv', 'cash_DTB3.csv'):
            continue
        with open(p) as f:
            head = f.readline()
        if not head.startswith('date,'):
            continue
        d = trim_by_date(p, args.day, args.dry)
        if d:
            n_files += 1
            n_rows += d
    for sub, floor_ms in (('um/kl', floor), ('um/fr', now_ms)):
        for p in sorted(glob.glob(os.path.join(args.raw, sub, '*.csv'))):
            d = trim_by_ms(p, floor_ms, args.dry)
            if d:
                n_files += 1
                n_rows += d
    print(f'{"[dry] " if args.dry else ""}{args.day} UTC 기준: 파일 {n_files}개, 행 {n_rows}개')


if __name__ == '__main__':
    main()
