#!/usr/bin/env python3
"""C048 — 고거래량 노드가 지지·저항으로 작동하는가 (측정).

사전등록: projects/coin/prereg.md §C048 (커밋 59c0fd9).
- 직전 60일 (H+L+C)/3 를 N개 로그가격 버킷에 넣고 거래량을 쌓아 최대 버킷 중심 = HVN
- d = ln(P/HVN), w = clip(0.5-0.5*clip(d/0.05,-1,1),0,1), 1일 지연
- 대조군: 평균 w 상수
- 판정: dCAGR >= 3.0%p, p<.10, 반쪽 부호 일치, MDD 악화 1.0%p 이내
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
LO, HI = '2017-08-17', '2026-12-03'
BUCKETS = [10, 20, 40]
PRIMARY_N = 20
WIN = 60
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


def hvn_series(tp, vol, n_buckets):
    """t 일 시점 HVN(직전 WIN일). 버킷 폭은 창 안 로그가격 범위를 n_buckets 로 나눈다."""
    n = len(tp)
    out = np.full(n, np.nan)
    for i in range(WIN, n):
        seg = slice(i - WIN, i)
        lo_tp, hi_tp = tp[seg].min(), tp[seg].max()
        if hi_tp <= lo_tp:
            out[i] = tp[i - 1]
            continue
        edges = np.linspace(math.log(lo_tp), math.log(hi_tp), n_buckets + 1)
        idx = np.clip(np.digitize(np.log(tp[seg]), edges) - 1, 0, n_buckets - 1)
        acc = np.zeros(n_buckets)
        np.add.at(acc, idx, vol[seg])
        k = int(np.argmax(acc))
        out[i] = math.exp((edges[k] + edges[k + 1]) / 2.0)
    return out


def main():
    px = read_ohlcv(RAW / 'spot_btcusdt_binance_1d.csv')
    dates = sorted(d for d in px if LO <= d <= HI)
    close = np.array([px[d][3] for d in dates])
    tp = np.array([(px[d][1] + px[d][2] + px[d][3]) / 3.0 for d in dates])
    vol = np.array([px[d][4] for d in dates])
    rb = np.zeros(len(dates))
    for i in range(1, len(dates)):
        rb[i] = math.log(close[i] / close[i - 1])
    rc = cash_series(dates)

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for nb in BUCKETS:
        hvn = hvn_series(tp, vol, nb)
        d = np.zeros(len(dates))
        okmask = ~np.isnan(hvn)
        d[okmask] = np.log(close[okmask] / hvn[okmask])
        w_sig = np.where(okmask, np.clip(0.5 - 0.5 * np.clip(d / 0.05, -1.0, 1.0), 0.0, 1.0), 0.5)
        w = np.concatenate([[0.5], w_sig[:-1]])
        turn = np.abs(np.diff(np.concatenate([[0.5], w])))
        r = w * rb + (1.0 - w) * rc - COST * turn
        c = float(w.mean())
        r_base = c * rb + (1.0 - c) * rc
        p, base = perf(r), perf(r_base)
        delta = p['cagr'] - base['cagr']
        nblk = int(math.ceil(len(rb) / BLOCK))
        bd = np.empty(BOOT)
        for b in range(BOOT):
            starts = rng.integers(0, len(rb) - BLOCK, size=nblk)
            idx = np.concatenate([np.arange(s0, s0 + BLOCK) for s0 in starts])[:len(rb)]
            bd[b] = perf(r[idx])['cagr'] - perf(r_base[idx])['cagr']
        pval = float((bd <= 0).mean())
        h1 = perf(r[:mid])['cagr'] - perf(r_base[:mid])['cagr']
        h2 = perf(r[mid:])['cagr'] - perf(r_base[mid:])['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(h1 * h2 > 0), d=bool((base['mdd'] - p['mdd']) <= MDD_GAP))
        rows.append(dict(buckets=nb, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), delta_cagr=round(delta, 6),
                         p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(h1, 6), d2=round(h2, 6)),
                         mean_w=round(c, 4), warmup_days=int((~okmask).sum()),
                         control=dict(cagr=round(base['cagr'], 6), mdd=round(base['mdd'], 6)),
                         turnover_y=round(float(turn.sum()) * 365.25 / len(turn), 2),
                         pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'버킷 {nb:2d}: CAGR {p["cagr"]*100:6.2f}% MDD {p["mdd"]*100:7.2f}% '
              f'대조 {base["cagr"]*100:6.2f}%/{base["mdd"]*100:7.2f}% 평균 w {c:.3f} '
              f'Δ {delta*100:+6.2f}%p p {pval:.4f} 반쪽 {h1*100:+.2f}/{h2*100:+.2f} '
              f'{"통과" if all(ok.values()) else "미달"}')

    prim = [x for x in rows if x['buckets'] == PRIMARY_N][0]
    res = dict(experiment='C048', kind='측정, 등급 없음', prereg='59c0fd9',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               cost_bp=5, win=WIN, control='평균 w 상수', cash='DTB3 일별',
               grid=BUCKETS, primary_buckets=PRIMARY_N,
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_gap=MDD_GAP,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, verdict=('채택 후보' if prim['all_pass'] else '미달'))
    (HERE / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정(버킷 20)', '통과' if prim['all_pass'] else '미달')


if __name__ == '__main__':
    main()
