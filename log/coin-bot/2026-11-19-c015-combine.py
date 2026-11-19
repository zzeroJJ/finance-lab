"""진단: C006(델타중립 캐리) + R0131(게이트 롱 베타) + C012(숏 분산) 조합의 증분.

등급 없음(새 신호 시험이 아니다). 목적은 자본 배분 결정 지원이다. RV001 window-compare와 같은 성격.
자료: R0131 일별 순수익(/tmp/rv/r0131_daily.csv, b26.r52g fm=1.0), C006 일별 순수익(run_cross.build),
      C012 월별 변동성 포인트(experiments/C012/book_monthly.csv).
비교는 월 단위. C012는 변동성 포인트라 자본 대비 수익률이 아니므로 상관만 쓰고 조합 손익에는 넣지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
C006 = REPO / 'projects/coin/experiments/C006'
C012 = REPO / 'projects/coin/experiments/C012'
OUT = Path(__file__).resolve().parent

sys.path.insert(0, str(C006))
import run_cross as RC  # noqa: E402

A = 365.0


def monthly(r):
    return (1 + r).resample('ME').prod() - 1


def stats(m):
    eq = (1 + m).cumprod()
    dd = (eq / eq.cummax() - 1).min()
    return dict(n=int(len(m)), sr=float(m.mean() / m.std(ddof=1) * np.sqrt(12)),
                cagr=float(eq.iloc[-1] ** (12 / len(m)) - 1), mdd=float(dd),
                worst=float(m.min()), best=float(m.max()))


def main():
    r13 = pd.read_csv('/tmp/rv/r0131_daily.csv', index_col=0, parse_dates=True).iloc[:, 0]
    df6 = RC.build(RC.coinbase())
    r6 = df6['ret']
    m13, m6 = monthly(r13), monthly(r6)
    c12 = pd.read_csv(C012 / 'book_monthly.csv', index_col=0, parse_dates=True)
    col = [c for c in c12.columns if c.lower() in ('x', 'net', 'ret')][0]
    # 창 시작일을 그 달의 월말로 붙인다(창은 월 단위 비중첩 롤)
    m12 = c12[col].copy()
    m12.index = m12.index.to_period('M').to_timestamp('M')
    m12 = m12.groupby(level=0).first()

    both = pd.concat({'R0131': m13, 'C006': m6}, axis=1).dropna()
    print('common C006+R0131', both.index.min().date(), both.index.max().date(), len(both))
    print('corr daily', round(float(pd.concat([r13, r6], axis=1).dropna().corr().iloc[0, 1]), 3))
    print('corr monthly', round(float(both.corr().iloc[0, 1]), 3))

    out = {}
    for name, m in [('C006', both['C006']), ('R0131', both['R0131'])]:
        out[name] = stats(m)
    for w in [0.5, 0.4, 0.6]:
        mix = w * both['C006'] + (1 - w) * both['R0131']
        out[f'mix_c006_{int(w*100)}'] = stats(mix)
    # 표본 내 리스크 패리티(룩어헤드, 참고용)
    vol = both.std()
    wrp = (1 / vol) / (1 / vol).sum()
    out['mix_riskparity'] = stats(both['C006'] * wrp['C006'] + both['R0131'] * wrp['R0131'])
    out['weights_riskparity'] = {k: float(v) for k, v in wrp.items()}

    j12 = m12.reindex(both.index)
    j = pd.concat({'C012': j12, 'C006': both['C006'], 'R0131': both['R0131']}, axis=1).dropna()
    out['corr_c012'] = {c: float(j['C012'].corr(j[c])) for c in ['C006', 'R0131']}
    out['c012_window'] = dict(n=int(len(j)), start=str(j.index.min().date()),
                              end=str(j.index.max().date()),
                              sr=stats(j['C012'])['sr'],
                              last12_mean=float(j['C012'].iloc[-12:].mean()))
    out['c012_by_year'] = {str(k): float(v) for k, v in j['C012'].groupby(j.index.year).mean().items()}

    (OUT / '2026-11-19-c015-combine.json').write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float))
    for k, v in out.items():
        if k.startswith(('corr', 'weights', 'c012')) or not isinstance(v, dict):
            print(k, v)
            continue
        if 'cagr' in v and 'sr' in v:
            print(f"{k:16s} SR {v['sr']:6.2f} CAGR {v['cagr']*100:7.2f}% MDD {v['mdd']*100:7.2f}% "
                  f"worst {v['worst']*100:6.2f}% n {v['n']}")
        else:
            print(k, v)


if __name__ == '__main__':
    main()
