#!/usr/bin/env python3
"""C043 — BTC 시계열 모멘텀의 신호 속도 (측정, 등급 없음).

- s_t = k일 누적 로그수익, sigma_t = 같은 창 일별 로그수익 표준편차
- f_t = clip(s_t / (2 * sigma_t * sqrt(k)), 0, 1)   (연속값, 롱 온리)
- 책 수익 = f_{t-1} * r_t
- 비교: k = 14(빠름) 대 91(느림, 약 13주)
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
OUT = Path(__file__).resolve().parent
LO, HI = '2017-09-01', '2026-11-30'
KS = [14, 28, 91]
FAST, SLOW = 14, 91
BLOCK, BOOT, SEED = 20, 5000, 20261203
DELTA_MIN, P_MAX = 0.30, 0.10


def read_close(path):
    out = {}
    with open(path) as fh:
        rd = csv.DictReader(fh)
        for r in rd:
            out[r['date'][:10]] = float(r['close'])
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


def book(px, k):
    lp = np.log(px)
    r = np.diff(lp)
    n = len(px)
    f = np.full(n, np.nan)
    for i in range(k, n):
        s = lp[i] - lp[i - k]
        sig = float(np.std(r[i - k:i], ddof=1))
        denom = 2.0 * sig * math.sqrt(k)
        f[i] = 0.0 if denom <= 0 else min(max(s / denom, 0.0), 1.0)
    fl = np.concatenate([[np.nan], f[:-1]])
    rr = np.concatenate([[np.nan], r])
    return rr, fl


def boot_delta(ra, rb, rng):
    n = len(ra)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for i in range(BOOT):
        st = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = perf(ra[idx])['calmar'] - perf(rb[idx])['calmar']
    return out


def main():
    close = read_close(RAW / 'spot_btcusdt_binance_1d.csv')
    days = sorted(d for d in close if LO <= d <= HI)
    px = np.array([close[d] for d in days])
    print('window', days[0], '~', days[-1], 'n =', len(days), flush=True)

    books = {}
    for k in KS:
        rr, fl = book(px, k)
        mask = ~np.isnan(fl)
        net = fl[mask] * rr[mask]
        books[k] = (net, perf(net))
        b = books[k][1]
        print(f'k={k}: CAGR {b["cagr"]*100:.2f}% MDD {b["mdd"]*100:.2f}% Calmar {b["calmar"]:.3f}'
              f' n={b["n"]}', flush=True)

    ra = books[SLOW][0]
    rb = books[FAST][0]
    n = min(len(ra), len(rb))
    rng = np.random.default_rng(SEED)
    bd = boot_delta(ra[-n:], rb[-n:], rng)
    pval = float((bd <= 0).mean())
    slow, fast = perf(ra[-n:]), perf(rb[-n:])
    delta = slow['calmar'] - fast['calmar']
    mid = n // 2
    d1 = perf(ra[-n:][:mid])['calmar'] - perf(rb[-n:][:mid])['calmar']
    d2 = perf(ra[-n:][mid:])['calmar'] - perf(rb[-n:][mid:])['calmar']
    ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX), c=bool(d1 * d2 > 0))
    print(f'slow(91) - fast(14): d {delta:+.3f} p {pval:.4f} halves {d1:+.3f}/{d2:+.3f} '
          f'{"pass" if all(ok.values()) else "miss"}', flush=True)

    res = dict(experiment='C043', kind='측정, 등급 없음',
               window=dict(lo=days[0], hi=days[-1], n=n), ks=KS, fast=FAST, slow=SLOW,
               rows=[dict(k=k, **{x: (round(v, 6) if isinstance(v, float) else v)
                                  for x, v in books[k][1].items()}) for k in KS],
               compare=dict(delta_calmar=round(delta, 4), p_delta_le_0=round(pval, 4),
                            half=dict(d1=round(d1, 4), d2=round(d2, 4)), pass_=ok,
                            all_pass=bool(all(ok.values()))),
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, boot=BOOT, block=BLOCK, seed=SEED),
               verdict=('채택 후보' if all(ok.values()) else '미확정'))
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('primary slow-vs-fast', 'pass' if all(ok.values()) else 'miss')


if __name__ == '__main__':
    main()
