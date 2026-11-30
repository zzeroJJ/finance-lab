"""rollover_probe.py 가 남긴 CSV 를 초 단위 결론으로 접는다.

  python rollover_summary.py --out log/coin-bot/2026-12-01-rollover \
      --day 2026-11-30 --next 2026-12-01

내는 것: 원천별 (1) 새 봉이 처음 보인 시각의 상·하한, (2) 그 직전 봉 종가가
그 시점에 이미 최종값이었는지, (3) 로컬 시계 오차. summary.md 로도 쓴다.
"""
import argparse
import csv
import json
import os
from datetime import datetime, timezone


def ts(s):
    if not s:
        return None
    return datetime.strptime(s, '%Y-%m-%dT%H:%M:%S.%fZ').replace(tzinfo=timezone.utc).timestamp()


def sec(t, base):
    return None if t is None else t - base


def load(path):
    out = {}
    with open(path, newline='') as f:
        for r in csv.DictReader(f):
            if r['bars'].startswith('ERR'):
                continue
            out.setdefault(r['src'], []).append(r)
    for v in out.values():
        v.sort(key=lambda r: int(r['i']))
    return out


def analyze(rows, day, nxt):
    base = datetime.strptime(nxt, '%Y-%m-%d').replace(tzinfo=timezone.utc).timestamp()
    res = dict(src=rows[0]['src'], n=len(rows), skews=[float(r['skew_s']) for r in rows if r['skew_s']])
    first_roll = None
    prev = None
    last_before = None
    for r in rows:
        bars = json.loads(r['bars'])
        head = bars[0][0][:10]
        if head == nxt and first_roll is None:
            first_roll = (r, prev)
        if head == day:
            last_before = r
        prev = r
    res['roll_row'] = first_roll[0] if first_roll else None
    res['prev_row'] = first_roll[1] if first_roll else None
    if first_roll:
        r, p = first_roll
        res['hi'] = sec(ts(r['server_utc']), base)
        res['lo'] = sec(ts(p['server_utc']), base) if p else None
        res['final_close'] = json.loads(r['bars'])[1][1]
        res['roll_server'] = r['server_utc']
    if last_before:
        res['close_before'] = json.loads(last_before['bars'])[0][1]
        res['before_server'] = last_before['server_utc']
    res['last_tick'] = rows[-1]['server_utc']
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='log/coin-bot/2026-12-01-rollover')
    ap.add_argument('--day', default='2026-11-30')
    ap.add_argument('--next', default='2026-12-01')
    args = ap.parse_args()
    data = load(os.path.join(args.out, 'rollover_samples.csv'))

    lines = [f'# 일봉 롤오버 측정 {args.day} 봉 (닫힘 {args.next} 00:00 UTC)', '']
    lines += ['측정: `projects/coin/code/rollover_probe.py`, 5초 간격, '
              '서버 /time 왕복 중간값으로 시계 오차 보정.', '']
    table = ['| 원천 | 샘플 | 새 봉 첫 관측(UTC) | 00:00 UTC 이후 지연 | 직전 관측 지연 | '
             f'{args.day} 종가 | 직전 봉 종가(마지막 관측) | 로컬 시계 오차 |',
             '|---|---|---|---|---|---|---|---|']
    for src, rows in data.items():
        r = analyze(rows, args.day, args.next)
        skew = sum(r['skews']) / len(r['skews']) if r['skews'] else float('nan')
        if r.get('roll_row') is None:
            table.append(f"| {src} | {r['n']} | 못 봄 | | | | | {skew:+.2f}초 |")
            continue
        lo = '?' if r['lo'] is None else f"{r['lo']:+.1f}초"
        table.append(f"| {src} | {r['n']} | {r['roll_server']} | {r['hi']:+.1f}초 | {lo} | "
                     f"{r['final_close']} | {r.get('close_before', '')} | {skew:+.2f}초 |")
    lines += table
    lines.append('')
    lines.append('지연은 00:00:00 UTC 를 0으로 둔 값이다. 새 봉이 관측된 첫 샘플 시각이 상한, '
                 '그 직전 샘플이 하한이다.')
    for src, rows in data.items():
        r = analyze(rows, args.day, args.next)
        if r.get('roll_row') and r.get('close_before'):
            same = '같다' if r['close_before'] == r['final_close'] else '다르다'
            lines.append(f"- {src}: 마지막 관측 종가 {r['close_before']} 와 확정 종가 {r['final_close']} 는 {same}. "
                         f"마지막 관측은 {r['before_server']}.")
    text = '\n'.join(lines) + '\n'
    p = os.path.join(args.out, 'summary.md')
    with open(p, 'w') as f:
        f.write(text)
    print(text)
    print('wrote', p)


if __name__ == '__main__':
    main()
