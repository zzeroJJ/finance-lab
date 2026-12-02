#!/usr/bin/env python3
"""C035 — R0131·C020 분기물 베이시스 고정 비중 혼합 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C035 (커밋 e0800a1). 정의만 쓴다.
- r_t = w·r_C020 + (1−w)·r_R0131, 월말 목표 복원
- 판정: ΔCalmar ≥ 0.30, 블록 부트스트랩 p(Δ≤0) < .10, 반쪽 부호 일치, MDD ≥ −15%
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
WEIGHTS = [0.1, 0.2, 0.3, 0.5]
BLOCK, BOOT, SEED = 20, 5000, 20261202
DELTA_MIN, P_MAX, MDD_MIN = 0.30, 0.10, -0.15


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
    """rets: 1차원 float 배열. CAGR(달력일/365.25), MDD(일별). 날짜 축은 균등 1일로 본다."""
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    n = len(r)
    years = n / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    calmar = cagr / abs(mdd) if mdd < 0 else float('inf')
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(calmar), n=int(n), years=round(years, 3))


def mix(ra, rb, w, dates):
    """월말 목표 복원. ra=R0131, rb=C020, w=rb 몫."""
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


def boot_delta(r_mix, r_base, rng):
    n = len(r_base)
    nblk = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    for b in range(BOOT):
        starts = rng.integers(0, n - BLOCK, size=nblk)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        pm = perf(r_mix[idx])
        pb = perf(r_base[idx])
        out[b] = pm['calmar'] - pb['calmar']
    return out


def main():
    r131 = read_series(RAW / 'r0131_daily.csv')
    c020 = read_series(C020, 1)
    dates = sorted(d for d in r131 if d in c020 and LO <= d <= HI)
    print('창', dates[0], '~', dates[-1], 'n =', len(dates))
    ra = np.array([r131[d] for d in dates])
    rb = np.array([c020[d] for d in dates])

    base = perf(ra)
    c020p = perf(rb)
    print('R0131 이 창', round(base['cagr'] * 100, 2), round(base['mdd'] * 100, 2),
          'Calmar', round(base['calmar'], 4))
    print('C020  이 창', round(c020p['cagr'] * 100, 2), round(c020p['mdd'] * 100, 2),
          'Calmar', round(c020p['calmar'], 4))

    pairs = np.array([ra, rb])
    ma, mb = pairs.mean(axis=1)
    cov = np.cov(pairs, ddof=1)
    corr_d = float(cov[0, 1] / math.sqrt(cov[0, 0] * cov[1, 1]))
    months = {}
    for i, d in enumerate(dates):
        months.setdefault(d[:7], []).append(i)
    mxa = [float(np.prod(1 + ra[ix]) - 1) for ix in months.values()]
    mxb = [float(np.prod(1 + rb[ix]) - 1) for ix in months.values()]
    corr_m = float(np.corrcoef(mxa, mxb)[0, 1])
    print('상관 일별', round(corr_d, 3), '월별', round(corr_m, 3))

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []
    for w in WEIGHTS:
        r = mix(ra, rb, w, dates)
        p = perf(r)
        delta = p['calmar'] - base['calmar']
        bd = boot_delta(r, ra, rng)
        pval = float((bd <= 0).mean())
        h1 = perf(mix(ra[:mid], rb[:mid], w, dates[:mid]))
        h2 = perf(mix(ra[mid:], rb[mid:], w, dates[mid:]))
        hl1 = h1['calmar'] - perf(ra[:mid])['calmar']
        hl2 = h2['calmar'] - perf(ra[mid:])['calmar']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(hl1 * hl2 > 0), d=bool(p['mdd'] >= MDD_MIN))
        rows.append(dict(w=w, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), delta_calmar=round(delta, 4),
                         p_delta_le_0=round(pval, 4),
                         half_delta=dict(h1=round(hl1, 4), h2=round(hl2, 4)),
                         pass_=ok, all_pass=bool(all(ok.values())),
                         vol=round(float(r.std(ddof=1)) * math.sqrt(365), 6)))
        print(f"w={w:.1f} CAGR {p['cagr']*100:6.2f}% MDD {p['mdd']*100:6.2f}% "
              f"Calmar {p['calmar']:5.2f} Δ {delta:+.3f} p {pval:.3f} 반쪽 {hl1:+.2f}/{hl2:+.2f} {ok}")

    hit = [r['w'] for r in rows if r['all_pass']]
    any_a = [r['w'] for r in rows if r['pass_']['a']]
    best = max(rows, key=lambda r: r['calmar'])
    res = dict(experiment='C035', kind='측정, 등급 없음', prereg='e0800a1',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               rebal='월말 목표 복원, 월중 표류',
               corr=dict(daily=round(corr_d, 4), monthly=round(corr_m, 4)),
               base=dict(r0131=dict(cagr=round(base['cagr'], 6), mdd=round(base['mdd'], 6),
                                    calmar=round(base['calmar'], 4)),
                         c020=dict(cagr=round(c020p['cagr'], 6), mdd=round(c020p['mdd'], 6),
                                   calmar=round(c020p['calmar'], 4))),
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_min=MDD_MIN,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, hit=hit, any_delta_min=any_a,
               best=dict(w=best['w'], calmar=best['calmar']),
               verdict=('채택' if hit else '접음'))
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('판정', res['verdict'], 'hit', hit, 'ΔCalmar≥0.30', any_a)


if __name__ == '__main__':
    main()
