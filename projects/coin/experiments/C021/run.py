"""C021 — C020 거래소 이식: Binance USDⓈ-M 분기물로 같은 f.

사전등록: projects/coin/prereg.md ## C021 (커밋 df53ef0, 실행 전 push).

f = clip(b/0.10, 0, 1), b = (F/S - 1) * 365/T. 근월 분기물, 만기 롤, 주간 재산정, 1일 지연.
손익 = f_{t-1} * (현물 수익 - 같은 계약 선물 수익) - 비용(5bp/leg).
선물·현물 모두 라벨 D 23:59:59 UTC 종가라 시계 이동이 없다.
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
QD = ROOT / 'data' / 'raw' / 'binance_quarterly'
OUT = Path(__file__).resolve().parent

FEE = 0.0005
THRESH = 0.10
ANN = 365.0
BLOCK = 3
B = 10000
SEEDS = [20261121, 20261122, 20261123]
DELTA_STAR = 1.5


def load():
    spot = pd.read_csv(ROOT / 'data' / 'raw' / 'btcusdt_binance_1d.csv',
                       parse_dates=['date']).set_index('date')['close'].astype(float)
    spot = spot[~spot.index.duplicated()].sort_index()
    con = pd.read_csv(QD / '_contracts.csv')
    frames = {}
    for r in con.itertuples():
        d = pd.read_csv(QD / f'{r.name}.csv', parse_dates=['date'])
        frames[r.name] = (d.set_index('date')['close'].astype(float),
                          pd.Timestamp(r.expiry))
    return spot, frames, con


def panel(spot, frames):
    allidx = set().union(*[set(v[0].index) for v in frames.values()])
    dates = sorted(set(spot.index) & allidx)
    rows, cur = [], None
    for t in dates:
        cands = [(exp, n) for n, (s, exp) in frames.items() if exp >= t and t in s.index]
        if not cands:
            continue
        exp, name = min(cands)
        T = max((exp - t).days, 1)
        S = float(spot.loc[t])
        F = float(frames[name][0].loc[t])
        roll = 0 if cur in (None, name) else 1
        cur = name
        rows.append((t, S, F, T, name, roll))
    d = pd.DataFrame(rows, columns=['date', 'S', 'F', 'dte', 'name', 'roll']).set_index('date')
    d['Fret'] = d.groupby('name')['F'].pct_change()
    d.loc[d.roll == 1, 'Fret'] = np.nan
    d['Sret'] = d['S'].pct_change()
    d['basis'] = (d.F / d.S - 1) * 365.0 / d['dte']
    return d


def weights(d, thresh=THRESH, always=False):
    if always:
        return pd.Series(1.0, index=d.index)
    w = (d.basis / thresh).clip(0.0, 1.0)
    weekly = w[w.index.dayofweek == 6]
    return weekly.reindex(d.index).ffill().shift(1).fillna(0.0)


def book(d, f):
    dw = f.diff().abs().fillna(f.abs())
    cost = FEE * dw
    cost += FEE * (dw + 2 * f * d.roll)
    gross = f.shift(1).fillna(0.0) * (d.Sret - d.Fret.fillna(0.0))
    net = (gross - cost).fillna(0.0)
    return net, gross, cost


def perf(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    yrs = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    m = (1 + r).resample('ME').prod() - 1
    sr = float(m.mean() / m.std(ddof=1) * np.sqrt(12)) if len(m) > 2 else float('nan')
    return dict(n=int(len(r)), years=round(yrs, 3), cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'), sr_m=sr,
                n_months=int(len(m)), start=str(r.index[0].date()), end=str(r.index[-1].date()),
                months=[float(x) for x in m.values])


def block_boot(m, block=BLOCK, B=B, seed=0):
    x = np.asarray(m, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, size=(B, nb))
    idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
    samp = x[idx].reshape(B, -1)[:, :n]
    return samp.mean(1) / samp.std(1, ddof=1) * np.sqrt(12)


def boot_test(m, seeds=SEEDS):
    x = np.asarray(m, float)
    sr = float(x.mean() / x.std(ddof=1) * np.sqrt(12))
    xd = x - x.mean()
    pb = float(np.mean([(block_boot(xd, seed=s) >= sr).mean() for s in seeds]))
    sd = float(x.std(ddof=1))
    rng = np.random.default_rng(seeds[0] + 7)
    z = rng.standard_normal((20000, len(x))) * sd
    sr_null = z.mean(1) / z.std(1, ddof=1) * np.sqrt(12)
    pn = float((sr_null >= sr).mean())
    return float(sr), float(pb), float(pn), float(max(pb, pn))


def mde(m):
    yrs = len(m) / 12.0
    se = 1 / np.sqrt(yrs)
    return dict(se_sr0=float(se), mde_iid=float(2.8 * se))


def halves(r):
    mid = r.index[len(r) // 2]
    out = {'split': str(mid.date())}
    for k, rr in [('h1', r[r.index < mid]), ('h2', r[r.index >= mid])]:
        p = perf(rr)
        out[k] = {q: p[q] for q in ('cagr', 'mdd', 'calmar', 'sr_m', 'start', 'end')}
    return out


def main():
    spot, frames, con = load()
    d = panel(spot, frames)
    f = weights(d)
    net, gross, cost = book(d, f)
    net_a, _, _ = book(d, weights(d, always=True))

    p = perf(net)
    pa = perf(net_a)
    sr, pb, pn, pm = boot_test(p['months'])
    md = mde(p['months'])
    h = halves(net)

    btc = perf(d.S.pct_change())
    bench = {'btc': {k: btc[k] for k in ('cagr', 'mdd', 'calmar', 'sr_m', 'start', 'end', 'n')},
             'always': {k: pa[k] for k in ('cagr', 'mdd', 'calmar', 'sr_m')},
             'cost_ann': float(cost.sum() / (len(net) / ANN))}

    rob = {}
    for k, kw in [('thresh05', dict(thresh=0.05)), ('thresh15', dict(thresh=0.15)),
                  ('always', dict(always=True))]:
        q = perf(book(d, weights(d, **kw))[0])
        rob[k] = {x: q[x] for x in ('cagr', 'mdd', 'calmar', 'sr_m')}
    g2 = f.shift(1).fillna(0.0) * (d.Sret - d.Fret.fillna(0.0))
    c2 = 2 * cost
    q = perf((g2 - c2).fillna(0.0))
    rob['fee_2x'] = {x: q[x] for x in ('cagr', 'mdd', 'calmar', 'sr_m')}

    by_year = {}
    for y, g in net.groupby(net.index.year):
        q = perf(g)
        by_year[int(y)] = dict(ret=float((1 + g).prod() - 1), mdd=q['mdd'],
                               f_mean=float(f[f.index.year == y].mean()),
                               basis_ann=float(d.basis[d.index.year == y].mean()))

    # 날짜 구멍: 분기물이 없어 빠진 날
    full = pd.date_range(d.index[0], d.index[-1], freq='D')
    gaps = sorted(set(full) - set(d.index))

    # 두 다리 상관(같은 계약 안에서)
    x = pd.concat([d.Sret, d.Fret], axis=1).dropna()
    corr = float(x.iloc[:, 0].corr(x.iloc[:, 1]))

    gate = dict(cagr_ok=p['cagr'] > 0, calmar_ok=p['calmar'] > btc['calmar'],
                p_ok=pm < 0.05, mde_ok=md['mde_iid'] <= DELTA_STAR,
                halves_ok=h['h1']['cagr'] > 0 and h['h2']['cagr'] > 0)
    if all(gate.values()):
        verdict = 'WATCH'
    elif (not gate['cagr_ok']) and (not gate['p_ok']) and gate['mde_ok']:
        verdict = 'FAIL'
    else:
        verdict = '미확정'

    res = dict(experiment='C021', prereg_commit='df53ef0', project='coin',
               title='C020 거래소 이식: Binance USDM 분기물',
               env=dict(python=platform.python_version(), numpy=np.__version__,
                        pandas=pd.__version__),
               seeds=SEEDS,
               params=dict(fee=FEE, thresh=THRESH, block=BLOCK, B=B,
                           delta_star=DELTA_STAR, roll='nearest quarterly'),
               sample=dict(start=p['start'], end=p['end'], days=p['n'],
                           years=p['years'], months=p['n_months'],
                           contracts=int(len(con)), gaps=len(gaps)),
               main={k: v for k, v in p.items() if k != 'months'},
               stat=dict(sr_m=sr, p_boot=pb, p_null=pn, p_main=pm, **md),
               halves=h, bench=bench, robustness=rob, yearly=by_year,
               exposure=dict(f_mean=float(f.mean()), share_on=float((f > 0).mean()),
                             share_full=float((f >= 0.999).mean()),
                             basis_mean=float(d.basis.mean()),
                             corr_legs=corr,
                             dte_mean=float(d.dte.mean())),
               gate=gate, verdict=verdict)
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    net.to_csv(OUT / 'book_daily.csv', header=['net'])
    print('main', {k: (round(v, 4) if isinstance(v, float) else v) for k, v in res['main'].items()})
    print('stat', {k: round(v, 4) for k, v in res['stat'].items()})
    print('bench', {k: ({kk: (round(vv, 4) if isinstance(vv, float) else vv)
                         for kk, vv in v.items()} if isinstance(v, dict) else round(v, 4))
                    for k, v in bench.items()})
    print('rob', {k: (round(v['cagr'], 3), round(v['mdd'], 3), round(v['calmar'], 2))
                  for k, v in rob.items()})
    print('halves', {k: (round(v['cagr'], 3), round(v['mdd'], 3)) for k, v in h.items() if k != 'split'})
    print('yearly', {k: (round(v['ret'], 3), round(v['f_mean'], 2), round(v['basis_ann'], 3))
                     for k, v in by_year.items()})
    print('exp', {k: round(v, 3) for k, v in res['exposure'].items()})
    print('gaps', len(gaps), gaps[:5])
    print('verdict', verdict, gate)


if __name__ == '__main__':
    main()
