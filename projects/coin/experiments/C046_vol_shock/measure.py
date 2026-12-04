#!/usr/bin/env python3
"""C046 — 거래량 급증일의 방향이 1~5일 이어지는가 (측정).

사전등록: projects/coin/prereg.md §C046 (커밋 59c0fd9).
- z = (lnV - m60)/s60, s = clip(z-1,0,2)/2, d = sign(r)
- p_t = 0.5 * mean(s_i*d_i, i = t-H..t-1)  (t-1 까지 정보로 t 일 포지션)
- r_book = p_t*r_BTC + (1-|p_t|)*cash - 5bp*|p_t - p_{t-1}|
- 대조군: c = mean(p) 상수
- 판정: ΔCAGR >= 3.0%p, p<.10, 반쪽 부호 일치, MDD 악화 1.0%p 이내
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
LO, HI = '2017-08-17', '2026-12-03'
HS = [1, 3, 5]
PRIMARY_H = 5
COST = 0.0005
BLOCK, BOOT, SEED = 20, 5000, 20261205
DELTA_MIN, P_MAX, MDD_GAP = 0.03, 0.10, 0.01


def read_ohlcv(path):
    out = {}
    with open(path) as fh:
        for x in csv.DictReader(fh):
            out[x['date'][:10]] = (float(x['open']), float(x['high']), float(x['low']),
                                   float(x['close']), float(x['volume']))
    return out


def read_map(path, col):
    """date 또는 observation_date 를 키로, col 열을 float 로."""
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
    out, last = [], None
    prior = [k for k in raw if k < dates[0]]
    if prior:
        last = raw[max(prior)]
    for d in dates:
        if d in raw:
            last = raw[d]
        out.append((last if last is not None else 0.0) / 100.0 / 365.0)
    return np.array(out)


def boot(r_new, r_base, rng):
    n = len(r_base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for b in range(BOOT):
        starts = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s0, s0 + BLOCK) for s0 in starts])[:n]
        out[b] = perf(r_new[idx])['cagr'] - perf(r_base[idx])['cagr']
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

    z = np.zeros(len(dates))
    for i in range(len(dates)):
        if i < 60:
            continue
        hist = lv[i - 60:i]
        sd = hist.std(ddof=1)
        if sd > 0:
            z[i] = (lv[i] - hist.mean()) / sd
    shock = np.clip(z - 1.0, 0.0, 2.0) / 2.0
    direction = np.sign(rb)

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for H in HS:
        p = np.zeros(len(dates))
        for t in range(H, len(dates)):
            p[t] = 0.5 * float(np.mean(shock[t - H:t] * direction[t - H:t]))
        turn = np.abs(np.diff(np.concatenate([[0.0], p])))
        r = p * rb + (1.0 - np.abs(p)) * rc - COST * turn
        c = float(p.mean())
        r_base = c * rb + (1.0 - abs(c)) * rc
        pb, base = perf(r), perf(r_base)
        delta = pb['cagr'] - base['cagr']
        pval = float((boot(r, r_base, rng) <= 0).mean())
        h1 = perf(r[:mid])['cagr'] - perf(r_base[:mid])['cagr']
        h2 = perf(r[mid:])['cagr'] - perf(r_base[mid:])['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(h1 * h2 > 0), d=bool((base['mdd'] - pb['mdd']) <= MDD_GAP))
        rows.append(dict(H=H, cagr=round(pb['cagr'], 6), mdd=round(pb['mdd'], 6),
                         calmar=round(pb['calmar'], 4), delta_cagr=round(delta, 6),
                         p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(h1, 6), d2=round(h2, 6)),
                         mean_pos=round(c, 4), abs_mean=round(float(np.abs(p).mean()), 4),
                         control=dict(cagr=round(base['cagr'], 6), mdd=round(base['mdd'], 6)),
                         turnover_y=round(float(turn.sum()) * 365.25 / len(turn), 2),
                         pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'H={H}: CAGR {pb["cagr"]*100:6.2f}% MDD {pb["mdd"]*100:7.2f}% '
              f'대조 {base["cagr"]*100:6.2f}%/{base["mdd"]*100:7.2f}% 평균 p {c:+.3f} '
              f'Δ {delta*100:+6.2f}%p p {pval:.4f} 반쪽 {h1*100:+.2f}/{h2*100:+.2f} '
              f'{"통과" if all(ok.values()) else "미달"}')

    prim = [x for x in rows if x['H'] == PRIMARY_H][0]
    res = dict(experiment='C046', kind='측정, 등급 없음', prereg='59c0fd9',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               cost_bp=5, control='평균 p 상수', cash='DTB3 일별',
               grid=HS, primary_H=PRIMARY_H,
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_gap=MDD_GAP,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, verdict=('채택 후보' if prim['all_pass'] else '미달'))
    (HERE / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정(H=5)', '통과' if prim['all_pass'] else '미달')


if __name__ == '__main__':
    main()
