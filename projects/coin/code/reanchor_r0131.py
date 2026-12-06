#!/usr/bin/env python3
"""R0131 소급 교체(A1): 보드 equity_daily.csv 의 R0131 열을 2020-04-12=1.0 재계산 계열로 덮는다.

YJK 2026-12-06 결정(A, 소급 교체)과 Finance-lab-Manager 승인(A1: 공표 시작일 유지)에 따른
일회성 작업을 재실행 가능하게 만든 것이다. 한다 일은 셋이다.

1. 교체 전 R0131 열을 스냅샷 파일로 남긴다(기본 log/coin-bot/<오늘>-r0131-pre-reanchor.csv).
2. 엔진 cache/computed/r0131_daily.csv(일별 수익, sleeve.py --series 가 매일 갱신)로
   2020-04-12=1.0 인 누적 계열을 만들어 보드 R0131 열에 쓴다.
3. 다른 네 열(B0·B1·B2·C032)이 한 글자도 안 바뀌었는지 확인하고 보고한다.

이미 교체된 보드에서는 아무것도 쓰지 않고 "이미 교체됨"을 인쇄한다(매일 돌려도 안전).
frontier.csv 는 여기서 고치지 않는다. 이 스크립트 뒤에 export_board.py 를 --allow-reanchor
없이 돌리면 R0131 이 이미 최신이라 붙일 행이 없다고 인쇄되고 frontier 가 다시 계산된다.

  python reanchor_r0131.py                       # 실제 교체
  python reanchor_r0131.py --dry-run             # 비교만
"""
import argparse
import csv
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parents[3]      # 클론 루트
BOARD = HERE / 'projects' / 'coin' / 'knowledge' / 'board' / 'equity_daily.csv'
SERIES = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/computed/r0131_daily.csv')
START = '2020-04-12'
COLS = ['date', 'B0', 'B1', 'B2', 'R0131', 'C032']
TOL = 1e-6          # 보드가 소수 여섯 자리라 수익 비교도 같은 자리에서 본다


def load_returns(path):
    """일별 수익 계열(엔진 형식 'date,0')."""
    out = {}
    with open(path, newline='') as f:
        for row in csv.reader(f):
            if not row or row[0].lower() == 'date':
                continue
            out[row[0][:10]] = float(row[1])
    return out


def target_nav(rets, dates):
    """START 를 1.0 으로 맞춘 누적 계열. START 다음 날부터 수익을 곱한다."""
    nav, v, started = {}, 1.0, False
    for d in dates:
        if d == START:
            started = True
            nav[d] = 1.0
            continue
        if not started:
            continue
        if d not in rets:
            raise SystemExit(f'{d} 수익이 계열에 없습니다. 계열 끝 {max(rets)}')
        v *= 1.0 + rets[d]
        nav[d] = v
    if not started:
        raise SystemExit(f'보드에 기준일 {START} 행이 없습니다')
    return nav


def read_board(path):
    lines = path.read_text().splitlines()
    if lines[0] != ','.join(COLS):
        raise SystemExit(f'보드 머리말이 다릅니다: {lines[0]}')
    return lines


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--board', default=str(BOARD))
    ap.add_argument('--series', default=str(SERIES))
    ap.add_argument('--snapshot', default='')
    ap.add_argument('--dry-run', action='store_true')
    a = ap.parse_args()

    board = Path(a.board)
    lines = read_board(board)
    rows = [ln.split(',') for ln in lines[1:]]
    dates = [r[0] for r in rows]
    old = {r[0]: r[4] for r in rows}

    rets = load_returns(a.series)
    nav = target_nav(rets, dates)

    # 이미 교체됐는지: 현재 열의 일별 수익이 재계산 계열과 같은가
    same = True
    prev = None
    for d in dates:
        if d not in nav:
            prev = old[d] or None
            continue
        if prev is not None and old[d]:
            r_now = float(old[d]) / float(prev) - 1.0
            if abs(r_now - rets[d]) > TOL:
                same = False
                break
        prev = old[d] or prev
    if same:
        print('이미 교체됨: 보드 R0131 수익이 재계산 계열과 같다. 쓰지 않는다')
        return 0

    snap = Path(a.snapshot) if a.snapshot else (
        HERE / 'log' / 'coin-bot' / f'{dates[-1]}-r0131-pre-reanchor.csv')
    new = {}
    for r in rows:
        d = r[0]
        r[4] = f'{nav[d]:.6f}' if d in nav else ''
        new[d] = r[4]

    # 다른 열이 한 글자도 안 바뀌었는지
    diff = []
    for i, r in enumerate(rows):
        before = lines[i + 1].split(',')
        if before[:4] != r[:4] or before[5:] != r[5:]:
            diff.append(r[0])
    if diff:
        raise SystemExit(f'R0131 밖의 열이 바뀌었습니다: {diff[:5]}')

    lv_before = {d: old[d] for d in (START, '2026-11-27', dates[-1]) if old.get(d)}
    lv_after = {d: new[d] for d in lv_before}
    print(f'교체 범위 {START} ~ {dates[-1]}  ({sum(1 for d in dates if d in nav)}행)')
    for d in lv_before:
        print(f'  {d}  {lv_before[d]} -> {lv_after[d]}'
              f'  ({float(lv_after[d]) / float(lv_before[d]) - 1:+.2%})')
    print(f'다른 네 열 변경 0행 (B0·B1·B2·C032)')

    if a.dry_run:
        print('dry-run: 쓰지 않았다')
        return 0

    if snap.is_file():
        # 앞서 남긴 스냅샷은 그 뒤에 붙은 날짜가 없을 수 있다(12-05 스냅샷 뒤 12-06 행 등).
        # 겹치는 날짜의 값이 모두 같으면 그대로 둔다.
        old_snap = snap.read_text().splitlines()[1:]
        mine = {f'{d},{old[d] if old[d] else ""}' for d in dates}
        bad = [ln for ln in old_snap if ln and ln not in mine]
        if bad:
            raise SystemExit(f'스냅샷 {snap} 이 보드와 다릅니다({bad[:2]}). '
                             f'손으로 지우고 다시 돌리십시오')
        print(f'스냅샷 유지 {snap.relative_to(HERE)}')
    else:
        snap.parent.mkdir(parents=True, exist_ok=True)
        snap.write_text('\n'.join(['date,R0131'] + [
            f'{d},{old[d] if old[d] else ""}' for d in dates]) + '\n')
        print(f'스냅샷 {snap.relative_to(HERE)}')

    out = [lines[0]] + [','.join(r) for r in rows]
    board.write_text('\n'.join(out) + '\n')
    print(f'썼다: {board.relative_to(HERE)}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
