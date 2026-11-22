"""C024 — 코인 책 12개의 CAGR·MDD 파레토 프론티어 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C024 (커밋 c3e545a, 실행 전 push).
창: 2021-11-01 ~ 2026-10-31 (1,826일). 지배: CAGR +0.05%p 이상 & MDD +0.05%p 이상.
C005·C006은 같은 공식으로 재구성하고 전 구간 값이 원 결과와 0.10%p 안에서 맞는지 먼저 본다.
산출: frontier.json, projects/coin/frontier.html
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
TOL = 0.05          # %p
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


def carry_series(spot_series, perp_sym='BTCUSDT', fee_rt=FEE_RT, lo='2020-01-01',
                 hi='2026-10-31'):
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
                n=int(len(r)), months=round(len(r) / 30.44, 1),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


def daily_from_csv(path, col=None):
    d = pd.read_csv(path, index_col=0, parse_dates=True)
    c = col or d.columns[0]
    return d[c].astype(float).dropna()


def cash_series():
    d = pd.read_csv(RAW / 'DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    s = d.set_index('date')['dtb3'].astype(float) / 100.0
    s = s.reindex(pd.date_range(s.index.min(), HI, freq='D')).ffill()
    return s / ANN


def btc_bh():
    s = spot_binance('btcusdt')
    return s.pct_change()


def eth_bh():
    s = spot_binance('ethusdt')
    return s.pct_change()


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
    books = {}
    chk = rebuild_checks()
    for name, spot in [('C005', spot_binance('btcusdt'))]:
        pass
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
    """지배되지 않는 집합. pts: {name: (cagr%, mdd%)}. 값은 % 단위."""
    keep = []
    for a, (ca, ma) in pts.items():
        dom = False
        for b, (cb, mb) in pts.items():
            if a == b:
                continue
            if cb >= ca + tol and mb >= ma + tol:
                dom = True
                break
        if not dom:
            keep.append(a)
    return sorted(keep, key=lambda x: -pts[x][0])


def main():
    books, chk = build_books()
    cash = cash_series()
    rows, series = [], {}
    for name, r in books.items():
        rr = r.copy()
        rr.index = pd.to_datetime(rr.index)
        rr = rr[(rr.index >= LO) & (rr.index <= HI)]
        p = perf(rr)
        if p is None:
            print('제외', name, '창 안 자료 부족')
            continue
        series[name] = rr
        rows.append(dict(book=name, n=p['n'], months=p['months'], cagr=p['cagr'],
                         mdd=p['mdd'], calmar=p['calmar'], start=p['start'], end=p['end']))
    # 기준선
    btc = btc_bh()
    btc = btc[(btc.index >= LO) & (btc.index <= HI)]
    p = perf(btc)
    series['B0'] = btc
    rows.append(dict(book='B0', n=p['n'], months=p['months'], cagr=p['cagr'], mdd=p['mdd'],
                     calmar=p['calmar'], start=p['start'], end=p['end']))
    eth = eth_bh()
    eth = eth[(eth.index >= LO) & (eth.index <= HI)]
    p = perf(eth)
    series['B2'] = eth
    rows.append(dict(book='B2', n=p['n'], months=p['months'], cagr=p['cagr'], mdd=p['mdd'],
                     calmar=p['calmar'], start=p['start'], end=p['end']))
    cs = cash[(cash.index >= LO) & (cash.index <= HI)]
    p = perf(cs)
    series['B1'] = cs
    rows.append(dict(book='B1', n=p['n'], months=p['months'], cagr=p['cagr'], mdd=p['mdd'],
                     calmar=p['calmar'], start=p['start'], end=p['end']))

    pts = {r['book']: (round(r['cagr'] * 100, 4), round(r['mdd'] * 100, 4)) for r in rows}
    fr = frontier(pts)

    # 반쪽 분할 (책별 값도 남긴다)
    mid = pd.Timestamp('2024-05-01')
    f1, f2, per_book = {}, {}, {}
    for lo_, hi_, tgt in [(LO, mid, f1), (mid, HI, f2)]:
        for name, r in series.items():
            rr = r[(r.index >= lo_) & (r.index < hi_)]
            p = perf(rr)
            if p:
                tgt[name] = (round(p['cagr'] * 100, 4), round(p['mdd'] * 100, 4))
                per_book.setdefault(name, {})['h1' if tgt is f1 else 'h2'] = dict(
                    cagr=round(p['cagr'] * 100, 3), mdd=round(p['mdd'] * 100, 3))
    h1 = frontier(f1)
    h2 = frontier(f2)
    inter = sorted(set(h1) & set(h2), key=lambda x: -f1[x][0])
    keep_rate = len(inter) / len(h1) if h1 else float('nan')

    # 변동성·샤프 (참고 열)
    extra = {}
    for name, r in series.items():
        sd = float(r.std(ddof=1) * np.sqrt(ANN))
        sr = float((r.mean() / r.std(ddof=1)) * np.sqrt(ANN)) if r.std(ddof=1) else float('nan')
        extra[name] = dict(vol=sd, sr=sr)

    # C005 레버리지 참조선
    lev = {}
    if 'C005' in series:
        base = series['C005']
        for k in (1.0, 1.5, 2.0, 2.5, 3.0):
            p = perf(base * k)
            lev[str(k)] = dict(cagr=round(p['cagr'] * 100, 3), mdd=round(p['mdd'] * 100, 3))

    res = dict(window=dict(lo=str(LO.date()), hi=str(HI.date()), days=int(len(cs)),
                           tol=TOL),
               rebuild=chk, rows=rows, frontier=fr, halves=dict(
                   f1=h1, f2=h2, mid=str(mid.date()), keep_rate=keep_rate,
                   inter=inter, new_in_f2=sorted(set(f2) - set(f1))),
               leverage=lev, per_book=per_book, extra=extra,
               capital_note={'C005': 1.15, 'C021': 1.5})
    (OUT / 'frontier.json').write_text(json.dumps(res, indent=1, default=float,
                                                  ensure_ascii=False))
    print('재구성 검증')
    for k, v in chk.items():
        print(f"  {k} {v['desc']} CAGR {v['cagr']*100:.2f}% (원문 {v['pub_cagr']*100:.2f}%)"
              f" MDD {v['mdd']*100:.2f}% (원문 {v['pub_mdd']*100:.2f}%) ok={v['ok']}")
    print('창', LO.date(), '~', HI.date(), '일수', len(cs))
    print(f"{'책':6s} {'CAGR%':>8s} {'MDD%':>8s} {'Calmar':>7s} {'일수':>6s}")
    for r in sorted(rows, key=lambda x: -x['cagr']):
        star = '*' if r['book'] in fr else ' '
        print(f"{r['book']:6s} {r['cagr']*100:8.2f} {r['mdd']*100:8.2f}"
              f" {r['calmar']:7.2f} {r['n']:6d} {star}")
    print('프론티어', fr)
    print('전반', h1)
    print('후반', h2)
    print('유지', inter, 'rate', round(keep_rate, 2), '새로', sorted(set(f2) - set(f1)))
    print('레버리지', lev)


if __name__ == '__main__':
    main()
