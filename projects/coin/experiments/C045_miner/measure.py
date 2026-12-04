#!/usr/bin/env python3
"""C045 — 난이도 하락(채굴자 항복) 뒤에 BTC 수익이 높은가 (측정).

사전등록: projects/coin/prereg.md §C045 (커밋 cf65c7a). 정의만 쓴다.
- g_t = ln(D_t/D_{t-L}), z = (g - mu365)/sigma365, f = clip(-z,-1,1)
- w = clip(0.5+0.5f, 0, 1), 1일 지연, 남는 몫은 DTB3 현금, 비용 5bp
- 대조군: 같은 평균 노출 상수배율
- 판정: ΔCAGR >= 3.0%p, p<.10, 반쪽 부호 일치, MDD 악화 1.0%p 이내
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
HERE = Path(__file__).resolve().parent
LO, HI = '2018-01-01', '2026-11-27'
LS = [30, 60, 90]
PRIMARY_L = 60
COST = 0.0005
BLOCK, BOOT, SEED = 20, 5000, 20261205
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


def daily_fill(series, dates):
    """난이도는 4일 격자다. 날짜 격자에 앞값으로 채운다.

    창 시작 전 마지막 값을 씨앗으로 넣는다(2018-01-01 이 난이도 격자 사이에 걸린다).
    """
    prior = [k for k in series if k < dates[0]]
    last = series[max(prior)] if prior else None
    out = []
    for d in dates:
        if d in series:
            last = series[d]
        out.append(last)
    return out


def build_f(diff, dates, L):
    f = np.zeros(len(dates))
    g = {}
    for i in range(len(dates)):
        if i - L < 0 or diff[i] is None or diff[i - L] is None or diff[i] <= 0:
            continue
        g[i] = math.log(diff[i] / diff[i - L])
    for i in range(len(dates)):
        lo = max(0, i - 364)
        hist = [g[j] for j in range(lo, i + 1) if j in g]
        if i not in g or len(hist) < 180:
            continue
        mu, sd = float(np.mean(hist)), float(np.std(hist, ddof=1))
        if sd <= 0:
            continue
        f[i] = float(np.clip(-(g[i] - mu) / sd, -1.0, 1.0))
    return f


def main():
    diff_raw = {d: v for d, v in read_map(RAW / 'btc_difficulty.csv', 1).items() if v > 0}
    btc = read_map(RAW / 'spot_btcusdt_binance_1d.csv', 4)
    cash_raw = read_map(RAW / 'cash_DTB3.csv', 1)
    dates = sorted(d for d in btc if LO <= d <= HI)
    diff = daily_fill(diff_raw, dates)
    cash = daily_fill(cash_raw, dates)
    print('창', dates[0], '~', dates[-1], 'n =', len(dates),
          '난이도 빈 날', sum(1 for v in diff if v is None),
          '현금 빈 날', sum(1 for v in cash if v is None))
    if any(v is None for v in diff) or any(v is None for v in cash):
        raise SystemExit('난이도·현금 계열이 창 시작 전에 없다')

    rb = np.zeros(len(dates))
    for i in range(1, len(dates)):
        rb[i] = math.log(btc[dates[i]] / btc[dates[i - 1]])
    rc = np.array([v / 100.0 / 365.0 for v in cash])

    rng = np.random.default_rng(SEED)
    mid = len(dates) // 2
    rows = []

    def book(w_sig, rb_, rc_):
        w = np.concatenate([[0.0], w_sig[:-1]])
        turn = np.abs(np.diff(np.concatenate([[0.0], w])))
        return w * rb_ + (1.0 - w) * rc_ - COST * turn, w, turn

    def control(c, rb_, rc_):
        return c * rb_ + (1.0 - c) * rc_

    for L in LS:
        f = build_f(diff, dates, L)
        w_sig = np.clip(0.5 + 0.5 * f, 0.0, 1.0)
        r, w, turn = book(w_sig, rb, rc)
        c = float(w.mean())
        r_base = control(c, rb, rc)
        p, base = perf(r), perf(r_base)
        delta = p['cagr'] - base['cagr']
        nblk = int(math.ceil(len(rb) / BLOCK))
        bd = np.empty(BOOT)
        for b in range(BOOT):
            starts = rng.integers(0, len(rb) - BLOCK, size=nblk)
            idx = np.concatenate([np.arange(s0, s0 + BLOCK) for s0 in starts])[:len(rb)]
            bd[b] = perf(r[idx])['cagr'] - perf(r_base[idx])['cagr']
        pval = float((bd <= 0).mean())

        r2, w2, _ = book(w_sig[:mid], rb[:mid], rc[:mid])
        c2 = float(w2.mean())
        r3, w3, _ = book(w_sig[mid:], rb[mid:], rc[mid:])
        c3 = float(w3.mean())
        h1 = perf(r2)['cagr'] - perf(control(c2, rb[:mid], rc[:mid]))['cagr']
        h2 = perf(r3)['cagr'] - perf(control(c3, rb[mid:], rc[mid:]))['cagr']
        ok = dict(a=bool(delta >= DELTA_MIN), b=bool(pval < P_MAX),
                  c=bool(h1 * h2 > 0), d=bool((base['mdd'] - p['mdd']) <= MDD_GAP))
        rows.append(dict(L=L, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4),
                         delta_cagr=round(delta, 6), p_delta_le_0=round(pval, 4),
                         half=dict(d1=round(h1, 6), d2=round(h2, 6)),
                         mean_w=round(c, 4),
                         control=dict(cagr=round(base['cagr'], 6), mdd=round(base['mdd'], 6),
                                      calmar=round(base['calmar'], 4)),
                         turnover_y=round(float(turn.sum()) * 365.25 / len(turn), 2),
                         pass_=ok, all_pass=bool(all(ok.values()))))
        print(f'L={L}: CAGR {p["cagr"]*100:6.2f}% MDD {p["mdd"]*100:7.2f}% '
              f'대조 {base["cagr"]*100:6.2f}%/{base["mdd"]*100:7.2f}% 평균노출 {c:.3f} '
              f'Δ {delta*100:+6.2f}%p p {pval:.4f} 반쪽 {h1*100:+.2f}/{h2*100:+.2f} '
              f'{"통과" if all(ok.values()) else "미달"}')

    prim = [r for r in rows if r['L'] == PRIMARY_L][0]
    res = dict(experiment='C045', kind='측정, 등급 없음', prereg='cf65c7a',
               window=dict(lo=dates[0], hi=dates[-1], n=len(dates)),
               cost_bp=5, control='같은 평균 노출 상수배율',
               cash='DTB3 일별', grid=LS, primary_L=PRIMARY_L,
               gate=dict(delta_min=DELTA_MIN, p_max=P_MAX, mdd_gap=MDD_GAP,
                         boot=BOOT, block=BLOCK, seed=SEED),
               rows=rows, verdict=('채택 후보' if prim['all_pass'] else '미달'))
    (HERE / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('주 판정(L=60)', '통과' if prim['all_pass'] else '미달')


if __name__ == '__main__':
    main()
