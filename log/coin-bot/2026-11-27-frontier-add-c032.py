"""C025 프론티어 표에 C032(BTC 코어 단독) 행을 더한다.

C032 는 C025 뒤에 나온 책이라 frontier.json 에 없다. C032 결과(result.json)의 계열을 같은 규칙으로
다시 만들어 C025 규칙(책별 최장, tol 0.05%p 지배 판정)으로 행·프론티어·반쪽을 다시 계산한다.
C025 결과 파일 자체는 건드리지 않고 frontier.json 에 addenda 로 표시한다.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
EXP = ROOT / 'projects' / 'coin' / 'experiments'
FJ = EXP / 'C025_frontier' / 'frontier.json'
ANN = 365.0
TOL = 0.05
LO, HI = pd.Timestamp('2021-11-01'), pd.Timestamp('2026-10-31')
W0 = 0.20


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd else float('nan'),
                n=int(len(r)), years=round(years, 2),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def frontier(pts, tol=TOL):
    keep = []
    for a, (ca, ma) in pts.items():
        if not any(cb >= ca + tol and mb >= ma + tol
                   for b, (cb, mb) in pts.items() if b != a):
            keep.append(a)
    return sorted(keep, key=lambda x: -pts[x][0])


def core_series():
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    ii = r_pub.index.intersection(frozen.index)
    core = (r_pub.loc[ii] - W0 * frozen.loc[ii]) / (1 - W0)
    return core.dropna()


def main():
    d = json.loads(FJ.read_text(encoding='utf-8'))
    core = core_series()
    p = perf(core)
    rc = core.loc[LO:HI]
    pc = perf(rc)
    row = dict(book='C032', **p, cagr_c=pc['cagr'], mdd_c=pc['mdd'], n_c=pc['n'])
    rows = [r for r in d['rows'] if r['book'] != 'C032'] + [row]
    d['rows'] = rows

    # 반쪽: 자기 중앙일
    mid = core.index[len(core) // 2]
    a, b = core[core.index < mid], core[core.index >= mid]
    pa, pb = perf(a), perf(b)
    d['halves']['C032'] = dict(split=str(mid.date()),
                               h1=dict(cagr=pa['cagr'], mdd=pa['mdd']),
                               h2=dict(cagr=pb['cagr'], mdd=pb['mdd']))
    old_f1, old_f2 = list(d['f1']), list(d['f2'])
    f1 = {k: (round(v['h1']['cagr'] * 100, 4), round(v['h1']['mdd'] * 100, 4))
          for k, v in d['halves'].items() if v.get('h1') and k != 'C032'}
    f2 = {k: (round(v['h2']['cagr'] * 100, 4), round(v['h2']['mdd'] * 100, 4))
          for k, v in d['halves'].items() if v.get('h2') and k != 'C032'}
    assert frontier(f1) == old_f1 and frontier(f2) == old_f2, '반쪽 재계산이 원본과 다르다'
    f1['C032'] = (round(pa['cagr'] * 100, 4), round(pa['mdd'] * 100, 4))
    f2['C032'] = (round(pb['cagr'] * 100, 4), round(pb['mdd'] * 100, 4))

    sd = float(core.std(ddof=1) * np.sqrt(ANN))
    sr = float((core.mean() / core.std(ddof=1)) * np.sqrt(ANN))
    d['extra']['C032'] = dict(vol=sd, sr=sr)

    pts = {r['book']: (round(r['cagr'] * 100, 4), round(r['mdd'] * 100, 4)) for r in rows}
    d['frontier'] = frontier(pts)
    F1, F2 = frontier(f1), frontier(f2)
    d['f1'], d['f2'] = F1, F2
    inter = [x for x in F1 if x in F2]
    d['keep'], d['keep_rate'] = inter, (len(inter) / len(F1) if F1 else float('nan'))
    d['addenda'] = ['C032 (BTC 코어 단독, 2026-11-27 추가)']
    FJ.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding='utf-8')

    print('C032 %s~%s %.2fy  %.2f%%  %.2f%%  %.2f  프론티어 %s'
          % (row['start'], row['end'], row['years'], p['cagr'] * 100, p['mdd'] * 100,
             p['calmar'], 'C032' in d['frontier']))
    print('공통창', round(pc['cagr'] * 100, 2), round(pc['mdd'] * 100, 2))
    print('반쪽', round(pa['cagr'] * 100, 2), round(pb['cagr'] * 100, 2), mid.date())
    print('프론티어', d['frontier'])
    print('유지', inter, round(d['keep_rate'], 2))


if __name__ == '__main__':
    main()
