"""C025 프론티어 측정 -> results/results.json.

책별 최장 시계열의 CAGR·MDD를 재고, 파레토 프론티어와 반쪽 분할 유지율을 낸다.
사전등록: finance-lab projects/coin/prereg.md ## C025 (커밋 37a71dd).
자료는 이 폴더의 cache/raw/ 만 읽는다. 실행: python run.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / 'cache' / 'raw'
OUT = HERE / 'results'
if '--out' in sys.argv:
    OUT = Path(sys.argv[sys.argv.index('--out') + 1]).resolve()
OUT.mkdir(parents=True, exist_ok=True)

import manifest

missing = manifest.missing(DATA)
if missing:
    print('자료가 빠졌습니다. cache/raw 아래에 있어야 할 파일:')
    for rel in missing:
        print('  ', rel)
    raise SystemExit(2)

LO = pd.Timestamp('2021-11-01')
FROZEN_END = pd.Timestamp('2026-10-31')   # C005·C006 재구성 검산을 맞춰 둔 창 끝


def _end_of(path, col=None):
    d = pd.read_csv(path, index_col=0, parse_dates=True)
    c = col or d.columns[0]
    s = pd.to_numeric(d[c], errors='coerce').dropna()
    return pd.to_datetime(s.index).max() if len(s) else pd.Timestamp('1970-01-01')


def _hi():
    """모든 책이 겹치는 마지막 날. 어느 책이 짧으면 거기에 맞춘다."""
    ends = []
    for f in sorted((DATA / 'books').glob('*.csv')):
        col = 'equity' if f.name == 'C019_equity.csv' else None
        ends.append(_end_of(f, col))
    for f in ('spot_btcusdt_binance_1d.csv', 'spot_btcusd_coinbase_1d.csv',
              'spot_ethusdt_binance_1d.csv'):
        d = pd.read_csv(DATA / f, parse_dates=['date'], index_col='date')
        ends.append(pd.to_datetime(d.index).max())
    comp = HERE / 'cache' / 'computed' / 'r0131_daily.csv'
    ends.append(_end_of(comp if comp.is_file() else DATA / 'r0131_daily.csv'))
    d = pd.read_csv(DATA / 'cash_DTB3.csv')
    ends.append(pd.to_datetime(d.iloc[:, 0]).max())
    return min(ends)


HI = _hi()
TOL = 0.05
ANN = 365.0
FEE_RT = 0.0015
PUB = {'C005': (0.121655790636129, -0.023325492608826), 'C006': (0.1229, -0.0326)}


def um_klines(sym):
    d = pd.read_csv(DATA / 'um' / 'kl' / f'{sym}.csv', header=None)
    idx = pd.to_datetime(d[0].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def um_funding(sym):
    d = pd.read_csv(DATA / 'um' / 'fr' / f'{sym}.csv', header=None)
    t = pd.to_numeric(d[0], errors='coerce')
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def spot_binance(name):
    d = pd.read_csv(DATA / name, parse_dates=['date'], index_col='date')
    return d.close.astype(float)


def carry_series(spot_series, perp_sym='BTCUSDT', fee_rt=FEE_RT,
                 lo='2020-01-01', hi=None):
    hi = HI if hi is None else pd.Timestamp(hi)
    p, f = um_klines(perp_sym), um_funding(perp_sym)
    df = pd.DataFrame({'spot': spot_series, 'perp': p}).dropna().loc[lo:hi]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df['fund'] = f.reindex(df.index).fillna(0.0)
    df['carry'] = rs - rp + df.fund
    df['fee'] = 0.0
    df.iloc[0, df.columns.get_loc('fee')] = fee_rt
    df.iloc[-1, df.columns.get_loc('fee')] = fee_rt
    return (df.carry - df.fee).dropna()


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    if len(r) < 30:
        return None
    eq = (1 + r).cumprod()
    cagr = float(eq.iloc[-1] ** (ANN / len(r)) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'),
                n=int(len(r)), years=round(len(r) / ANN, 2),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def daily_from_csv(path, col=None):
    d = pd.read_csv(path, index_col=0, parse_dates=True)
    c = col or d.columns[0]
    s = d[c].astype(float).dropna()
    s.index = pd.to_datetime(s.index)
    return s


def cash_series():
    d = pd.read_csv(DATA / 'cash_DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    s = d.set_index('date')['dtb3'].astype(float) / 100.0
    s = s.reindex(pd.date_range(s.index.min(), HI, freq='D')).ffill()
    return s / ANN


def rebuild_checks():
    out = {}
    for name, path, desc in [
            ('C005', 'spot_btcusdt_binance_1d.csv', 'Binance 현물'),
            ('C006', 'spot_btcusd_coinbase_1d.csv', 'Coinbase 현물')]:
        r = carry_series(spot_binance(path), hi=FROZEN_END)
        p = perf(r)
        pc, pm = PUB[name]
        out[name] = dict(desc=desc, cagr=p['cagr'], mdd=p['mdd'], n=p['n'],
                         pub_cagr=pc, pub_mdd=pm,
                         d_cagr=abs(p['cagr'] - pc), d_mdd=abs(p['mdd'] - pm),
                         ok=bool(abs(p['cagr'] - pc) <= 0.001 and abs(p['mdd'] - pm) <= 0.001))
    return out


def build_books():
    books, chk = {}, rebuild_checks()
    if chk['C005']['ok']:
        books['C005'] = carry_series(spot_binance('spot_btcusdt_binance_1d.csv'))
    if chk['C006']['ok']:
        books['C006'] = carry_series(spot_binance('spot_btcusd_coinbase_1d.csv'))
    for code, col in [('C010', 'net'), ('C011', 'net'), ('C013', None),
                      ('C014', None), ('C018', None)]:
        books[code] = daily_from_csv(DATA / 'books' / f'{code}.csv', col)
    eq = daily_from_csv(DATA / 'books' / 'C019_equity.csv', 'equity')
    books['C019'] = eq.pct_change().dropna()
    for code, col in [('C020', 'net'), ('C021', 'net'), ('C022', 'r')]:
        books[code] = daily_from_csv(DATA / 'books' / f'{code}.csv', col)
    comp = HERE / 'cache' / 'computed' / 'r0131_daily.csv'
    src = comp if comp.is_file() else DATA / 'r0131_daily.csv'
    books['R0131'] = daily_from_csv(src)
    return books, chk


SHOW = ('R0131', 'C005', 'B0', 'B2')  # B0 BTC 매수보유, B2 ETH 매수보유


def frontier(pts, tol=TOL):
    keep = []
    for a, (ca, ma) in pts.items():
        if not any(cb >= ca + tol and mb >= ma + tol
                   for b, (cb, mb) in pts.items() if b != a):
            keep.append(a)
    return sorted(keep, key=lambda x: -pts[x][0])


def main():
    books, chk = build_books()
    cash = cash_series()

    books['B0'] = spot_binance('spot_btcusdt_binance_1d.csv').pct_change()
    books['B2'] = spot_binance('spot_ethusdt_binance_1d.csv').pct_change()
    books['B1'] = cash

    series, rows = {}, []
    for name, r in books.items():
        rr = pd.Series(r).copy()
        rr.index = pd.to_datetime(rr.index)
        rr = rr.dropna()
        if name.startswith('B'):
            rr = rr[(rr.index >= pd.Timestamp('2017-08-17')) & (rr.index <= HI)]
        p = perf(rr)
        if p is None:
            print('제외', name)
            continue
        rr = rr.loc[:HI]
        if len(rr) < 30:
            print('제외(짧음)', name)
            continue
        series[name] = rr
        rc = rr[(rr.index >= LO) & (rr.index <= HI)]
        pc = perf(rc)
        rows.append(dict(book=name, **p,
                         cagr_c=pc['cagr'] if pc else None,
                         mdd_c=pc['mdd'] if pc else None,
                         n_c=pc['n'] if pc else None))

    pts = {r['book']: (round(r['cagr'] * 100, 4), round(r['mdd'] * 100, 4)) for r in rows}
    fr = frontier(pts)

    f1, f2, halves = {}, {}, {}
    for name, r in series.items():
        mid = r.index[len(r) // 2]
        a, b = r[r.index < mid], r[r.index >= mid]
        pa, pb = perf(a), perf(b)
        halves[name] = dict(split=str(mid.date()),
                            h1=dict(cagr=pa['cagr'], mdd=pa['mdd']) if pa else None,
                            h2=dict(cagr=pb['cagr'], mdd=pb['mdd']) if pb else None)
        if pa:
            f1[name] = (round(pa['cagr'] * 100, 4), round(pa['mdd'] * 100, 4))
        if pb:
            f2[name] = (round(pb['cagr'] * 100, 4), round(pb['mdd'] * 100, 4))
    F1, F2 = frontier(f1), frontier(f2)
    inter = [x for x in F1 if x in F2]
    keep_rate = len(inter) / len(F1) if F1 else float('nan')

    extra = {}
    for name, r in series.items():
        sd = float(r.std(ddof=1) * np.sqrt(ANN))
        sr = float((r.mean() / r.std(ddof=1)) * np.sqrt(ANN)) if r.std(ddof=1) else float('nan')
        extra[name] = dict(vol=sd, sr=sr)

    lev = {}
    if 'C005' in series:
        for k in (1.0, 1.5, 2.0, 2.5, 3.0):
            p = perf(series['C005'] * k)
            lev[str(k)] = dict(cagr=p['cagr'], mdd=p['mdd'])

    comp = HERE / 'cache' / 'computed' / 'r0131_daily.csv'
    summary = HERE / 'cache' / 'computed' / 'summary.json'
    src = ('계산본 ' + str(pd.Timestamp(_end_of(comp)).date())) if comp.is_file() \
        else '동봉본 ' + str(pd.Timestamp(_end_of(DATA / 'r0131_daily.csv')).date())
    res = dict(r0131_source=src, current_end=str(HI.date()),
               window_rule='책별 최장: 자료 첫날~마지막 날. 기준선 B0·B2·B1은 2017-08-17부터.',
               common_window=dict(lo=str(LO.date()), hi=str(HI.date())),
               tol=TOL, rebuild=chk, rows=rows, frontier=fr,
               halves=halves, f1=F1, f2=F2,
               keep_rate=keep_rate, keep=inter, leverage=lev, extra=extra)
    (OUT / 'results.json').write_text(json.dumps(res, indent=1, ensure_ascii=False),
                                       encoding='utf-8')


    eq = pd.DataFrame({k: (1 + v).cumprod() for k, v in series.items()})
    eq.index.name = 'date'
    eq.to_csv(OUT / 'equity_daily.csv', float_format='%.6f')

    print(f"{'book':6s} {'start':10s} {'end':10s} {'years':>6s} {'CAGR%':>8s} {'MDD%':>8s} {'calmar':>7s}")
    for r in rows:
        if r['book'] not in SHOW:
            continue
        star = '*' if r['book'] in fr else ' '
        print(f"{r['book']:6s} {r['start']} {r['end']} {r['years']:5.2f}y"
              f" {r['cagr']*100:8.2f} {r['mdd']*100:8.2f} {r['calmar']:7.2f} {star}")
    print(f'(화면은 {SHOW} 만. B0 BTC 매수보유, B2 ETH 매수보유, B1 현금. 나머지 책은 '
          f'results/results.json 과 results/coin-frontier.html)')
    print('프론티어', fr)
    print('반쪽 유지', inter, round(keep_rate, 2))
    print('재구성', {k: (round(v['d_cagr'], 5), round(v['d_mdd'], 5), v['ok'])
                     for k, v in chk.items()})


if __name__ == '__main__':
    main()
