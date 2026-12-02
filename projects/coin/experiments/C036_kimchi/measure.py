#!/usr/bin/env python3
"""C036 — 김치 프리미엄 확장이 BTC 다음 구간 수익을 낮추는가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C036 (커밋 b11e12e).
k = 업비트 KRW 종가 / (바이낸스 USD 종가 × USDKRW) − 1
z = (k − 직전 252일 평균) / 직전 252일 표준편차 (당일 포함, 최소 120)
f = −clip(z, −3, 3), 오프셋 1일, 비용 5bp·|Δf|
"""
import csv
import json
import math
from pathlib import Path

import numpy as np

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw')
OUT = Path(__file__).resolve().parent
WIN, MIN_OBS = 252, 120
COST = 5e-4
KS = [1, 5, 20]
MAIN_K = 5
HAC_LAG = 20
CALMAR_MIN = 1.0


def read_csv(p, col):
    out = {}
    with open(p, newline='') as fh:
        rd = csv.DictReader(fh)
        for row in rd:
            try:
                out[row['date'][:10]] = float(row[col])
            except (ValueError, KeyError):
                continue
    return out


def rolling_z(x, win=WIN, min_obs=MIN_OBS):
    z = np.full(len(x), np.nan)
    for i in range(len(x)):
        lo = max(0, i - win + 1)
        hist = x[lo:i + 1]
        if len(hist) < min_obs:
            continue
        sd = hist.std(ddof=1)
        if sd <= 0:
            continue
        z[i] = (x[i] - hist.mean()) / sd
    return z


def hac_t(y, x, lag=HAC_LAG):
    """단순회귀 y = a + b·x, Newey-West( lag ) t."""
    n = len(y)
    X = np.column_stack([np.ones(n), x])
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    e = y - X @ b
    S = (X * e[:, None]).T @ (X * e[:, None])
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        G = (X[l:] * e[l:, None]).T @ (X[:-l] * e[:-l, None])
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv
    se = math.sqrt(V[1, 1])
    return float(b[1]), float(b[1] / se)


def perf(rets):
    r = np.asarray(rets, dtype=float)
    eq = np.cumprod(1.0 + r)
    years = len(r) / 365.25
    cagr = eq[-1] ** (1.0 / years) - 1.0 if eq[-1] > 0 else -1.0
    peak = np.maximum.accumulate(np.concatenate([[1.0], eq]))[1:]
    mdd = float((eq / peak - 1.0).min())
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd < 0 else float('inf'),
                n=int(len(r)), years=round(years, 3))


