#!/usr/bin/env python3
"""C039 — 코인마진·USDⓈ마진 무기한 펀딩 스프레드 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C039. 정의만 쓴다.
- f_t = 최근 L일 (funding_usdt - funding_coinm) 평균, 8시간 펀딩 3회를 하루로 합산
- w_t = 0.5 * sign(f_{t-1})   (+: 코인마진 롱 / USDT 숏)
- 수익 = w_t * (spread_t) + w_t * (r_coinm_t - r_usdt_t) - 비용
- 비용: 부호가 바뀔 때만 8bp (두 다리 왕복)
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
COINM = RAW / 'binance_coinm'
CASH = RAW / 'cash_DTB3.csv'
HERE = Path(__file__).resolve().parent
OUT = HERE
LO, HI = '2020-08-12', '2026-11-30'
LOOKBACKS = [1, 3, 7]
PRIMARY = 3
COST_FLIP = 0.0008
BLOCK, BOOT, SEED = 20, 5000, 20261203
DELTA_MIN, P_MAX, MDD_MIN = 0.02, 0.10, -0.05


def read_kline(path):
    out = {}
    with open(path) as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            d = __import__('time').strftime('%Y-%m-%d', __import__('time').gmtime(int(r['open_time']) / 1000))
            out[d] = float(r['close'])
    return out


def read_funding(path):
    daily = defaultdict(float)
    with open(path) as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            d = __import__('time').strftime('%Y-%m-%d', __import__('time').gmtime(int(r['funding_time']) / 1000))
            daily[d] += float(r['rate'])
    return dict(daily)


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


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=float(cagr), mdd=mdd, n=int(len(r)),
                calmar=float(cagr / abs(mdd)) if mdd < 0 else float('inf'),
                years=round(years, 3))


def run(dates, px_c, px_u, fc, fu, cash_d, L):
    spreads, rc, ru = [], [], []
    for d in dates:
        spreads.append(fu.get(d, 0.0) - fc.get(d, 0.0))
    for i in range(1, len(dates)):
        rc.append(px_c[dates[i]] / px_c[dates[i - 1]] - 1.0)
        ru.append(px_u[dates[i]] / px_u[dates[i - 1]] - 1.0)
    rets, side_prev, flips = [], 0.0, 0
    for i in range(len(rc)):
        idx = i + 1
        win = spreads[max(0, idx - L):idx]
        f = float(np.mean(win))
        side = 1.0 if f > 0 else (-1.0 if f < 0 else 0.0)
        w = 0.5 * side
        cost = COST_FLIP if side != side_prev else 0.0
        flips += int(side != side_prev)
        side_prev = side
        rets.append(w * spreads[idx] + w * (rc[i] - ru[i]) - cost)
    days = dates[1:]
    cash = np.array([cash_d.get(d, np.nan) / 100.0 / 365.0 for d in days])
    return np.array(rets), cash, flips


def boot_delta(r, base, rng):
    n = len(base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for b in range(BOOT):
        starts = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        out[b] = perf(r[idx])['cagr'] - perf(base[idx])['cagr']
    return out


def main():
    px_c = read_kline(COINM / 'btcusd_perp_1d.csv')
    px_u = read_kline(COINM / 'btcusdt_perp_1d.csv')
    fc = read_funding(COINM / 'btcusd_perp_funding.csv')
    fu = read_funding(COINM / 'btcusdt_perp_funding.csv')
    cash_d = read_cash(CASH)
    dates = sorted(d for d in px_c if d in px_u and LO <= d <= HI)
    print('창', dates[0], '~', dates[-1], 'n =', len(dates) - 1)

    cash_all = np.array([cash_d.get(d, np.nan) / 100.0 / 365.0 for d in dates])
    missing = int(np.isnan(cash_all).sum())
    base = perf(np.nan_to_num(cash_all))
    print('현금 이 창', round(base['cagr'] * 100, 2), '빈 날', missing)

    rng = np.random.default_rng(SEED)
    mid = (len(dates) - 1) // 2
    rows = []
    for L in LOOKBACKS:
        r, cash, flips = run(dates, px_c, px_u, fc, fu, cash_d, L)
        p = perf(r)
        delta = p['cagr'] - base['cagr']
        bd = boot_delta(r, np.nan_to_num(cash_all[1:] if len(cash_all) > len(r) else cash_all), rng)
        pval = float((bd <= 0).mean())
        r1, c1, _ = run(dates[:mid + 1], px_c, px_u, fc, fu, cash_d, L)
        r2, c2, _ = run(dates[mid:], px_c, px_u, fc, fu, cash_d, L)
        d1 = perf(r1)['cagr'] - perf(np.nan_to_num(c1))['cagr']
        d2 = perf(r2)['cagr'] - perf(np.nan_to_num(c2))['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(d1 * d2 > 0), d=bool(p['mdd'] >= MDD_MIN))
        rows.append(dict(L=L, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4) if math.isfinite(p['calmar']) else None,
                         delta_cagr=round(delta, 6), p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(d1, 6), d2=round(d2, 6)),
                         flips=flips, pass_=ok, all_pass=bool(all(ok.values())),
                         vol=round(float(np.std(r, ddof=1)) * math.sqrt(365), 6)))
        print(f'L={L}: CAGR {p["cagr"]*100:.2f}%  MDD {p["mdd"]*100:.2f}%  Δ {delta*100:+.2f}%p  '
              f'p {pval:.4f}  반쪽 {d1*100:+.2f}/{d2*100:+.2f}  전환 {flips}  '
              f'{"통과" if all(ok.values()) else "미달"}')

    spread_all = [fu.get(d, 0.0) - fc.get(d, 0.0) for d in dates]
    prim = [r for r in rows if r['L'] == PRIMARY][0]
    res = dict(experiment='C039', kind='측정, 등급 없음', prereg='TBD',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates) - 1),
               cash=dict(cagr=round(base['cagr'], 6)),
               spread=dict(daily_mean=round(float(np.mean(spread_all)), 8),
                           daily_sd=round(float(np.std(spread_all, ddof=1)), 8),
                           annual_mean=round(float(np.mean(spread_all)) * 365.25, 6),
                           pos_days=int(sum(1 for s in spread_all if s > 0))),
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_min=MDD_MIN,
                         boot=BOOT, block=BLOCK, seed=SEED, cost_flip=COST_FLIP),
               rows=rows, primary=PRIMARY,
               verdict=('채택 후보' if prim['all_pass'] else '미확정'))
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정 L=3', '통과' if prim['all_pass'] else '미달',
          '연율 스프레드 평균', round(float(np.mean(spread_all)) * 365.25 * 100, 2), '%')


if __name__ == '__main__':
    main()
