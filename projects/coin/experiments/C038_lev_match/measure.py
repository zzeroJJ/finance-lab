#!/usr/bin/env python3
"""C038 — R0131·C020 혼합(w=0.3)을 같은 MDD까지 배율로 키운 비교 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C038 (커밋 cf7ba3a). 정의만 쓴다.
- m_t = 0.3·r_C020 + 0.7·r_R0131, 월말 목표 복원 (C035 와 같은 식)
- r_t(k) = k·m_t − (k−1)·c_t, c_t = cash_d + s/365
- k*: 1.00~2.50 (0.05 간격) 중 실현 MDD 가 R0131 단독보다 나쁘지 않은 최대 k
- 판정: (a) CAGR(k*) ≥ R0131 + 3.0%p (b) 부트스트랩 p(Δ≤0) < .10
        (c) 반쪽 두 창 ΔCAGR 부호 일치 (d) MDD(k*) ≥ −21.5%
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
C020 = HERE.parent / 'C020' / 'book_daily.csv'
OUT = HERE
LO, HI = '2020-04-24', '2026-11-20'
W = 0.3
KGRID = [round(1.00 + 0.05 * i, 2) for i in range(31)]
SPREADS = [('0bp', 0.0), ('100bp', 0.01), ('300bp', 0.03)]
BLOCK, BOOT, SEED = 20, 5000, 20261203
DELTA_MIN, P_MAX, MDD_MIN = 0.03, 0.10, -0.215


def read_series(path, col=1):
    out = {}
    with open(path) as fh:
        rd = csv.reader(fh)
        next(rd)
        for row in rd:
            if len(row) <= col or not row[0]:
                continue
            try:
                out[row[0][:10]] = float(row[col])
            except ValueError:
                continue
    return out


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    n = len(r)
    years = n / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    calmar = cagr / abs(mdd) if mdd < 0 else float('inf')
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(calmar), n=int(n),
                years=round(years, 3))


def mix(ra, rb, w, dates):
    va, vb = 1.0 - w, w
    out, prev_month = [], dates[0][:7]
    for i, d in enumerate(dates):
        before = va + vb
        va *= 1.0 + ra[i]
        vb *= 1.0 + rb[i]
        after = va + vb
        out.append(after / before - 1.0)
        nxt = dates[i + 1][:7] if i + 1 < len(dates) else None
        if nxt is not None and nxt != prev_month:
            va, vb = (1.0 - w) * after, w * after
            prev_month = nxt
    return np.array(out)


def lever(m, cash, k, s):
    c = cash + s / 365.0
    return k * m - (k - 1.0) * c


def pick_k(m, cash, s, base_mdd):
    """MDD 가 R0131 보다 나쁘지 않은 최대 k. 없으면 1.0."""
    best = 1.0
    for k in KGRID:
        p = perf(lever(m, cash, k, s))
        if p['mdd'] >= base_mdd:
            best = k
    return best


def boot_delta(r_new, r_base, rng):
    n = len(r_base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for b in range(BOOT):
        starts = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s0, s0 + BLOCK) for s0 in starts])[:n]
        out[b] = perf(r_new[idx])['cagr'] - perf(r_base[idx])['cagr']
    return out


def main():
    r131 = read_series(RAW / 'r0131_daily.csv')
    c020 = read_series(C020, 1)
    cashall = read_series(RAW / 'cash_DTB3.csv', 1)
    dates = sorted(d for d in r131 if d in c020 and LO <= d <= HI)

    # 현금(재무부 DTB3)은 영업일만 있다. export_board.py 의 B1 과 같은 방식으로
    # 창 안 날짜 격자에 맞춰 앞 값으로 채운다(주말·휴일).
    filled, last = [], None
    for d in dates:
        if d in cashall:
            last = cashall[d]
        filled.append(last)
    missing = [d for d, v in zip(dates, filled) if v is None]
    print('창', dates[0], '~', dates[-1], 'n =', len(dates),
          '현금 원자료 빈 날', len([1 for d in dates if d not in cashall]),
          '앞값 없음', len(missing))
    if missing:
        raise SystemExit('현금 계열이 창 시작 전에 없다: ' + ','.join(missing[:5]))

    ra = np.array([r131[d] for d in dates])
    rb = np.array([c020[d] for d in dates])
    cash = np.array([v / 100.0 / 365.0 for v in filled])
    base = perf(ra)
    print('R0131 단독', round(base['cagr'] * 100, 2), round(base['mdd'] * 100, 2),
          'Calmar', round(base['calmar'], 4))

    m = mix(ra, rb, W, dates)
    pm = perf(m)
    print('혼합 1배', round(pm['cagr'] * 100, 2), round(pm['mdd'] * 100, 2),
          'Calmar', round(pm['calmar'], 4))

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for name, s in SPREADS:
        k = pick_k(m, cash, s, base['mdd'])
        r = lever(m, cash, k, s)
        p = perf(r)
        delta = p['cagr'] - base['cagr']
        bd = boot_delta(r, ra, rng)
        pval = float((bd <= 0).mean())
        k1 = pick_k(mix(ra[:mid], rb[:mid], W, dates[:mid]), cash[:mid], s,
                    perf(ra[:mid])['mdd'])
        k2 = pick_k(mix(ra[mid:], rb[mid:], W, dates[mid:]), cash[mid:], s,
                    perf(ra[mid:])['mdd'])
        d1 = perf(lever(mix(ra[:mid], rb[:mid], W, dates[:mid]), cash[:mid], k1, s))['cagr'] \
            - perf(ra[:mid])['cagr']
        d2 = perf(lever(mix(ra[mid:], rb[mid:], W, dates[mid:]), cash[mid:], k2, s))['cagr'] \
            - perf(ra[mid:])['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(d1 * d2 > 0), d=bool(p['mdd'] >= MDD_MIN))
        rows.append(dict(spread=name, s=round(s, 4), k=k, borrow=round(k - 1.0, 2),
                         cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4),
                         delta_cagr=round(delta, 6), p_delta_le_0=round(pval, 4),
                         half=dict(k1=k1, k2=k2, d1=round(d1, 6), d2=round(d2, 6)),
                         pass_=ok, all_pass=bool(all(ok.values())),
                         vol=round(float(r.std(ddof=1)) * math.sqrt(365), 6)))
        print(f'{name}: k* {k:.2f}  CAGR {p["cagr"]*100:.2f}%  MDD {p["mdd"]*100:.2f}%  '
              f'Δ {delta*100:+.2f}%p  p {pval:.4f}  반쪽 {d1*100:+.2f}/{d2*100:+.2f}  '
              f'{"통과" if all(ok.values()) else "미달"}')

    primary = [r for r in rows if r['spread'] == '100bp'][0]
    res = dict(experiment='C038', kind='측정, 등급 없음', prereg='cf7ba3a',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               w=W, base=dict(r0131=base), mix_1x=pm,
               kgrid=dict(lo=KGRID[0], hi=KGRID[-1], step=0.05, n=len(KGRID)),
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_min=MDD_MIN,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, primary=primary['spread'],
               verdict=('채택 후보' if primary['all_pass'] else '접음'))
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정(100bp)', primary['spread'], '통과' if primary['all_pass'] else '미달')


if __name__ == '__main__':
    main()
