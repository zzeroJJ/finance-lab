"""C022 — 펀딩 문턱: 현금이자+비용+버퍼를 넘을 때만 캐리.

사전등록: projects/coin/prereg.md ## C022 (커밋 a34d59a).
F7 = 직전 7일 펀딩 합 x 365/7 (연율). theta = DTB3/100 + 0.024 + 0.02.
f = clip((F7 - theta)/0.05, 0, 1), 주간 재산정·1일 지연.
r = f_{t-1}(Sret - Pret + funding) - cost(왕복 10bp x |Δf|).
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
RAW = ROOT / 'data' / 'raw'
OUT = Path(__file__).resolve().parent
START, END = '2020-01-02', '2026-11-11'
COST_MONTH, BUFFER, SLOPE, FEE = 0.024, 0.02, 0.05, 0.0010
ANN, BLOCK, B = 365.0, 3, 4000
SEEDS = [20261122, 20261123, 20261124]
DELTA_STAR = 1.5


def load():
    f = pd.read_csv(RAW / 'btcusdt_funding.csv', parse_dates=['dt'])
    fs = f.set_index(f.dt.dt.floor('D')).rate.astype(float).groupby(level=0).sum()
    s = pd.read_csv(RAW / 'btcusdt_binance_1d.csv', parse_dates=['date'], index_col='date')
    spot = s.close.astype(float)
    k = pd.read_csv(RAW / 'um/kl/BTCUSDT.csv', header=None)
    idx = pd.to_datetime(k[0].astype('int64'), unit='ms').dt.floor('D')
    perp = pd.Series(k[4].astype(float).values, idx).sort_index()
    c = pd.read_csv(RAW / 'DTB3.csv')
    c.columns = ['date', 'dtb3']
    cash = pd.Series(c.dtb3.values, pd.to_datetime(c.date)).sort_index()
    d = pd.DataFrame({'spot': spot, 'perp': perp})
    d = d.loc[START:END].dropna()
    d['Sret'] = d.spot.pct_change()
    d['Pret'] = d.perp.pct_change()
    d['fund'] = fs.reindex(d.index).fillna(0.0)
    d['F7'] = d.fund.rolling(7).sum() * ANN / 7
    d['cash_ann'] = cash.reindex(d.index, method='ffill') / 100.0
    d['theta'] = d.cash_ann + COST_MONTH + BUFFER
    d = d.iloc[7:]
    return d


def weights(d, thresh_shift=0.0, lookback=7, buffer=BUFFER, slope=SLOPE):
    th = d.cash_ann + COST_MONTH + buffer + thresh_shift
    f7 = (d.fund.rolling(lookback).sum() * ANN / lookback).fillna(0.0)
    w = ((f7 - th) / slope).clip(0.0, 1.0)
    weekly = w[w.index.dayofweek == 6]
    return weekly.reindex(d.index).ffill().shift(1).fillna(0.0)


def book(d, f):
    dw = f.diff().abs().fillna(f.abs())
    cost = FEE * dw
    gross = f.shift(1).fillna(0.0) * (d.Sret - d.Pret + d.fund)
    return (gross - cost).fillna(0.0), gross, cost


def perf(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    yrs = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    m = (1 + r).resample('ME').prod() - 1
    sr = float(m.mean() / m.std(ddof=1) * np.sqrt(12)) if len(m) > 2 else float('nan')
    return dict(n=int(len(r)), years=round(yrs, 3), cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'), sr=sr)


def boot_sr(x, seed, block=BLOCK, b=B):
    """블록 부트스트랩 재표본의 연율 샤프 (관측과 같은 단위)."""
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    k = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=(b, k))
    pos = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(b, -1)[:, :n]
    samp = x[pos]
    mu = samp.mean(axis=1)
    sd = samp.std(axis=1, ddof=1)
    return mu / sd * np.sqrt(ANN)


def null_sr(x, seed, b=B):
    """부호 뒤집기 귀무의 연율 샤프."""
    rng = np.random.default_rng(seed)
    x = np.asarray(x, float)
    out = np.empty(b)
    for i in range(b):
        s = rng.choice([-1.0, 1.0], size=len(x)) * x
        out[i] = (s.mean() / s.std(ddof=1)) * np.sqrt(ANN)
    return out


def boot_mean(x, seed, block=BLOCK, b=B):
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    k = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=(b, k))
    pos = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(b, -1)[:, :n]
    return x[pos].mean(axis=1)


def mde(x, deltas=1.0):
    T = len(x) / ANN
    se0 = float(np.sqrt(deltas / T))
    return 2.8 * se0, 2.8 * se0


def buckets(d, r):
    b = pd.cut(d.F7 * 100, [-99, 0, 3, 6, 9, 12, 20, 99])
    out = {}
    for key, g in r.groupby(b, observed=True):
        fw = (1 + g).prod() ** (ANN / len(g)) - 1
        out[str(key)] = dict(days=int(len(g)), fwd_ann=float(fw),
                             mean_daily=float(g.mean()))
    return out


def main():
    d = load()
    f = weights(d)
    r, gross, cost = book(d, f)
    ra = d.Sret - d.Pret + d.fund
    cagr_cash = float((1 + d.cash_ann / ANN).prod() ** (ANN / len(d)) - 1)
    m = perf(r)
    a = perf(ra)
    m['cagr_excess'] = (1 + m['cagr']) / (1 + cagr_cash) - 1
    m['calmar_excess'] = m['cagr_excess'] / abs(m['mdd']) if m['mdd'] else float('nan')
    a['cagr_excess'] = (1 + a['cagr']) / (1 + cagr_cash) - 1
    mm = (1 + r).resample('ME').prod() - 1
    rm = (1 + ra).resample('ME').prod() - 1
    mr = mm - rm
    sr_d = float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))
    pb = float((boot_sr(r.values, SEEDS[0]) <= 0).mean())
    pn = float((null_sr(r.values, SEEDS[1]) >= sr_d).mean())
    p_delta = float((boot_mean(mr.values, SEEDS[2]) <= 0).mean())
    p_main = max(pb, pn, p_delta)
    mde_iid, mde_hac = mde(r.values)
    half = len(r) // 2
    h = {}
    for k, seg in (('h1', r.iloc[:half]), ('h2', r.iloc[half:])):
        p = perf(seg)
        p['cagr_excess'] = (1 + p['cagr']) / (1 + cagr_cash) - 1
        h[k] = p
    gate = dict(cagr_ok=bool(m['cagr_excess'] > 0),
                calmar_ok=bool(m['calmar_excess'] > a['cagr_excess'] / abs(a['mdd'])),
                p_ok=bool(p_main < 0.05), mde_ok=bool(mde_hac <= DELTA_STAR),
                halves_ok=bool(h['h1']['cagr_excess'] > 0 and h['h2']['cagr_excess'] > 0))
    verdict = 'PASS' if all(gate.values()) else ('FAIL' if not gate['cagr_ok'] and gate['mde_ok']
                                                else '미확정')
    res = dict(experiment='C022', project='coin', prereg='a34d59a', window=[START, END],
               env=dict(python=platform.python_version(), numpy=np.__version__,
                        pandas=pd.__version__),
               seeds=SEEDS, params=dict(cost_month=COST_MONTH, buffer=BUFFER, slope=SLOPE,
                                        fee=FEE, block=BLOCK),
               main=m, always=a, cash=dict(cagr=cagr_cash), halves=h,
               test=dict(sr_daily=sr_d, p_boot=pb, p_null=pn, p_delta=p_delta,
                         p_main=p_main, mde=[mde_iid, mde_hac], delta_star=DELTA_STAR),
               exposure=dict(f_mean=float(f.mean()), share_on=float((f > 0).mean()),
                             share_full=float((f >= 0.999).mean()),
                             f_when_on=float(f[f > 0].mean()) if (f > 0).any() else 0.0),
               buckets=buckets(d, r), verdict=verdict, gate=gate)
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    out = d[['F7', 'theta', 'cash_ann', 'Sret', 'Pret', 'fund']].copy()
    out['f'] = f
    out['r'] = r
    out['r_always'] = ra
    out.to_csv(OUT / 'book_daily.csv')
    print('main', {k: round(v, 4) if isinstance(v, float) else v for k, v in m.items()})
    print('always', {k: round(v, 4) if isinstance(v, float) else v for k, v in a.items()})
    print('cash', round(cagr_cash, 4))
    print('halves', {k: round(v['cagr_excess'], 4) for k, v in h.items()})
    print('buckets', res['buckets'])
    print('exp', res['exposure'])
    print('verdict', verdict, gate)


if __name__ == '__main__':
    main()
