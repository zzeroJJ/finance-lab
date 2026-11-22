"""C025 — 책별 최장 시계열 CAGR·MDD 프론티어 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C025 (커밋 37a71dd, 실행 전 push).
창: 책마다 자료의 첫날~마지막 날. 지배: CAGR +0.05%p 이상 & MDD +0.05%p 이상.
공통 창(2021-11-01~2026-10-31) 값도 같이 남겨 C024와 비교한다.
산출: frontier.json -> projects/coin/frontier.html
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
RAW = ROOT / 'data' / 'raw'
EXP = ROOT / 'projects' / 'coin' / 'experiments'
OUT = Path(__file__).resolve().parent

LO, HI = pd.Timestamp('2021-11-01'), pd.Timestamp('2026-10-31')
TOL = 0.05
ANN = 365.0
FEE_RT = 0.0015
PUB = {'C005': (0.121655790636129, -0.023325492608826), 'C006': (0.1229, -0.0326)}


def um_klines(sym):
    d = pd.read_csv(RAW / 'um' / 'kl' / f'{sym}.csv', header=None)
    idx = pd.to_datetime(d[0].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def um_funding(sym):
    d = pd.read_csv(RAW / 'um' / 'fr' / f'{sym}.csv', header=None)
    t = pd.to_numeric(d[0], errors='coerce')
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def spot_binance(sym):
    d = pd.read_csv(RAW / f'{sym}_binance_1d.csv', parse_dates=['date'], index_col='date')
    return d.close.astype(float)


def carry_series(spot_series, perp_sym='BTCUSDT', fee_rt=FEE_RT,
                 lo='2020-01-01', hi='2026-10-31'):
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
    d = pd.read_csv(RAW / 'DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    s = d.set_index('date')['dtb3'].astype(float) / 100.0
    s = s.reindex(pd.date_range(s.index.min(), HI, freq='D')).ffill()
    return s / ANN


def rebuild_checks():
    out = {}
    for name, spot, desc in [('C005', spot_binance('btcusdt'), 'Binance 현물'),
                             ('C006', pd.read_csv(RAW / 'btcusd_coinbase_1d.csv',
                                                  parse_dates=['date'],
                                                  index_col='date').close.astype(float),
                              'Coinbase 현물')]:
        r = carry_series(spot)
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
        books['C005'] = carry_series(spot_binance('btcusdt'))
    if chk['C006']['ok']:
        books['C006'] = carry_series(
            pd.read_csv(RAW / 'btcusd_coinbase_1d.csv', parse_dates=['date'],
                        index_col='date').close.astype(float))
    books['C010'] = daily_from_csv(EXP / 'C010' / 'book_daily.csv', 'net')
    books['C011'] = daily_from_csv(EXP / 'C011' / 'book_daily.csv', 'net')
    books['C013'] = daily_from_csv(EXP / 'C013' / 'book_daily.csv')
    books['C014'] = daily_from_csv(EXP / 'C014' / 'book_daily.csv')
    books['C018'] = daily_from_csv(EXP / 'C018' / 'book_daily.csv')
    eq = daily_from_csv(EXP / 'C019' / 'equity_daily.csv', 'equity')
    books['C019'] = eq.pct_change().dropna()
    books['C020'] = daily_from_csv(EXP / 'C020' / 'book_daily.csv', 'net')
    books['C021'] = daily_from_csv(EXP / 'C021' / 'book_daily.csv', 'net')
    books['C022'] = daily_from_csv(EXP / 'C022' / 'book_daily.csv', 'r')
    books['R0131'] = daily_from_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv')
    return books, chk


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

    # 기준선 (2017-08-17부터)
    books['B0'] = spot_binance('btcusdt').pct_change()
    books['B2'] = spot_binance('ethusdt').pct_change()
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
        series[name] = rr
        # 공통 창 값 (C024 비교용)
        rc = rr[(rr.index >= LO) & (rr.index <= HI)]
        pc = perf(rc)
        rows.append(dict(book=name, **p,
                         cagr_c=pc['cagr'] if pc else None,
                         mdd_c=pc['mdd'] if pc else None,
                         n_c=pc['n'] if pc else None))

    pts = {r['book']: (round(r['cagr'] * 100, 4), round(r['mdd'] * 100, 4)) for r in rows}
    fr = frontier(pts)

    # 반쪽 분할: 책마다 자기 중앙일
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

    # 변동성·샤프 (참고 열)
    extra = {}
    for name, r in series.items():
        sd = float(r.std(ddof=1) * np.sqrt(ANN))
        sr = float((r.mean() / r.std(ddof=1)) * np.sqrt(ANN)) if r.std(ddof=1) else float('nan')
        extra[name] = dict(vol=sd, sr=sr)

    # C005 레버리지 참조선 (그 책의 최장 창)
    lev = {}
    if 'C005' in series:
        for k in (1.0, 1.5, 2.0, 2.5, 3.0):
            p = perf(series['C005'] * k)
            lev[str(k)] = dict(cagr=p['cagr'], mdd=p['mdd'])

    res = dict(window_rule='책별 최장: 자료 첫날~마지막 날. 기준선 B0·B2·B1은 2017-08-17부터.',
               common_window=dict(lo=str(LO.date()), hi=str(HI.date())),
               tol=TOL, rebuild=chk, rows=rows, frontier=fr,
               halves=halves, f1=F1, f2=F2,
               keep_rate=keep_rate, keep=inter, leverage=lev, extra=extra)
    (OUT / 'frontier.json').write_text(json.dumps(res, indent=1, ensure_ascii=False),
                                       encoding='utf-8')

    for r in rows:
        star = '*' if r['book'] in fr else ' '
        print(f"{r['book']:6s} {r['start']} {r['end']} {r['years']:5.2f}y"
              f" {r['cagr']*100:8.2f} {r['mdd']*100:8.2f} {r['calmar']:7.2f} {star}")
    print('프론티어(최장 창)', fr)
    print('전반', F1)
    print('후반', F2)
    print('유지', inter, round(keep_rate, 2))
    print('C024 대비', sorted(set(fr) - set(['R0131', 'C006', 'C005', 'B1'])),
          '빠짐', sorted(set(['R0131', 'C006', 'C005', 'B1']) - set(fr)))
    print('재구성', {k: (round(v['d_cagr'], 5), round(v['d_mdd'], 5), v['ok'])
                     for k, v in chk.items()})


if __name__ == '__main__':
    main()
