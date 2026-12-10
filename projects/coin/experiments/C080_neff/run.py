"""C080 — 유효 시행 수 N_eff 로 R0131 DSR 재판정. 사전등록 C080 (4fc3f84).

f = N_eff = (462/K)·PR, PR = (Σλ)²/Σλ² (상관행렬 고윳값, 표준화).
판정: DSR(N_eff) > 0.95.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
sys.path.insert(0, str(ENG))
import config as C      # noqa: E402
import sleeve as S      # noqa: E402

HERE = Path(__file__).resolve().parent
LO, HI = pd.Timestamp('2020-01-01'), pd.Timestamp('2026-12-08')
N_TRIALS = 462


def banded(w, th):
    o = w.copy()
    cur = np.nan
    for i, v in enumerate(w.values):
        if np.isnan(v):
            o.iloc[i] = np.nan
            continue
        if np.isnan(cur) or abs(v - cur) >= th or (v == 0 and cur != 0):
            cur = v
        o.iloc[i] = cur
    return o


def core(c, gate, sma_w=C.SMA_WINDOWS, tv=C.TV, bd=C.BAND, vws=C.VOL_WINDOWS, off=0.5):
    vol = {L: np.log(c).diff().rolling(L).std() * np.sqrt(C.ANN) for L in vws}
    ens = sum((c > c.rolling(n).mean()).astype(float).where(c.rolling(n).mean().notna())
              for n in sma_w) / len(sma_w)
    raw = sum((v / vol[L]).clip(upper=1.5) for L in vws for v in tv) / (len(vws) * len(tv)) * ens
    target = banded(raw, bd) * pd.Series(np.where(gate, 1.0, off), c.index)
    held = target.shift(1)
    fee = held.diff().abs().fillna(0) * C.FEE
    return held * c.pct_change(fill_method=None) - fee


def sleeve_var(P, lookback=28, target=0.40, n=4):
    C.LOOKBACK, C.VOL_TARGET = lookback, target
    r, _, _ = S.sleeve(P, n, min_hist=60)
    return r


def main():
    c = pd.read_csv(S.RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'],
                    index_col='date').close.astype(float).sort_index()
    gate = S.diff_gate(c.index)

    cores = {
        'C1_base': core(c, gate),
        'C2_sma90': core(c, gate, sma_w=(90, 110, 130)),
        'C3_sma170': core(c, gate, sma_w=(170, 190, 210)),
        'C4_tv_low': core(c, gate, tv=(0.3, 0.4, 0.5)),
        'C5_tv_high': core(c, gate, tv=(0.5, 0.6, 0.7)),
        'C6_band10': core(c, gate, bd=0.1),
        'C7_band30': core(c, gate, bd=0.3),
        'C8_vw_short': core(c, gate, vws=(10, 20, 40)),
        'C9_vw_long': core(c, gate, vws=(40, 60, 120)),
        'C10_nogate': core(c, gate, off=1.0),
        'C11_gate75': core(c, gate, off=0.75),
    }
    print('코어 11개 계산 완료', flush=True)

    P = S.panels()
    sleeves = {
        'S1_base': sleeve_var(P, 28, 0.40, 4),
        'S2_lb14': sleeve_var(P, 14, 0.40, 4),
        'S3_lb56': sleeve_var(P, 56, 0.40, 4),
        'S4_tv30': sleeve_var(P, 28, 0.30, 4),
        'S5_tv50': sleeve_var(P, 28, 0.50, 4),
        'S6_n10': sleeve_var(P, 28, 0.40, 10),
    }
    print('슬리브 6개 계산 완료', flush=True)

    books = {}
    for k, v in cores.items():
        books[k] = 0.8 * v + 0.2 * sleeves['S1_base']
    for k, v in sleeves.items():
        if k == 'S1_base':
            continue
        books[k] = 0.8 * cores['C1_base'] + 0.2 * v

    B = pd.DataFrame(books).loc[LO:HI]
    B = B.dropna()
    print(f'공통 창 {B.index[0].date()}~{B.index[-1].date()} {len(B)}일, 책 {B.shape[1]}개', flush=True)

    # 검증: 기본 책 대 공표 계열
    ref = pd.read_csv(ENG / 'cache' / 'computed' / 'r0131_daily.csv', header=0,
                      names=['date', 'r'], parse_dates=['date'], index_col='date').r.astype(float)
    ref = ref.loc[B.index]
    base = B['C1_base'] if 'C1_base' in B else books['C1_base'].loc[B.index]
    diff = (base - ref).abs()
    print(f'검증 기본 책 대 r0131_daily: 평균절대차 {diff.mean():.8f}, 최대 {diff.max():.6f}', flush=True)

    # 상관·고윳값
    R = B.corr().values
    lam = np.sort(np.linalg.eigvalsh(R))[::-1]
    pr = lam.sum() ** 2 / (lam ** 2).sum()
    K = B.shape[1]
    neff = N_TRIALS / K * pr
    rho_bar = (R.sum() - K) / (K * (K - 1))
    n_eq = K / (1 + (K - 1) * rho_bar)
    neff_eq = N_TRIALS / K * n_eq

    # DSR
    r = ref.dropna()
    T = len(r)
    sr = float(r.mean() / r.std(ddof=1))
    g3 = float(((r - r.mean()) ** 3).mean() / r.std(ddof=0) ** 3)
    g4 = float(((r - r.mean()) ** 4).mean() / r.std(ddof=0) ** 4)
    gam = 0.5772156649

    def dsr(n):
        from math import sqrt, erf
        z = lambda p: np.sqrt(2) * _erfinv(2 * p - 1)
        sr0 = np.sqrt(1 / T) * ((1 - gam) * z(1 - 1 / n) + gam * z(1 - 1 / (n * np.e)))
        den = np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
        x = (sr - sr0) * np.sqrt(T - 1) / den
        return 0.5 * (1 + _erf(x / np.sqrt(2))), sr0

    def _erf(x):
        # Abramowitz-Stegun 7.1.26 (|오차|<1.5e-7)
        s = np.sign(x); x = abs(x)
        t = 1 / (1 + 0.3275911 * x)
        y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
        return s * y

    def _erfinv(y):
        # Newton on erf
        x = np.sign(y) * 0.5
        for _ in range(80):
            e = _erf(x) - y
            d = 2 / np.sqrt(np.pi) * np.exp(-x * x)
            x = x - e / d
        return x

    out = dict(experiment='C080', prereg='4fc3f84', kind='measurement', grade=None,
               window=[str(B.index[0].date()), str(B.index[-1].date())], n_days=int(len(B)),
               K=K, trials=N_TRIALS, eigen=lam.tolist(), participation_ratio=float(pr),
               rho_bar=float(rho_bar), neff=float(neff), neff_equicorr=float(neff_eq),
               sr_daily=float(sr), sr_ann=float(sr * np.sqrt(365)), skew=g3, kurt=g4, T=T,
               validation=dict(mean_abs_diff=float(diff.mean()), max_abs_diff=float(diff.max())),
               dsr={})
    for n in [int(round(neff)), int(round(neff_eq)), 44, 74, 456, 462]:
        d, sr0 = dsr(n)
        out['dsr'][str(n)] = dict(dsr=float(d), sr0_daily=float(sr0), sr0_ann=float(sr0 * np.sqrt(365)))
    out['pass'] = bool(out['dsr'][str(int(round(neff)))]['dsr'] > 0.95)

    # 상관 상위 쌍 (보고용)
    pairs = [(B.columns[i], B.columns[j], float(R[i, j])) for i in range(K) for j in range(i + 1, K)]
    pairs.sort(key=lambda x: -x[2])
    out['top_pairs'] = pairs[:5]
    out['min_pair'] = pairs[-1]
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: out[k] for k in ('K', 'participation_ratio', 'rho_bar', 'neff',
                                          'neff_equicorr', 'sr_ann', 'skew', 'kurt', 'pass')},
                     ensure_ascii=False, indent=1))
    print('DSR', json.dumps(out['dsr'], ensure_ascii=False))
    print('상위 상관', out['top_pairs'])
    print('최저 상관', out['min_pair'])


if __name__ == '__main__':
    main()
