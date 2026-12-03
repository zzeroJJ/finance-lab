#!/usr/bin/env python3
"""C042 measurement: explosive-diagnostics (PSY/BSADF) gate on R0131."""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
OUT = Path(__file__).resolve().parent
LO, HI = '2020-04-13', '2026-11-30'
MINW = 60
THETAS = [1.0, 1.5, 2.0]
PRIMARY = 1.5
RAMP = 0.5
BLOCK, BOOT, SEED = 20, 5000, 20261203
DELTA_MIN, P_MAX = 0.30, 0.10


def read_close(path):
    out = {}
    with open(path) as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            out[r['date'][:10]] = float(r['close'])
    return out


def read_ret(path, col=1):
    out = {}
    with open(path) as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) > col and row[0]:
                try:
                    out[row[0][:10]] = float(row[col])
                except ValueError:
                    continue
    return out


def read_cash(path):
    out = {}
    with open(path) as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) >= 2 and row[1].strip():
                try:
                    out[row[0][:10]] = float(row[1])
                except ValueError:
                    continue
    return out


def bsadf(y, minw=MINW):
    dy = np.diff(y)
    x = y[:-1]
    n_obs = len(dy)
    c1 = np.concatenate([[0.0], np.cumsum(x)])
    c2 = np.concatenate([[0.0], np.cumsum(dy)])
    c3 = np.concatenate([[0.0], np.cumsum(x * x)])
    c4 = np.concatenate([[0.0], np.cumsum(x * dy)])
    c5 = np.concatenate([[0.0], np.cumsum(dy * dy)])
    out = np.full(len(y), np.nan)
    for e in range(minw, n_obs):
        a = np.arange(0, e - minw + 1)
        n = e + 1 - a
        Sx = c1[e + 1] - c1[a]
        Sy = c2[e + 1] - c2[a]
        Sxx = c3[e + 1] - c3[a]
        Sxy = c4[e + 1] - c4[a]
        Syy = c5[e + 1] - c5[a]
        den = n * Sxx - Sx * Sx
        with np.errstate(divide='ignore', invalid='ignore'):
            b = (n * Sxy - Sx * Sy) / den
            s2 = (Syy - (Sy * Sy) / n - b * (Sxy - Sx * Sy / n)) / (n - 2)
            se = np.sqrt(s2 / (Sxx - Sx * Sx / n))
            t = b / se
        t[~np.isfinite(t)] = -np.inf
        out[e + 1] = float(np.max(t))
    return out


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1 / years) - 1 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1).min())
    return dict(cagr=float(cagr), mdd=mdd, n=int(len(r)), years=round(years, 3),
                calmar=float(cagr / abs(mdd)) if mdd < 0 else float('inf'))


def boot_delta(r, base, rng):
    n = len(base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for i in range(BOOT):
        st = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = perf(r[idx])['calmar'] - perf(base[idx])['calmar']
    return out


def main():
    close = read_close(RAW / 'spot_btcusdt_binance_1d.csv')
    days = sorted(close)
    y = np.log(np.array([close[d] for d in days]))
    st = bsadf(y)
    sadf = {d: st[i] for i, d in enumerate(days) if np.isfinite(st[i])}
    print('BSADF', len(sadf), 'days', days[0], '~', days[-1], flush=True)

    r131 = read_ret(RAW / 'r0131_daily.csv')
    cash = read_cash(RAW / 'cash_DTB3.csv')
    dates = sorted(d for d in r131 if LO <= d <= HI and d in sadf)
    print('window', dates[0], '~', dates[-1], 'n =', len(dates), flush=True)
    ra = np.array([r131[d] for d in dates])
    base = perf(ra)
    print('R0131', round(base['cagr'] * 100, 2), round(base['mdd'] * 100, 2),
          'Calmar', round(base['calmar'], 4), flush=True)
    q = [sadf[d] for d in dates]
    print('BSADF median', round(float(np.median(q)), 3), 'p90',
          round(float(np.percentile(q, 90)), 3), 'max', round(max(q), 3), flush=True)

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for theta in THETAS:
        f = np.array([min(max((sadf[d] - theta) / RAMP, 0.0), 1.0) for d in dates])
        fl = np.concatenate([[0.0], f[:-1]])
        csh = np.array([cash.get(d, 0.0) / 100.0 / 365.0 for d in dates])
        r = (1 - fl) * ra + fl * csh
        p = perf(r)
        bd = boot_delta(r, ra, rng)
        pval = float((bd <= 0).mean())
        d1 = perf(r[:mid])['calmar'] - perf(ra[:mid])['calmar']
        d2 = perf(r[mid:])['calmar'] - perf(ra[mid:])['calmar']
        ok = dict(a=bool(p['calmar'] - base['calmar'] >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(d1 * d2 > 0), d=bool(p['mdd'] >= base['mdd']))
        rows.append(dict(theta=theta, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4),
                         delta_calmar=round(p['calmar'] - base['calmar'], 4),
                         p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(d1, 4), d2=round(d2, 4)),
                         mean_f=round(float(f.mean()), 4), full_days=int((f >= 1.0).sum()),
                         pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'theta {theta}: CAGR {p["cagr"]*100:.2f}% MDD {p["mdd"]*100:.2f}% '
              f'Calmar {p["calmar"]:.3f} d {p["calmar"]-base["calmar"]:+.3f} p {pval:.4f} '
              f'meanf {f.mean():.3f} {"pass" if all(ok.values()) else "miss"}', flush=True)

    prim = [r for r in rows if r['theta'] == PRIMARY][0]
    res = dict(experiment='C042', kind='측정, 등급 없음',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               base=dict(r0131=base), minw=MINW, ramp=RAMP, thetas=THETAS, primary=PRIMARY,
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, verdict=('채택 후보' if prim['all_pass'] else '미확정'))
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('primary theta 1.5', 'pass' if prim['all_pass'] else 'miss')


if __name__ == '__main__':
    main()
