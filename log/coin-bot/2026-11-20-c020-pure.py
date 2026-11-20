"""순수 단일 전략의 CAGR·MDD 좌표 (등급 없음, 혼합·레버리지 없음).

YJK 지시(2026-11-20): 섞지 말고, 레버리지 없이, 전략 하나하나의 CAGR·MDD만.
MDD는 일별 수익 기준. 창이 다르면 비교가 왜곡되므로 같은 창(2023-01-01~2026-10-31)을
따로 계산하고, 각자의 전 기간도 함께 남긴다.

실행: cd /tmp/rv && PYTHONPATH=<repo>/projects/coin/code ~/venv/bin/python <이 파일>
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE = '/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/code'
sys.path.insert(0, CODE)

import b26  # noqa: E402
import b28  # noqa: E402
import b32  # noqa: E402
import b33  # noqa: E402

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
OUT = Path(__file__).resolve().parent
COMMON = ('2023-01-01', '2026-10-31')


def stats(r, start=None, end=None):
    r = r.dropna()
    if start:
        r = r.loc[start:end]
    if len(r) < 60:
        return None
    eq = (1 + r).cumprod()
    yrs = len(r) / 365.25
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
                n=int(len(r)), cagr=cagr, mdd=mdd,
                ratio=abs(cagr / mdd) if mdd else float('nan'))


def main():
    series = {}
    series['R0131'] = b26.r52g(fm=1.0)[0]
    series['R0141'] = b26.run('R0141', fm=1.0)
    series['R0152'] = b28.run('R0152', fm=1.0)
    series['R0192'] = b33.run('R0192', fm=1.0, want_mult=True)[0]
    series['R0189'] = b32.run('R0189', fm=1.0, want_mult=True)[0]

    # 벤치: BTC 현 Buy and Hold
    btc = b26.D_()['BTC'].close.pct_change()
    series['BTC_BH'] = btc

    out = {'common': {}, 'full': {}}
    for k, s in series.items():
        a = stats(s, *COMMON)
        b = stats(s)
        out['common'][k] = a
        out['full'][k] = b

    pd.DataFrame({k: v for k, v in series.items()}).to_csv(OUT / '2026-11-20-c020-pure-series.csv')

    for tag in ('common', 'full'):
        print('==', tag)
        for k, v in out[tag].items():
            if v:
                print(f"  {k:8s} {v['start']}~{v['end']} CAGR {v['cagr']*100:7.2f}%  "
                      f"MDD {v['mdd']*100:7.2f}%  n {v['n']}")

    (OUT / '2026-11-20-c020-pure.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
