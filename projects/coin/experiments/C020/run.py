"""C020 — 분기물 베이시스 캐리(현물 롱 + 분기물 숏, 만기 보유).

사전등록: projects/coin/prereg.md ## C020 (커밋 b3ed038, 실행 전 push).

f = clip(b/0.10, 0, 1), b = (F/S - 1) * 365/T (연율 베이시스, T = 잔존일).
노출 f는 주간(일요일) 재산정하고 1일 지연 적용. 만기일 뒤에는 다음 분기물로 롤.
손익 = f_{t-1} * (현물 수익 - 같은 계약 선물 수익) - 비용(5bp/leg).
CAGR·MDD는 일별 수익 기준. 판정 통계량은 월별 수익의 연율 샤프.
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
QD = ROOT / 'data' / 'raw' / 'deribit_quarterly'
OUT = Path(__file__).resolve().parent

FEE = 0.0005
THRESH = 0.10
ANN = 365.0
BLOCK = 3
B = 10000
SEEDS = [20261121, 20261122, 20261123]
DELTA_STAR = 1.5


def load():
    # 시계 정렬: 분기물 일봉 라벨 D의 종가는 현물 D+1 08:00 UTC 종가와 같은 시각이다
    # (corr 0.995, 점검은 results.md §5). 그래서 현물도 08:00 UTC 종가를 D 라벨로 옮겨 쓴다.
    h1 = pd.read_csv(ROOT / 'data' / 'raw' / 'btcusdt_spot_1h.csv',
                     parse_dates=['ts']).set_index('ts')['close'].astype(float)
    bars = h1[h1.index.hour == 7]
    spot = pd.Series(bars.values, index=bars.index.normalize() - pd.Timedelta(days=1),
                     name='close')
    con = pd.read_csv(QD / '_contracts.csv')
    frames = {}
    for r in con.itertuples():
        d = pd.read_csv(QD / f'{r.name}.csv', parse_dates=['date'])
        frames[r.name] = (d.set_index('date')['close'].astype(float),
                          pd.Timestamp(r.expiry))
    return spot, frames, con


def panel(spot, frames):
    """날짜별 (현물, 근월 분기물, 잔존일, 계약명, 롤 여부)."""
    dates = sorted(set(spot.index) & set().union(*[set(v[0].index) for v in frames.values()]))
    rows = []
    cur = None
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
    cost = FEE * dw                          # 현물 다리
    cost += FEE * (dw + 2 * f * d.roll)      # 선물 다리(롤은 닫고 열기 = 2회)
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
    return dict(n=int(len(r)), days=int(len(r)), years=round(yrs, 3), cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'), sr_m=sr,
                n_months=int(len(m)), start=str(r.index[0].date()), end=str(r.index[-1].date()),
                months=[float(x) for x in m.values],
                month_index=[str(x.date()) for x in m.index])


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
    """C005 §4와 같은 정의. p_boot은 평균을 뺀 블록 부트스트랩(귀무중심), p_null은 iid 정규."""
    x = np.asarray(m, float)
    sr = float(x.mean() / x.std(ddof=1) * np.sqrt(12))
    xd = x - x.mean()
    pb = np.mean([(block_boot(xd, seed=s) >= sr).mean() for s in seeds])
    sd = float(x.std(ddof=1))
    rng = np.random.default_rng(seeds[0] + 7)
    z = rng.standard_normal((20000, len(x))) * sd
    sr_null = z.mean(1) / z.std(1, ddof=1) * np.sqrt(12)
    pn = float((sr_null >= sr).mean())
    return float(sr), float(pb), float(pn), float(max(pb, pn))


def mde(m):
    yrs = len(m) / 12.0
    se = 1 / np.sqrt(yrs)
    x = np.asarray(m, float)
    iid_se = x.std(ddof=1) / np.sqrt(len(x)) * np.sqrt(12)
    return dict(se_sr0=float(se), mde_iid=float(2.8 * se),
                hac_ratio=float(iid_se / (1 / np.sqrt(yrs))))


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
    net_a, gross_a, _ = book(d, weights(d, always=True))

    p = perf(net)
    pa = perf(net_a)
    sr, pb, pn, pm = boot_test(p['months'])
    md = mde(p['months'])
    h = halves(net)

    btc = perf(d.S.pct_change())
    bench = {'btc': {k: btc[k] for k in ('cagr', 'mdd', 'calmar', 'sr_m', 'start', 'end', 'n')}}
    bench['always'] = {k: pa[k] for k in ('cagr', 'mdd', 'calmar', 'sr_m')}
    bench['gross'] = dict(cagr=perf(gross)['cagr'], mdd=perf(gross)['mdd'],
                          calmar=perf(gross)['calmar'])
    bench['cost_ann'] = float(cost.sum() / (len(net) / ANN))

    rob = {}
    for k, kw in [('thresh05', dict(thresh=0.05)), ('thresh15', dict(thresh=0.15))]:
        r2 = book(d, weights(d, **kw))[0]
        q = perf(r2)
        rob[k] = {x: q[x] for x in ('cagr', 'mdd', 'calmar', 'sr_m')}
    r2 = book(d, weights(d, always=True))[0]
    q = perf(r2)
    rob['always'] = {x: q[x] for x in ('cagr', 'mdd', 'calmar', 'sr_m')}
    d2 = d.copy()
    g = f.shift(1).fillna(0.0) * (d2.Sret - d2.Fret.fillna(0.0))
    c2 = (FEE * 2) * (f.diff().abs().fillna(f.abs()) * 2)
    q = perf((g - c2).fillna(0.0))
    rob['fee_2x'] = {x: q[x] for x in ('cagr', 'mdd', 'calmar', 'sr_m')}

    by_year = {}
    for y, g in net.groupby(net.index.year):
        q = perf(g)
        by_year[int(y)] = dict(ret=float((1 + g).prod() - 1), mdd=q['mdd'],
                               f_mean=float(f[f.index.year == y].mean()),
                               basis_ann=float(d.basis[d.index.year == y].mean()))

    gate = dict(cagr_ok=p['cagr'] > 0, calmar_ok=p['calmar'] > btc['calmar'],
                p_ok=pm < 0.05, mde_ok=md['mde_iid'] <= DELTA_STAR,
                halves_ok=h['h1']['cagr'] > 0 and h['h2']['cagr'] > 0)
    all_ok = all(gate.values())
    fail_all = (not gate['cagr_ok']) and (not gate['p_ok']) and gate['mde_ok']

    res = dict(experiment='C020', prereg_commit='b3ed038',
               project='coin',
               title='분기물 베이시스 캐리(현물 롱 + 분기물 숏, 만기 보유)',
               env=dict(python=platform.python_version(), numpy=np.__version__,
                        pandas=pd.__version__),
               seeds=SEEDS, params=dict(fee=FEE, thresh=THRESH, block=BLOCK, B=B,
                                        delta_star=DELTA_STAR, roll='nearest quarterly'),
               sample=dict(start=p['start'], end=p['end'], days=p['days'],
                           months=p['n_months'], contracts=int(con.shape[0])),
               main={k: v for k, v in p.items() if k not in ('months', 'month_index')},
               test=dict(sr_m=sr, p_boot=pb, p_null=pn, p_main=pm, **md),
               gate=gate, verdict=('WATCH' if all_ok else ('FAIL' if fail_all else '미확정')),
               halves=h,
               bench=bench, robustness=rob, yearly=by_year,
               exposure=dict(f_mean=float(f.mean()), share_on=float((f > 0).mean()),
                             share_full=float((f >= 0.999).mean()),
                             basis_mean=float(d.basis.mean()),
                             basis_share_pos=float((d.basis > 0).mean()),
                             basis_by_year={int(y): float(g.mean())
                                            for y, g in d.basis.groupby(d.basis.index.year)}),
               )
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False, default=float))
    net.rename('net').to_csv(OUT / 'book_daily.csv')
    f.rename('f').to_csv(OUT / 'exposure_daily.csv')
    d[['S', 'F', 'dte', 'basis', 'name']].to_csv(OUT / 'panel_daily.csv')
    print('main', {k: round(v, 4) if isinstance(v, float) else v
                   for k, v in res['main'].items()})
    print('test', {k: round(v, 4) for k, v in res['test'].items()})
    print('bench', {k: {kk: (round(vv, 4) if isinstance(vv, float) else vv)
                        for kk, vv in v.items()} if isinstance(v, dict) else round(v, 4)
                    for k, v in bench.items()})
    print('halves', {k: (round(v['cagr'], 4), round(v['mdd'], 4)) for k, v in h.items() if k != 'split'})
    print('rob', {k: (round(v['cagr'], 4), round(v['mdd'], 4), round(v['calmar'], 3))
                  for k, v in rob.items()})
    print('yearly', {k: (round(v['ret'], 3), round(v['f_mean'], 2)) for k, v in by_year.items()})
    print('exp', {k: round(v, 3) for k, v in res['exposure'].items() if isinstance(v, float)})
    print('verdict', res['verdict'], gate)


if __name__ == '__main__':
    main()
