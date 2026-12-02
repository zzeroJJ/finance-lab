#!/usr/bin/env python3
"""C037 — 크로스섹션 5일 반전(유동성 상위 유니버스)이 비용 후 남는가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C037 (커밋 9fdf5e8).
f_i = −clip(z_i, ±3), z_i = 5일 수익률의 횡단면 z, w = f/Σ|f|, 일요일 리밸런스, 5bp·Σ|Δw|
"""
import csv
import datetime
import glob
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
OUT = Path(__file__).resolve().parent
KS = [30, 50]
LOOKBACK = 5
LIQ_WIN = 20
MIN_HIST = 30
COST = 5e-4
HAC_LAG = 20
CAGR_MIN, CALMAR_MIN, T_MIN = 0.10, 1.0, 2.0


def day(ms):
    return (datetime.datetime(1970, 1, 1) + datetime.timedelta(milliseconds=int(ms))).date()


def load_panel():
    files = sorted(glob.glob(str(RAW / 'um/kl/*.csv')))
    syms, data = [], []
    date_index = {}
    rows = []
    for p in files:
        sym = Path(p).stem
        d, c, q = [], [], []
        with open(p) as f:
            f.readline()
            for line in f:
                parts = line.rstrip('\n').split(',')
                if len(parts) < 8 or not parts[0].isdigit():
                    continue
                d.append(day(parts[0]).isoformat())
                c.append(float(parts[4]))
                q.append(float(parts[7]))
        if len(d) < MIN_HIST:
            continue
        syms.append(sym)
        rows.append((d, c, q))
        for x in d:
            date_index[x] = 1
    dates = sorted(date_index)
    pos = {x: i for i, x in enumerate(dates)}
    n, m = len(dates), len(syms)
    close = np.full((n, m), np.nan)
    dvol = np.full((n, m), np.nan)
    for j, (d, c, q) in enumerate(rows):
        ix = np.array([pos[x] for x in d])
        close[ix, j] = c
        dvol[ix, j] = q
    return dates, syms, close, dvol


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd < 0 else float('inf'),
                n=int(len(r)), years=round(years, 3))


def hac_t_mean(x, lag=HAC_LAG):
    x = np.asarray(x, dtype=float)
    n = len(x)
    mu = x.mean()
    d = x - mu
    s = d @ d
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        s += 2 * w * (d[l:] @ d[:-l])
    se = math.sqrt(s / n) / math.sqrt(n)
    return float(mu), float(mu / se)


def run(dates, close, dvol, K, lo_idx=0):
    n, m = close.shape
    ret1 = np.full((n, m), np.nan)
    ret1[1:] = close[1:] / close[:-1] - 1.0
    ret5 = np.full((n, m), np.nan)
    ret5[LOOKBACK:] = close[LOOKBACK:] / close[:-LOOKBACK] - 1.0
    liq = np.full((n, m), np.nan)
    for i in range(LIQ_WIN, n):
        liq[i] = np.nanmean(dvol[i - LIQ_WIN + 1:i + 1], axis=0)

    w_prev = np.zeros(m)
    out_r, out_d = [], []
    for i in range(max(LIQ_WIN + LOOKBACK, lo_idx) + 1, n):
        d = dates[i]
        weekday = datetime.date.fromisoformat(d).weekday()
        if weekday != 6:           # 일요일만 리밸런스
            port = float(np.nansum(w_prev * ret1[i]))
            out_r.append(port - (COST * np.abs(w_prev).sum() if False else 0.0))
            out_d.append(d)
            continue
        cand = np.where(~np.isnan(ret5[i]) & ~np.isnan(liq[i]) & (close[i] > 0))[0]
        if len(cand) < K:
            out_r.append(float(np.nansum(w_prev * ret1[i])))
            out_d.append(d)
            continue
        pick = cand[np.argsort(-liq[i, cand])[:K]]
        x = ret5[i, pick]
        sd = x.std(ddof=0)
        if sd <= 0:
            continue
        z = (x - x.mean()) / sd
        f = np.clip(-z, -3, 3)
        tot = np.abs(f).sum()
        if tot <= 0:
            continue
        w_new = np.zeros(m)
        w_new[pick] = f / tot
        turn = float(np.abs(w_new - w_prev).sum())
        port = float(np.nansum(w_prev * ret1[i])) - COST * turn
        out_r.append(port)
        out_d.append(d)
        w_prev = w_new
    return np.array(out_r), out_d


def main():
    dates, syms, close, dvol = load_panel()
    ok = [i for i in range(len(dates)) if not np.all(np.isnan(close[i]))]
    print('패널', len(syms), '종목', len(dates), '일', dates[0], '~', dates[-1])
    res = dict(experiment='C037', kind='측정, 등급 없음', prereg='9fdf5e8',
               panel=dict(symbols=len(syms), days=len(dates), lo=dates[0], hi=dates[-1]),
               params=dict(lookback=LOOKBACK, liq_win=LIQ_WIN, cost=COST, hac=HAC_LAG), ks={})
    for K in KS:
        r, d = run(dates, close, dvol, K)
        p = perf(r)
        mu, t = hac_t_mean(r)
        mid = len(r) // 2
        mu1 = float(r[:mid].mean()); mu2 = float(r[mid:].mean())
        a = bool(p['cagr'] >= CAGR_MIN and p['calmar'] >= CALMAR_MIN)
        b = bool(mu > 0 and t >= T_MIN)
        c = bool(mu1 * mu2 > 0)
        res['ks'][str(K)] = dict(cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                                 calmar=round(p['calmar'], 4), n=p['n'],
                                 mean_daily=round(mu * 1e4, 4), hac_t=round(t, 4),
                                 halves=dict(mu1_bp=round(mu1 * 1e4, 4), mu2_bp=round(mu2 * 1e4, 4),
                                             same_sign=c),
                                 pass_=dict(a=a, b=b, c=c), all_pass=bool(a and b and c),
                                 window=dict(lo=d[0], hi=d[-1]))
        print(f'K={K:3d} CAGR {p["cagr"]*100:6.2f}% MDD {p["mdd"]*100:7.2f}% Calmar {p["calmar"]:5.2f} '
              f'일평균 {mu*1e4:+.3f}bp HAC {t:+.2f} 반쪽 {mu1*1e4:+.3f}/{mu2*1e4:+.3f} '
              f'창 {d[0]}~{d[-1]} {a, b, c}')
    res['verdict'] = '신호 후보' if any(v['all_pass'] for v in res['ks'].values()) else '접음'
    print('판정', res['verdict'])
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('result.json 기록')


if __name__ == '__main__':
    main()
