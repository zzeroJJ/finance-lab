#!/usr/bin/env python3
"""C047 — 거래량 급증 구간 노출 축소가 같은 평균 노출을 이기는가 (측정).

사전등록: projects/coin/prereg.md §C047 (커밋 59c0fd9).
- z = (lnV - m)/s (창 W), f = clip(z,0,2)/2, w = clip(0.5-0.25*f_{t-1},0,1)
- r_book = w*r_BTC + (1-w)*cash - 5bp*|dw|
- 대조군: 평균 w 상수
- 판정: dCalmar >= 0.30, p<.10, 반쪽 부호 일치, MDD 악화 1.0%p 이내
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
LO, HI = '2017-08-17', '2026-12-03'
WS = [60, 120]
PRIMARY_W = 60
COST = 0.0005
BLOCK, BOOT, SEED = 20, 5000, 20261205
DELTA_MIN, P_MAX, MDD_GAP = 0.30, 0.10, 0.01


def read_ohlcv(path):
    out = {}
    with open(path) as fh:
        for x in csv.DictReader(fh):
            out[x['date'][:10]] = (float(x['open']), float(x['high']), float(x['low']),
                                   float(x['close']), float(x['volume']))
    return out


def read_map(path, col):
    out = {}
    with open(path) as fh:
        for x in csv.DictReader(fh):
            key = x.get('date') or x.get('observation_date')
            if not key or col not in x:
                continue
            try:
                out[key[:10]] = float(x[col])
            except ValueError:
                continue
    return out


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=float(cagr), mdd=mdd, n=int(len(r)),
                calmar=float(cagr / abs(mdd)) if mdd < 0 else float('inf'))


def cash_series(dates):
    raw = read_map(RAW / 'cash_DTB3.csv', 'DTB3')
    prior = [k for k in raw if k < dates[0]]
    last = raw[max(prior)] if prior else 0.0
    out = []
    for d in dates:
        if d in raw:
            last = raw[d]
        out.append(last / 100.0 / 365.0)
    return np.array(out)


def boot_delta(r_new, r_base, key, rng):
    n = len(r_base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for b in range(BOOT):
        starts = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s0, s0 + BLOCK) for s0 in starts])[:n]
        out[b] = perf(r_new[idx])[key] - perf(r_base[idx])[key]
    return out


def main():
    px = read_ohlcv(RAW / 'spot_btcusdt_binance_1d.csv')
    dates = sorted(d for d in px if LO <= d <= HI)
    close = np.array([px[d][3] for d in dates])
    vol = np.array([px[d][4] for d in dates])
    rb = np.zeros(len(dates))
    for i in range(1, len(dates)):
        rb[i] = math.log(close[i] / close[i - 1])
    rc = cash_series(dates)
    lv = np.log(np.maximum(vol, 1.0))

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for W in WS:
        z = np.zeros(len(dates))
        for i in range(len(dates)):
            if i < W:
                continue
            hist = lv[i - W:i]
            sd = hist.std(ddof=1)
            if sd > 0:
                z[i] = (lv[i] - hist.mean()) / sd
        f = np.clip(z, 0.0, 2.0) / 2.0
        w_sig = np.clip(0.5 - 0.25 * f, 0.0, 1.0)
        w = np.concatenate([[0.5], w_sig[:-1]])
        turn = np.abs(np.diff(np.concatenate([[0.5], w])))
        r = w * rb + (1.0 - w) * rc - COST * turn
        c = float(w.mean())
        r_base = c * rb + (1.0 - c) * rc
        p, base = perf(r), perf(r_base)
        delta = p['calmar'] - base['calmar']
        pval = float((boot_delta(r, r_base, 'calmar', rng) <= 0).mean())
        h1 = perf(r[:mid])['calmar'] - perf(r_base[:mid])['calmar']
        h2 = perf(r[mid:])['calmar'] - perf(r_base[mid:])['calmar']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(h1 * h2 > 0), d=bool((base['mdd'] - p['mdd']) <= MDD_GAP))
        rows.append(dict(W=W, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), delta_calmar=round(delta, 4),
                         p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(h1, 4), d2=round(h2, 4)),
                         mean_w=round(c, 4), min_w=round(float(w.min()), 4),
                         control=dict(cagr=round(base['cagr'], 6), mdd=round(base['mdd'], 6),
                                      calmar=round(base['calmar'], 4)),
                         turnover_y=round(float(turn.sum()) * 365.25 / len(turn), 2),
                         pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'W={W}: CAGR {p["cagr"]*100:6.2f}% MDD {p["mdd"]*100:7.2f}% Calmar {p["calmar"]:.3f} '
              f'대조 {base["cagr"]*100:6.2f}%/{base["mdd"]*100:7.2f}%/{base["calmar"]:.3f} 평균 w {c:.3f} '
              f'Δ {delta:+.3f} p {pval:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} '
              f'{"통과" if all(ok.values()) else "미달"}')

    prim = [x for x in rows if x['W'] == PRIMARY_W][0]
    res = dict(experiment='C047', kind='측정, 등급 없음', prereg='59c0fd9',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               cost_bp=5, control='평균 w 상수', cash='DTB3 일별',
               grid=WS, primary_W=PRIMARY_W,
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_gap=MDD_GAP,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, verdict=('채택 후보' if prim['all_pass'] else '미달'))
    (HERE / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정(W=60)', '통과' if prim['all_pass'] else '미달')


if __name__ == '__main__':
    main()
