"""D:\\finance-lab\\coin-frontier 배포 패키지를 만든다 (coin-bot).

저장소의 C025_frontier/{measure,gen_html}.py를 패키지 루트 기준 상대경로로 바꿔 넣고,
필요한 원자료만 data/ 로 복사한 뒤, 같은 파이썬으로 두 번 돌려 frontier.json이
저장소 값과 일치하는지 확인한다.
"""
import json
import shutil
from pathlib import Path

REPO = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab')
STAGE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/dist/coin-frontier')

if STAGE.exists():
    shutil.rmtree(STAGE)
(STAGE / 'data' / 'um' / 'kl').mkdir(parents=True)
(STAGE / 'data' / 'um' / 'fr').mkdir(parents=True)
(STAGE / 'data' / 'books').mkdir(parents=True)
(STAGE / 'output' / 'extra').mkdir(parents=True)

RAW = REPO / 'data' / 'raw'
EXP = REPO / 'projects' / 'coin' / 'experiments'

FILES = [
    (RAW / 'um' / 'kl' / 'BTCUSDT.csv', 'data/um/kl/BTCUSDT.csv'),
    (RAW / 'um' / 'fr' / 'BTCUSDT.csv', 'data/um/fr/BTCUSDT.csv'),
    (RAW / 'btcusdt_binance_1d.csv', 'data/spot_btcusdt_binance_1d.csv'),
    (RAW / 'ethusdt_binance_1d.csv', 'data/spot_ethusdt_binance_1d.csv'),
    (RAW / 'btcusd_coinbase_1d.csv', 'data/spot_btcusd_coinbase_1d.csv'),
    (RAW / 'DTB3.csv', 'data/cash_DTB3.csv'),
    (REPO / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv', 'data/r0131_daily.csv'),
    (EXP / 'C010' / 'book_daily.csv', 'data/books/C010.csv'),
    (EXP / 'C011' / 'book_daily.csv', 'data/books/C011.csv'),
    (EXP / 'C013' / 'book_daily.csv', 'data/books/C013.csv'),
    (EXP / 'C014' / 'book_daily.csv', 'data/books/C014.csv'),
    (EXP / 'C018' / 'book_daily.csv', 'data/books/C018.csv'),
    (EXP / 'C019' / 'equity_daily.csv', 'data/books/C019_equity.csv'),
    (EXP / 'C020' / 'book_daily.csv', 'data/books/C020.csv'),
    (EXP / 'C021' / 'book_daily.csv', 'data/books/C021.csv'),
    (EXP / 'C022' / 'book_daily.csv', 'data/books/C022.csv'),
    (EXP / 'C026_mix' / 'result.json', 'output/extra/C026_result.json'),
    (EXP / 'C027_regime' / 'result.json', 'output/extra/C027_result.json'),
]
for src, dst in FILES:
    if not src.exists():
        raise SystemExit(f'없는 파일: {src}')
    shutil.copy2(src, STAGE / dst)

MEASURE = '''"""C025 프론티어 측정 -> output/frontier.json.

책별 최장 시계열의 CAGR·MDD를 재고, 파레토 프론티어와 반쪽 분할 유지율을 낸다.
사전등록: finance-lab projects/coin/prereg.md ## C025 (커밋 37a71dd).
자료는 이 폴더의 data/ 만 읽는다. 실행: python measure.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / 'data'
OUT = HERE / 'output'
OUT.mkdir(exist_ok=True)

LO, HI = pd.Timestamp('2021-11-01'), pd.Timestamp('2026-10-31')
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
        r = carry_series(spot_binance(path))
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
    books['R0131'] = daily_from_csv(DATA / 'r0131_daily.csv')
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
    print('프론티어', fr)
    print('반쪽 유지', inter, round(keep_rate, 2))
    print('재구성', {k: (round(v['d_cagr'], 5), round(v['d_mdd'], 5), v['ok'])
                     for k, v in chk.items()})


if __name__ == '__main__':
    main()
'''
(STAGE / 'measure.py').write_text(MEASURE, encoding='utf-8')

# gen_html.py: 저장소 판본에서 경로만 바꾼다.
g = (EXP / 'C025_frontier' / 'gen_html.py').read_text(encoding='utf-8')
head_old = """HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = ROOT / 'projects' / 'coin' / 'frontier.html'"""
head_new = """HERE = Path(__file__).resolve().parent
OUT = HERE / 'output'
OUT_HTML = OUT / 'coin-frontier.html'
EXTRA = OUT / 'extra'"""
assert head_old in g
g = g.replace(head_old, head_new)
assert "(HERE / 'frontier.json')" in g
g = g.replace("(HERE / 'frontier.json')", "(OUT / 'frontier.json')")
old26 = "q = Path(__file__).resolve().parents[1] / 'C026_mix' / 'result.json'"
old27 = "q = Path(__file__).resolve().parents[1] / 'C027_regime' / 'result.json'"
assert old26 in g and old27 in g
g = g.replace(old26, "q = EXTRA / 'C026_result.json'")
g = g.replace(old27, "q = EXTRA / 'C027_result.json'")
assert "OUT.write_text(html, encoding='utf-8')" in g
g = g.replace("OUT.write_text(html, encoding='utf-8')", "OUT_HTML.write_text(html, encoding='utf-8')")
g = g.replace("print('wrote', OUT, len(html), 'bytes')", "print('wrote', OUT_HTML, len(html), 'bytes')")
g = g.replace('"""C025 — frontier.json -> projects/coin/frontier.html (자체 포함 단일 파일).',
              '"""frontier.json -> output/coin-frontier.html (자체 포함 단일 파일).')
(STAGE / 'gen_html.py').write_text(g, encoding='utf-8')

BUILD = '''"""measure.py -> gen_html.py 를 차례로 실행한다. 실행: python build.py"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
for name in ('measure.py', 'gen_html.py'):
    print('==', name, flush=True)
    r = subprocess.run([sys.executable, str(HERE / name)], cwd=str(HERE))
    if r.returncode != 0:
        sys.exit(f'{name} 실패 (종료코드 {r.returncode})')
print('완료. output/coin-frontier.html 을 연다.')
'''
(STAGE / 'build.py').write_text(BUILD, encoding='utf-8')

BAT = '''@echo off
setlocal
cd /d "%~dp0"
py -3 build.py
if errorlevel 1 python build.py
if errorlevel 1 pause
'''
(STAGE / 'run.bat').write_text(BAT.replace('\n', '\r\n'), encoding='utf-8')

(STAGE / 'requirements.txt').write_text('pandas>=2.0\nnumpy>=1.24\n', encoding='utf-8')

print('staged', STAGE)
print('files', sum(1 for _ in STAGE.rglob('*') if _.is_file()))
