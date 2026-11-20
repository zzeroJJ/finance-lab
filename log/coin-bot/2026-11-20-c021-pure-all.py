"""순수 단일 전략 CAGR·MDD 좌표 모음 (혼합 없음, 레버리지 없음, MDD 일별 기준).

전략 하나 = 점 하나. 섞은 값, 배수 건 값은 넣지 않는다.
창을 맞추기 위해 같은 창(2023-01-01~2026-10-31)과 각자 전 기간을 둘 다 남긴다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
C005 = REPO / 'projects/coin/experiments/C005'
C006 = REPO / 'projects/coin/experiments/C006'
OUT = Path(__file__).resolve().parent
COMMON = ('2023-01-01', '2026-10-31')

sys.path.insert(0, str(C005))
sys.path.insert(0, str(C006))
import run_carry as R5  # noqa: E402
import run_cross as R6  # noqa: E402

# 두 실험 모듈은 상대경로("data/raw")를 쓰므로 절대경로로 바꿔 준다
R5.RAW = str(REPO / 'data/raw')
R5.OUT = str(REPO / 'projects/coin/experiments/C005')
R6.RAW = str(REPO / 'data/raw')
R6.OUT = 'projects/coin/experiments/C006'


def stats(r, start=None, end=None):
    r = pd.Series(r).dropna()
    if start:
        r = r.loc[start:end]
    if len(r) < 60:
        return None
    eq = (1 + r).cumprod()
    yrs = len(r) / 365.25
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(start=str(r.index[0].date()), end=str(r.index[-1].date()), n=int(len(r)),
                cagr=cagr, mdd=mdd, ratio=abs(cagr / mdd) if mdd else float('nan'))


def book(name, col):
    d = pd.read_csv(REPO / 'projects/coin/experiments' / name / 'book_daily.csv',
                    index_col=0, parse_dates=[0])
    s = d[col].astype(float)
    s.index = pd.to_datetime(s.index)
    return s.sort_index()


def main():
    ser = {}
    c5 = R5.build('btcusdt', 'BTCUSDT')
    ser['C005 BTC'] = c5.ret
    # ETH 판: 같은 규칙, 다른 자산
    ce = R5.build('ethusdt', 'ETHUSDT')
    ser['C005 ETH'] = ce.ret
    c6 = R6.build(R6.coinbase())
    ser['C006'] = c6.ret

    ser['C010'] = book('C010', 'net')
    ser['C011'] = book('C011', 'net')
    ser['C013'] = book('C013', '0')
    ser['C014'] = book('C014', '0')
    ser['C018'] = book('C018', '0')

    rseries = pd.read_csv(OUT / '2026-11-20-c020-pure-series.csv', index_col=0, parse_dates=[0])
    for c in rseries.columns:
        ser[c] = rseries[c].dropna()

    out = {'common': {}, 'full': {}}
    for k, s in ser.items():
        a, b = stats(s, *COMMON), stats(s)
        if a:
            out['common'][k] = a
        if b:
            out['full'][k] = b

    for tag in ('common', 'full'):
        print('==', tag)
        rows = sorted(out[tag].items(), key=lambda kv: -kv[1]['cagr'])
        for k, v in rows:
            print(f"  {k:10s} {v['start']}~{v['end']} CAGR {v['cagr']*100:7.2f}%  "
                  f"MDD {v['mdd']*100:7.2f}%  ratio {v['ratio']:6.2f}")

    (OUT / '2026-11-20-c021-pure-all.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    pd.DataFrame(ser).to_csv(OUT / '2026-11-20-c021-pure-all-series.csv')
    print('saved')


if __name__ == '__main__':
    main()