def main():
    up = read_csv(RAW / 'upbit_btc_krw_1d.csv', 'close_krw')
    bn = read_csv(RAW / 'spot_btcusdt_binance_1d.csv', 'close')
    fxr = read_csv(RAW / 'fx_usdkrw_fred.csv', 'krw_per_usd')

    fx_dates = sorted(fxr)
    fx = {}
    j = 0
    for d in sorted(bn):
        while j + 1 < len(fx_dates) and fx_dates[j + 1] <= d:
            j += 1
        if fx_dates[j] <= d:
            fx[d] = fxr[fx_dates[j]]
    dates = [d for d in sorted(bn) if d in up and d in fx]
    print('겹치는 날', len(dates), dates[0], '~', dates[-1])
    if len(dates) < 1500:
        raise SystemExit('겹치는 날이 1500일 미만이라 판정하지 않는다')

    pb = np.array([bn[d] for d in dates])
    pu = np.array([up[d] for d in dates])
    fxs = np.array([fx[d] for d in dates])
    k = pu / (pb * fxs) - 1.0
    print('프리미엄 중위 %.4f  평균 %.4f  최소 %.4f  최대 %.4f' % (
        np.median(k), k.mean(), k.min(), k.max()))
    print('연도별 중위:', {y: round(float(np.median([k[i] for i, d in enumerate(dates) if d[:4] == y])), 4)
                       for y in sorted({d[:4] for d in dates})})

    rb = pb[1:] / pb[:-1] - 1.0
    rdates = dates[1:]
    z = rolling_z(k)[:-1]          # t일까지로 만든 z 를 t+1일 수익에 쓴다
    f = np.clip(-np.nan_to_num(z, nan=0.0), -3, 3)
    valid = ~np.isnan(z)

    res = dict(experiment='C036', kind='측정, 등급 없음', prereg='b11e12e',
               window=dict(lo=rdates[0], hi=rdates[-1], n=len(rdates)),
               premium=dict(median=round(float(np.median(k)), 6), mean=round(float(k.mean()), 6),
                            min=round(float(k.min()), 6), max=round(float(k.max()), 6)),
               hac_lag=HAC_LAG, ks={})
    n_valid = int(valid.sum())
    print('z 유효일', n_valid)

    for K in KS:
        fwd = np.full(len(rb), np.nan)
        for i in range(len(rb) - K):
            fwd[i] = float(np.prod(1.0 + rb[i + 1:i + 1 + K]) - 1.0)
        m = valid & ~np.isnan(fwd)
        b, t = hac_t(fwd[m], z[m])
        res['ks'][str(K)] = dict(beta=round(b, 6), hac_t=round(t, 4), n=int(m.sum()))

        # 전략 수익: 오프셋 1일, 노출 상한 1, 비용 5bp·|Δf|
        expo = np.clip(np.nan_to_num(f, nan=0.0), -1, 1)
        r = np.zeros(len(rb))
        prev = 0.0
        for i in range(len(rb)):
            e = expo[i] if valid[i] else 0.0
            r[i] = e * rb[i] - COST * abs(e - prev)
            prev = e
        # K에 따라 노출을 K일 유지하는 판본이 아니라, 판정용 전략은 K와 무관하게 매일 갱신한다
        p = perf(r)
        res['ks'][str(K)]['strategy'] = dict(cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                                             calmar=round(p['calmar'], 4))
        mid = len(rb) // 2
        b1, _ = hac_t(fwd[m][: int(m.sum() // 2)], z[m][: int(m.sum() // 2)])
        b2, _ = hac_t(fwd[m][int(m.sum() // 2):], z[m][int(m.sum() // 2):])
        res['ks'][str(K)]['halves'] = dict(b1=round(b1, 6), b2=round(b2, 6),
                                           same_sign=bool(b1 * b2 > 0))
        print(f'K={K:2d} β {b:+.6f} HAC t {t:+.2f} n {m.sum()} 반쪽 {b1:+.5f}/{b2:+.5f} '
              f'전략 {p["cagr"]*100:.2f}% {p["mdd"]*100:.2f}% Calmar {p["calmar"]:.2f}')

    # 하루 전략(노출 매일 갱신)은 K와 무관하므로 한 번만 낸다
    expo = np.clip(np.nan_to_num(f, nan=0.0), -1, 1)
    r = np.zeros(len(rb))
    prev = 0.0
    for i in range(len(rb)):
        e = expo[i] if valid[i] else 0.0
        r[i] = e * rb[i] - COST * abs(e - prev)
        prev = e
    p = perf(r)
    b0 = perf(rb)
    on = r[expo != 0]
    res['strategy'] = dict(cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                           calmar=round(p['calmar'], 4), n=p['n'])
    res['b0'] = dict(cagr=round(b0['cagr'], 6), mdd=round(b0['mdd'], 6), calmar=round(b0['calmar'], 4))
    res['exposure'] = dict(mean=round(float(expo.mean()), 4),
                           share_nonzero=round(float((expo != 0).mean()), 4),
                           share_long=round(float((expo > 0).mean()), 4),
                           share_short=round(float((expo < 0).mean()), 4),
                           turnover_per_year=round(float(np.abs(np.diff(expo)).sum() / (len(expo) / 365.25)), 2))
    print('전략', round(p['cagr'] * 100, 2), round(p['mdd'] * 100, 2), 'Calmar', round(p['calmar'], 2),
          '| B0', round(b0['cagr'] * 100, 2), round(b0['mdd'] * 100, 2), round(b0['calmar'], 2))

    main_k = res['ks'][str(MAIN_K)]
    a = bool(main_k['beta'] < 0 and main_k['hac_t'] <= -2.0)
    b_ = bool(main_k['strategy']['calmar'] >= CALMAR_MIN)
    c = bool(main_k['halves']['same_sign'])
    res['gate'] = dict(a_t=-2.0, p=.05, calmar_min=CALMAR_MIN)
    res['pass'] = dict(a=a, b=b_, c=c)
    res['verdict'] = '신호 후보' if (a and b_ and c) else '접음'
    print('판정', res['verdict'], res['pass'])
    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('result.json 기록')


if __name__ == '__main__':
    main()
