"""CAGR/MDD 기준 재정렬 (일별 기준 MDD). 등급 없음. YJK 지시: 샤프 대신 CAGR·MDD.

앞 조합 진단(c015)은 월별 수익으로 MDD를 계산해 낙폭을 과소평가했다(월별 −0.31% 대 일별 −3.26%).
여기서는 일별 수익으로 다시 계산하고, 목표 MDD별 최고 CAGR 조합을 찾는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
C006 = REPO / 'projects/coin/experiments/C006'
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(C006))
import run_cross as RC  # noqa: E402


def stats(r):
    eq = (1 + r).cumprod()
    yrs = len(r) / 365.25
    cagr = eq.iloc[-1] ** (1 / yrs) - 1
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=float(cagr), mdd=mdd, ratio=float(cagr / abs(mdd)) if mdd else np.nan,
                n=int(len(r)))


def main():
    r6 = RC.build(RC.coinbase())['ret']
    r1 = pd.read_csv(REPO / 'log/coin-bot/2026-11-19-r0131-daily.csv', index_col=0,
                     parse_dates=True).iloc[:, 0]
    df = pd.DataFrame({'c006': r6, 'r0131': r1}).dropna()
    print('window', df.index.min().date(), df.index.max().date(), len(df))
    out = {'window': [str(df.index.min().date()), str(df.index.max().date())], 'n': len(df)}

    out['single'] = {k: stats(df[k]) for k in df.columns}
    rows = {}
    for w in [0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0]:
        for L in [1, 2, 3]:
            r = L * (w * df.c006 + (1 - w) * df.r0131)
            s = stats(r)
            s.update(w_c006=w, L=L)
            rows[f'w{w:.1f}_L{L}'] = s
    out['grid'] = rows

    for target in [0.03, 0.05, 0.08, 0.10, 0.15]:
        ok = {k: v for k, v in rows.items() if abs(v['mdd']) <= target}
        if ok:
            best = max(ok.values(), key=lambda v: v['cagr'])
            out[f'best_mdd_{int(target*100)}'] = best
            print(f'MDD<={target*100:4.0f}%  CAGR {best["cagr"]*100:6.2f}%  MDD {best["mdd"]*100:6.2f}%  '
                  f'w_c006 {best["w_c006"]}  L {best["L"]}')

    print('--- 단일')
    for k, v in out['single'].items():
        print(f'{k:6s} CAGR {v["cagr"]*100:6.2f}%  MDD {v["mdd"]*100:6.2f}%  ratio {v["ratio"]:5.2f}')
    print('--- 비레버 혼합')
    for k in ['w1.0_L1', 'w0.9_L1', 'w0.8_L1', 'w0.7_L1', 'w0.6_L1', 'w0.5_L1']:
        v = rows[k]
        print(f'{k:10s} CAGR {v["cagr"]*100:6.2f}%  MDD {v["mdd"]*100:6.2f}%  ratio {v["ratio"]:5.2f}')

    (OUT / '2026-11-19-c019-cagrmdd.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print('saved')


if __name__ == '__main__':
    main()
