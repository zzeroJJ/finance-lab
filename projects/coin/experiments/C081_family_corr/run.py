"""C081 — 가족 밖 책(캐리 4개)을 넣어 R0131 DSR 재판정. 사전등록 C081 (0504cbe).

f = N_eff = (462/K)·PR, PR = (Σλ)²/Σλ² (상관행렬 고윳값).
판정: DSR(N_eff) > 0.95 (K=20, 창 2021-10-04~2026-10-31).
민감도: 같은 창 K=16, C011 제외 K=19·창 2020-04-24~.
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
EXP = HERE.parent
LO, HI = pd.Timestamp('2020-01-01'), pd.Timestamp('2026-12-08')
N_TRIALS = 462
FAM_END = pd.Timestamp('2026-10-31')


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


def um_klines(sym):
    d = pd.read_csv(S.RAW / 'um' / 'kl' / f'{sym}.csv', header=None)
    idx = pd.to_datetime(d[0].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def um_funding(sym):
    d = pd.read_csv(S.RAW / 'um' / 'fr' / f'{sym}.csv', header=None)
    t = pd.to_numeric(d[0], errors='coerce')
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def spot(name):
    d = pd.read_csv(S.RAW / name, parse_dates=['date'], index_col='date')
    return d.close.astype(float)


def carry(spot_s, fee_rt=0.0015):
    p, f = um_klines('BTCUSDT'), um_funding('BTCUSDT')
    df = pd.DataFrame({'spot': spot_s, 'perp': p}).dropna().loc['2020-01-01':FAM_END]
    r = df.spot.pct_change() - df.perp.pct_change() + f.reindex(df.index).fillna(0.0)
    fs = pd.Series(0.0, index=r.index)
    fs.iloc[0] = fee_rt
    fs.iloc[-1] = fee_rt
    return (r - fs).dropna()


def perf(r):
    r = pd.Series(r).dropna()
    n = len(r)
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (365.0 / n) - 1
    mdd = (eq / eq.cummax() - 1).min()
    return dict(n=int(n), cagr=float(cagr), mdd=float(mdd),
                calmar=float(cagr / abs(mdd)) if mdd < 0 else None,
                sr=float(r.mean() / r.std(ddof=1) * np.sqrt(365)),
                start=str(r.index[0].date()), end=str(r.index[-1].date()))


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
    B16 = pd.DataFrame(books).loc[LO:HI].dropna()
    print(f'16개 책 공통 창 {B16.index[0].date()}~{B16.index[-1].date()} {len(B16)}일', flush=True)

    # 가족 밖 4개
    fam = {}
    fam['C005'] = carry(spot('spot_btcusdt_binance_1d.csv'))
    fam['C006'] = carry(spot('spot_btcusd_coinbase_1d.csv'))
    d11 = pd.read_csv(EXP / 'C011' / 'book_daily.csv', parse_dates=['ts'], index_col='ts')
    fam['C011'] = d11['net'].astype(float).sort_index()
    d20 = pd.read_csv(EXP / 'C020' / 'book_daily.csv', parse_dates=['date'], index_col='date')
    fam['C020'] = d20['net'].astype(float).sort_index()
    F = pd.DataFrame(fam)
    perf_fam = {k: perf(F[k]) for k in F.columns}
    print('가족 밖 4개', json.dumps(perf_fam, ensure_ascii=False), flush=True)

    # DSR 입력 (C080 과 동일)
    ref = pd.read_csv(ENG / 'cache' / 'computed' / 'r0131_daily.csv', header=0,
                      names=['date', 'r'], parse_dates=['date'], index_col='date').r.astype(float)
    ref = ref.loc[LO:HI].dropna()
    T = len(ref)
    sr = float(ref.mean() / ref.std(ddof=1))
    g3 = float(((ref - ref.mean()) ** 3).mean() / ref.std(ddof=0) ** 3)
    g4 = float(((ref - ref.mean()) ** 4).mean() / ref.std(ddof=0) ** 4)
    gam = 0.5772156649

    def _erf(x):
        s = np.sign(x); x = abs(x)
        t = 1 / (1 + 0.3275911 * x)
        y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t
                  - 0.284496736) * t + 0.254829592) * t * np.exp(-x * x)
        return s * y

    def _erfinv(y):
        x = np.sign(y) * 0.5
        for _ in range(80):
            e = _erf(x) - y
            d = 2 / np.sqrt(np.pi) * np.exp(-x * x)
            x = x - e / d
        return x

    def dsr(n):
        z = lambda p: np.sqrt(2) * _erfinv(2 * p - 1)
        sr0 = np.sqrt(1 / T) * ((1 - gam) * z(1 - 1 / n) + gam * z(1 - 1 / (n * np.e)))
        den = np.sqrt(1 - g3 * sr + (g4 - 1) / 4 * sr ** 2)
        x = (sr - sr0) * np.sqrt(T - 1) / den
        return 0.5 * (1 + _erf(x / np.sqrt(2))), sr0

    def block(B, tag):
        R = B.corr().values
        lam = np.sort(np.linalg.eigvalsh(R))[::-1]
        pr = lam.sum() ** 2 / (lam ** 2).sum()
        K = B.shape[1]
        rho = (R.sum() - K) / (K * (K - 1))
        neff = N_TRIALS / K * pr
        return dict(tag=tag, K=int(K), window=[str(B.index[0].date()), str(B.index[-1].date())],
                    n_days=int(len(B)), participation_ratio=float(pr), rho_bar=float(rho),
                    neff=float(neff), eigen=lam.tolist(),
                    dsr_at_neff=float(dsr(neff)[0]), dsr_at_neff_round=float(dsr(int(round(neff)))[0]))

    out = {}
    # 주 판정: K=20, 공통 창
    J = pd.concat([B16, F], axis=1).dropna()
    J = J.loc[pd.Timestamp('2021-10-04'):FAM_END]
    out['main'] = block(J, 'K20_family')
    out['main']['dsr_table'] = {str(n): float(dsr(n)[0]) for n in [int(round(out['main']['neff'])), 30, 44, 74, 100, 456, 462]}
    out['main']['pass'] = bool(out['main']['dsr_at_neff'] > 0.95)

    # 민감도 (a): 같은 창 K=16
    S16 = B16.loc[J.index]
    out['sens_K16_same_window'] = block(S16, 'K16_short')

    # 민감도 (b): C011 제외 K=19, 창 2020-04-24~
    J19 = pd.concat([B16, F.drop(columns=['C011'])], axis=1).dropna()
    J19 = J19.loc[pd.Timestamp('2020-04-24'):FAM_END]
    out['sens_K19_noC011'] = block(J19, 'K19_noc011')
    out['sens_K19_noC011']['dsr_at_neff'] = float(dsr(out['sens_K19_noC011']['neff'])[0])

    # 참고: C080 값 재현 (16개 책 전체 창)
    out['ref_C080'] = block(B16, 'K16_full')

    # 검증: 기본 책 대 공표 계열, 같은 창
    base = B16['C1_base'].loc[J.index]
    diff = (base - ref.reindex(J.index)).abs()
    out['validation'] = dict(mean_abs_diff=float(diff.mean()), max_abs_diff=float(diff.max()),
                             window=[str(J.index[0].date()), str(J.index[-1].date())])

    # 상관: R0131 대 가족 밖
    cross = {k: float(np.corrcoef(B16['C1_base'].loc[J.index], J[k])[0, 1]) for k in F.columns}
    out['corr_base_vs_family'] = cross
    out['family_perf'] = perf_fam
    out['family_perf_common_window'] = {k: perf(J[k]) for k in F.columns}
    out['r0131_dsr_inputs'] = dict(T=int(T), sr_daily=sr, sr_ann=float(sr * np.sqrt(365)), skew=g3, kurt=g4)

    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print(json.dumps({k: {kk: out[k][kk] for kk in ('K', 'n_days', 'participation_ratio', 'rho_bar',
                                                    'neff', 'dsr_at_neff', 'dsr_at_neff_round')}
                      for k in ('main', 'sens_K16_same_window', 'sens_K19_noC011', 'ref_C080')},
                     ensure_ascii=False, indent=1))
    print('corr base vs family', cross)
    print('pass', out['main']['pass'], 'dsr table', out['main']['dsr_table'])


if __name__ == '__main__':
    main()
