#!/usr/bin/env python3
"""C044 — 스테이블코인 공급 증가율이 BTC 다음 구간 수익을 예고하는가 (측정).

사전등록: projects/coin/prereg.md §C044 (커밋 6444d8e). 정의만 쓴다.
- g_t = ln(S_t / S_{t-L}), S = USDT+USDC 일별 총유통
- z = (g - mu_365) / sigma_365, f = clip(z,-1,1), w = clip(0.5+0.5f,0,1)
- r_t = w_{t-1} r_BTC,t - 5bp |w_t - w_{t-1}|, 대조군 0.5 r_BTC
- 판정: dCAGR >= 3.0%p, p(<=0) < .10, 반쪽 부호 일치, MDD 차 1.0%p 이내
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
LO, HI = '2018-09-11', '2026-12-03'
LS = [7, 14, 30]
PRIMARY_L = 14
COST = 0.0005
BLOCK, BOOT, SEED = 20, 5000, 20261204
DELTA_MIN, P_MAX, MDD_GAP = 0.03, 0.10, 0.01


def read_map(path, col, key=0):
    out = {}
    with open(path) as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) > col and row[key]:
                try:
                    out[row[key][:10]] = float(row[col])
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


def build_signal(sup, btc_close, dates, L):
    """f, w 를 만든다. w_t 는 t+1 수익에 걸리므로 호출부에서 shift 한다."""
    g = {}
    for i, d in enumerate(dates):
        if i - L < 0:
            continue
        g[i] = math.log(sup[d] / sup[dates[i - L]])
    f = np.zeros(len(dates))
    for i in range(len(dates)):
        lo = max(0, i - 364)
        hist = [g[j] for j in range(lo, i + 1) if j in g]
        if i not in g or len(hist) < 180:
            continue
        mu = float(np.mean(hist))
        sd = float(np.std(hist, ddof=1))
        if sd <= 0:
            continue
        z = (g[i] - mu) / sd
        f[i] = float(np.clip(z, -1.0, 1.0))
    return f


def book(w_sig, rb):
    """w_sig[t] 를 t+1 수익에 건다. 첫날은 노출 0."""
    n = len(rb)
    w = np.concatenate([[0.0], w_sig[:-1]])
    turn = np.abs(np.diff(np.concatenate([[0.0], w])))
    return w * rb - COST * turn, w, turn


def boot_delta(r_new, r_base, rng):
    n = len(r_base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for b in range(BOOT):
        starts = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        out[b] = perf(r_new[idx])['cagr'] - perf(r_base[idx])['cagr']
    return out


def main():
    su = read_map(RAW / 'stablecoin_supply_usdt_1d.csv', 1)
    sc = read_map(RAW / 'stablecoin_supply_usdc_1d.csv', 1)
    btc = read_map(RAW / 'spot_btcusdt_binance_1d.csv', 4)  # close
    sup = {d: su[d] + sc[d] for d in su if d in sc}
    dates = sorted(d for d in sup if d in btc and LO <= d <= HI)
    print('창', dates[0], '~', dates[-1], 'n =', len(dates))
    rb = np.array([math.log(btc[dates[i]] / btc[dates[i - 1]]) if i else 0.0
                   for i in range(len(dates))])
    rb[0] = 0.0
    r_base = 0.5 * rb
    base = perf(r_base)
    print('대조군 상수 0.5', round(base['cagr'] * 100, 2), round(base['mdd'] * 100, 2))
    s0, s1 = sup[dates[0]] / 1e9, sup[dates[-1]] / 1e9
    print('공급', round(s0, 1), 'B ->', round(s1, 1), 'B')

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for L in LS:
        f = build_signal(sup, btc, dates, L)
        w_sig = np.clip(0.5 + 0.5 * f, 0.0, 1.0)
        r, w, turn = book(w_sig, rb)
        p = perf(r)
        delta = p['cagr'] - base['cagr']
        bd = boot_delta(r, r_base, rng)
        pval = float((bd <= 0).mean())
        h1 = perf(r[:mid])['cagr'] - perf(r_base[:mid])['cagr']
        h2 = perf(r[mid:])['cagr'] - perf(r_base[mid:])['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(h1 * h2 > 0),
                  d=bool((base['mdd'] - p['mdd']) <= MDD_GAP))
        rows.append(dict(L=L, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), delta_cagr=round(delta, 6),
                         p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(h1, 6), d2=round(h2, 6)),
                         mean_w=round(float(w.mean()), 4),
                         turnover_y=round(float(turn.sum()) * 365.25 / len(turn), 2),
                         pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'L={L}: CAGR {p["cagr"]*100:6.2f}% MDD {p["mdd"]*100:7.2f}% '
              f'Δ {delta*100:+6.2f}%p p {pval:.4f} 반쪽 {h1*100:+.2f}/{h2*100:+.2f} '
              f'평균노출 {w.mean():.3f} 회전 {turn.sum()*365.25/len(turn):.1f} '
              f'{"통과" if all(ok.values()) else "미달"}')

    # 디페그 진단
    diag = {}
    try:
        usdc = read_map(RAW / 'spot_usdcusdt_binance_1d.csv', 2)  # low
        lows = [(d, v) for d, v in usdc.items() if LO <= d <= HI]
        lows.sort(key=lambda x: x[1])
        diag['usdc_usdt_low5'] = [dict(date=d, low=v) for d, v in lows[:5]]
    except FileNotFoundError:
        pass
    try:
        ut = read_map(RAW / 'spot_usdtusd_coinbase_1d.csv', 2)
        lows = [(d, v) for d, v in ut.items() if LO <= d <= HI]
        lows.sort(key=lambda x: x[1])
        diag['usdt_usd_low5'] = [dict(date=d, low=v) for d, v in lows[:5]]
        diag['usdt_usd_span'] = [min(ut), max(ut), len(ut)]
    except FileNotFoundError:
        pass

    prim = [r for r in rows if r['L'] == PRIMARY_L][0]
    res = dict(experiment='C044', kind='측정, 등급 없음', prereg='6444d8e',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               cost_bp=5, control='상수 0.5 노출',
               supply_gb=dict(first=round(s0, 2), last=round(s1, 2)),
               base=base, rows=rows, diag=diag, primary_L=PRIMARY_L,
               verdict=('채택 후보' if prim['all_pass'] else '미달'))
    (HERE / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정(L=14)', '통과' if prim['all_pass'] else '미달')
    print('디페그 진단', json.dumps(diag, ensure_ascii=False)[:300])


if __name__ == '__main__':
    main()
