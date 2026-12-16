#!/usr/bin/env python3
"""알트 슬리브 r3_ret.csv 를 원자료 끝(kl/fr)까지 늘린다.

r3_ret.csv 는 R0131 의 20% 알트 슬리브 수익 동결본이고, C032 역산
(r_C032 = (r_R0131 - 0.2*r_r3)/0.8)의 입력이다. 이 파일이 멈추면 C032 곡선도 멈춘다.
2026-12-16 지적(Manager): 패널 캐시가 낡아 C032 가 결정일보다 뒤처졌다.

하는 일:
  1. 엔진 원자료 cache/raw/um/kl, fr 에서 패널을 매번 새로 만든다(캐시 파일 재사용 안 함).
  2. xs.backtest(P, mom_score, fund_mult=1.0) 로 r3 수익을 다시 계산한다.
  3. 동결본 r3_ret.csv 와 겹치는 구간의 값이 1e-9 안에서 같은지 확인한다.
     하나라도 다르면 아무것도 쓰지 않고 종료 코드 1 로 멈춘다.
  4. 겹침이 맞으면 동결본 끝 뒤의 새 날짜 행만 덧붙인다. 기존 줄은 바이트 그대로 둔다.

쓰는 법 (클론 어디서나):
  python projects/coin/code/sleeve_r3_extend.py
"""
import os
import sys
import tempfile
from pathlib import Path

import pandas as pd

CLONE = Path(__file__).resolve().parents[3]
CODE = CLONE / 'projects' / 'coin' / 'code'
RAW_UM = CLONE / 'projects' / 'coin' / 'code' / 'v8' / 'cache' / 'raw' / 'um'
FROZEN = CLONE / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv'
COLS = ['ret', 'gross', 'net', 'turn', 'fund']
TOL = 1e-9


def main() -> int:
    if not (RAW_UM / 'kl').is_dir():
        print(f'원자료가 없습니다: {RAW_UM}')
        return 2
    tmp = Path(tempfile.mkdtemp(prefix='r3ext_'))
    (tmp / 'data').mkdir()
    (tmp / 'data' / 'um').symlink_to(RAW_UM)
    old_cwd = os.getcwd()
    os.chdir(tmp)
    sys.path.insert(0, str(CODE))
    try:
        import xs
        P = xs.panels(cache=str(tmp / 'panels.pkl'))
        C = P['close']
        print(f"panel {C.shape[0]} days x {C.shape[1]} symbols  "
              f"{C.index.min().date()}..{C.index.max().date()}")
        T = xs.backtest(P, xs.mom_score, fund_mult=1.0)[COLS]
        T.index.name = 'date'
        del P
        frozen = pd.read_csv(FROZEN, parse_dates=['date']).set_index('date')
        idx = frozen.index.intersection(T.index)
        if idx.empty:
            print('겹치는 날짜가 없습니다. 동결본을 확인하십시오.')
            return 1
        bad = False
        for c in COLS:
            d = (frozen.loc[idx, c] - T.loc[idx, c]).abs()
            mx = float(d.max())
            print(f'  {c:6} maxdiff {mx:.3e}  nonzero {int((d > TOL).sum())}')
            if mx > TOL:
                bad = True
        if bad:
            print('겹침 재현 실패. r3_ret.csv 를 쓰지 않는다.')
            return 1
        new = T.loc[T.index > frozen.index.max()]
        if new.empty:
            print(f"늘릴 행 없음. r3_ret.csv 끝 {frozen.index.max().date()}")
            return 0
        text = FROZEN.read_text()
        if not text.endswith('\n'):
            print('r3_ret.csv 끝에 개행이 없습니다. 쓰지 않는다.')
            return 1
        add = new.to_csv(header=False)
        FROZEN.write_text(text + add)
        print(f'r3_ret.csv +{len(new)}행  {new.index[0].date()}..{new.index[-1].date()}  (끝 {len(frozen) + len(new)}행)')
        return 0
    finally:
        os.chdir(old_cwd)


if __name__ == '__main__':
    raise SystemExit(main())
