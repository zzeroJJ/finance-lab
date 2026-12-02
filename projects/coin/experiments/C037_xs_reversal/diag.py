#!/usr/bin/env python3
"""C037 진단 — 책이 파산한 날의 원인(실제 급등인지 자료 이상인지)."""
import datetime
import json
from pathlib import Path

import numpy as np

import measure as M

OUT = Path(__file__).resolve().parent


def main():
    dates, syms, close, dvol = M.load_panel()
    n, m = close.shape
    ret1 = np.full((n, m), np.nan)
    ret1[1:] = close[1:] / close[:-1] - 1.0
    ret5 = np.full((n, m), np.nan)
    ret5[5:] = close[5:] / close[:-5] - 1.0
    liq = np.full((n, m), np.nan)
    for i in range(M.LIQ_WIN, n):
        with np.errstate(invalid='ignore'):
            liq[i] = np.nanmean(dvol[i - M.LIQ_WIN + 1:i + 1], axis=0)

    for K in (30, 50):
        w_prev = np.zeros(m)
        days = []
        for i in range(max(M.LIQ_WIN + M.LOOKBACK, 0) + 1, n):
            d = dates[i]
            if datetime.date.fromisoformat(d).weekday() == 6:
                cand = np.where(~np.isnan(ret5[i]) & ~np.isnan(liq[i]) & (close[i] > 0))[0]
                if len(cand) >= K:
                    pick = cand[np.argsort(-liq[i, cand])[:K]]
                    x = ret5[i, pick]
                    sd = x.std(ddof=0)
                    if sd > 0:
                        z = (x - x.mean()) / sd
                        f = np.clip(-z, -3, 3)
                        tot = np.abs(f).sum()
                        if tot > 0:
                            w_new = np.zeros(m)
                            w_new[pick] = f / tot
                            w_prev = w_new
            contrib = np.where(np.isnan(w_prev * ret1[i]), 0.0, w_prev * ret1[i])
            days.append((d, float(contrib.sum()), contrib, i))
        days_sorted = sorted(days, key=lambda x: x[1])[:5]
        print(f'=== K={K} 최악 5일')
        for d, tot, contrib, i in days_sorted:
            j = int(np.argmin(contrib))
            print(f'  {d} 합 {tot*100:+.1f}%  최대기여 {syms[j]} {contrib[j]*100:+.1f}% '
                  f'w {w_prev[j]:+.3f} r1 {ret1[i, j]*100:+.1f}%')
        # 하루 수익이 -50% 미만인 날 수
        bad = [(d, tot) for d, tot, _, _ in days if tot < -0.5]
        print(f'  -50% 미만 날 {len(bad)}일', [(d, round(t * 100, 1)) for d, t in bad[:5]])
        # 단일일 3배 이상 급등 종목 수
        jumps = np.where(ret1 > 2.0)
        print(f'  하루 +200% 초과 관측 {len(jumps[0])}건, 종목 {len(set(jumps[1]))}개')
    res = dict(note='C037 진단', worst_days_per_K='stdout 참조')
    (OUT / 'diag.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == '__main__':
    main()
