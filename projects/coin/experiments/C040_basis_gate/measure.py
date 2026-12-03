#!/usr/bin/env python3
"""C040 — 기간구조 베이시스 문턱 게이트 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C040.
- b = (F/S - 1) * 365 / DTE (연율)
- f = clip((b - theta) / 0.02, 0, 1), 주간 재산정, 1일 지연, 만기 롤 (C021 과 같은 시점 규칙)
- 비교 대상: C021 의 상시 가동 f = clip(b/0.10, 0, 1)
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
QD = ROOT / 'data' / 'raw' / 'binance_quarterly'
OUT = Path(__file__).resolve().parent
FEE, ANN = 0.0005, 365.0
RAMPS = [0.02]
THETAS = [0.06, 0.08, 0.10]
PRIMARY = 0.08
BLOCK, BOOT, SEED = 20, 5000, 20261203
DELTA_MIN, P_MAX, MDD_SLACK = 0.02, 0.10, 0.01


def load():
    spot = pd.read_csv(ROOT / 'data' / 'raw' / 'btcusdt_binance_1d.csv',
                       parse_dates=['date']).set_index('date')['close'].astype(float)
    spot = spot[~spot.index.duplicated()].sort_index()
    con = pd.read_csv(QD / '_contracts.csv')
    frames = {}
    for r in con.itertuples():
        d = pd.read_csv(QD / f'{r.name}.csv', parse_dates=['date'])
        frames[r.name] = (d.set_index('date')['close'].astype(float), pd.Timestamp(r.expiry))
    return spot, frames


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
        S, F = float(spot.loc[t]), float(frames[name][0].loc[t])
        roll = 0 if cur in (None, name) else 1
        cur = name
        rows.append((t, S, F, T, name, roll))
    d = pd.DataFrame(rows, columns=['date', 'S', 'F', 'dte', 'name', 'roll']).set_index('date')
    d['Fret'] = d.groupby('name')['F'].pct_change()
    d.loc[d.roll == 1, 'Fret'] = np.nan
    d['Sret'] = d['S'].pct_change()
    d['basis'] = (d.F / d.S - 1) * 365.0 / d['dte']
    return d


def weights(d, w):
    weekly = w[w.index.dayofweek == 6]
    return weekly.reindex(d.index).ffill().shift(1).fillna(0.0)


def book(d, f):
    dw = f.diff().abs().fillna(f.abs())
    cost = FEE * dw + FEE * (dw + 2 * f * d.roll)
    gross = f.shift(1).fillna(0.0) * (d.Sret - d.Fret.fillna(0.0))
    return (gross - cost).fillna(0.0)


def perf(r):
    r = r.dropna()
    eq = (1 + r).cumprod()
    yrs = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / yrs) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, n=int(len(r)), years=round(yrs, 3),
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'))


def boot_delta(ra, rb, rng):
    n = len(ra)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for i in range(BOOT):
        st = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = perf(pd.Series(np.asarray(ra)[idx]))['cagr'] - perf(pd.Series(np.asarray(rb)[idx]))['cagr']
    return out


def main():
    spot, frames = load()
    d = panel(spot, frames)
    base_f = weights(d, (d.basis / 0.10).clip(0.0, 1.0))
    base_r = book(d, base_f)
    base = perf(base_r)
    print('창', base_r.index[0].date(), '~', base_r.index[-1].date(), 'n =', base['n'])
    print('상시 가동 C021  CAGR', round(base['cagr'] * 100, 2), ' MDD', round(base['mdd'] * 100, 2),
          'Calmar', round(base['calmar'], 4))

    rng = np.random.default_rng(SEED)
    mid = len(base_r) // 2
    rows = []
    for theta in THETAS:
        w = ((d.basis - theta) / RAMPS[0]).clip(0.0, 1.0)
        f = weights(d, w)
        r = book(d, f)
        p = perf(r)
        delta = p['cagr'] - base['cagr']
        bd = boot_delta(r.values, base_r.values, rng)
        pval = float((bd <= 0).mean())
        d1 = perf(book(d.iloc[:mid], weights(d.iloc[:mid], w.iloc[:mid])))['cagr'] \
            - perf(book(d.iloc[:mid], base_f.iloc[:mid]))['cagr']
        d2 = perf(book(d.iloc[mid:], weights(d.iloc[mid:], w.iloc[mid:])))['cagr'] \
            - perf(book(d.iloc[mid:], base_f.iloc[mid:]))['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(d1 * d2 > 0), d=bool(p['mdd'] >= base['mdd'] - MDD_SLACK))
        rows.append(dict(theta=theta, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), delta_cagr=round(delta, 6),
                         p_delta_le_0=round(pval, 4), half=dict(d1=round(d1, 6), d2=round(d2, 6)),
                         on_days=int((f > 0).sum()), pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'theta {theta:.2f}: CAGR {p["cagr"]*100:.2f}%  MDD {p["mdd"]*100:.2f}%  '
              f'Δ {delta*100:+.2f}%p  p {pval:.4f}  반쪽 {d1*100:+.2f}/{d2*100:+.2f}  '
              f'노출일 {int((f>0).sum())}  {"통과" if all(ok.values()) else "미달"}')

    prim = [r for r in rows if r['theta'] == PRIMARY][0]
    res = dict(experiment='C040', kind='측정, 등급 없음',
               window=dict(lo=str(base_r.index[0].date()), hi=str(base_r.index[-1].date()), n=base['n']),
               base=dict(always_on=base), theta_grid=THETAS, ramp=RAMPS[0],
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_slack=MDD_SLACK,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, primary=PRIMARY,
               verdict=('채택 후보' if prim['all_pass'] else '미확정'))
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정 theta 0.08', '통과' if prim['all_pass'] else '미달')


if __name__ == '__main__':
    main()
