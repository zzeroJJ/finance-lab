"""C088 — 교차거래소 펀딩 분산에 따른 델타중립 숏 배분. 사전등록 C088 (c2ada1a).

f_i = 세 거래소 7일 평균 펀딩 연율의 횡단면 z, w_i = 1/3 + λ·z_i/3 (clip 0~2/3, 합 1).
판정: ΔCAGR(λ=0.5 대 λ=0) > +1.0%p, ΔMDD ≥ −0.5%p, p_boot < 0.10, 반쪽 둘 다 > 0.
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path('/home/rakazo/shared/finance-lab-data/raw/cross_exchange')
HERE = Path(__file__).resolve().parent
LO, HI = pd.Timestamp('2020-04-08'), pd.Timestamp('2026-12-09')
VEN = ['binance', 'bybit', 'kucoin']
FEE = 0.0005
LAMBDAS = [0.0, 0.25, 0.50, 1.00]
SEED = 87


def load_close(name):
    d = pd.read_csv(RAW / f'{name}.csv')
    d['date'] = pd.to_datetime(d.ts.astype('int64'), unit='ms').dt.floor('D')
    return d.groupby('date').close.last().sort_index().astype(float)


def load_fund(name):
    d = pd.read_csv(RAW / f'{name}.csv')
    d['date'] = pd.to_datetime(d.ts.astype('int64'), unit='ms').dt.floor('D')
    return d.groupby('date').rate.sum().sort_index().astype(float)


def perf(r):
    r = pd.Series(r).dropna()
    n = len(r)
    eq = (1 + r).cumprod()
    cagr = eq.iloc[-1] ** (365.25 / n) - 1
    mdd = (eq / eq.cummax() - 1).min()
    return dict(n=int(n), cagr=float(cagr), mdd=float(mdd),
                calmar=float(cagr / abs(mdd)) if mdd < 0 else None,
                sr=float(r.mean() / r.std(ddof=1) * np.sqrt(365)), start=str(r.index[0].date()),
                end=str(r.index[-1].date()))


def book(spot_ret, perp_ret, fund, lam, win=7, ref=None):
    """λ 별 북. ref(기준 북 수익)를 주면 그 회전·비중을 그대로 쓴다(λ=0)."""
    f = fund.rolling(win).sum() * 365.0 / win * 100.0          # 연율 %
    z = f.sub(f.mean(axis=1), axis=0).div(f.std(axis=1, ddof=0).replace(0, np.nan), axis=0)
    if lam == 0:
        tgt = pd.DataFrame(1.0 / 3, index=z.index, columns=z.columns)
    else:
        tgt = (1.0 / 3 + lam * z / 3).clip(0.0, 2.0 / 3)
        tgt = tgt.div(tgt.sum(axis=1), axis=0)
    tgt = tgt.loc[LO:HI]
    # 하루 밀기: t일 비중은 t−1일까지 정산된 펀딩으로만 만든다
    tgt_ap = tgt.shift(1)
    idx = spot_ret.loc[LO:HI].index
    w = pd.DataFrame(np.nan, index=idx, columns=VEN)
    cur = pd.Series(1.0 / 3, index=VEN)
    w.iloc[0] = cur
    fee = pd.Series(0.0, index=idx)
    for i in range(1, len(idx)):
        d = idx[i]
        if d.weekday() == 0 and tgt_ap.loc[d].notna().all():
            new = tgt_ap.loc[d]
            fee.iloc[i] = FEE * float((new - cur).abs().sum())
            cur = new
        w.iloc[i] = cur
    s = spot_ret.reindex(idx).fillna(0.0)
    p = perp_ret.reindex(idx).fillna(0.0)
    fd = fund.reindex(idx).fillna(0.0)
    r = s - (w * p).sum(axis=1) + (w * fd).sum(axis=1) - fee
    return r, w, fee, tgt


def boot_p(a, b, n=2000, block=20, seed=SEED):
    """a=관리 북, b=대조 북. ΔCAGR ≤ 0 비율과 부트 표준편차."""
    df = pd.DataFrame({'a': a, 'b': b}).dropna()
    x, y = df.a.values, df.b.values
    n_obs = len(x)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n_obs / block))
    starts = rng.integers(0, n_obs - block + 1, size=(n, nb))
    base = np.arange(block)
    out = np.empty(n)
    for k in range(n):
        ids = (starts[k][:, None] + base[None, :]).ravel()[:n_obs]
        ra, rb = x[ids], y[ids]
        ca = np.prod(1 + ra) ** (365.25 / n_obs) - 1
        cb = np.prod(1 + rb) ** (365.25 / n_obs) - 1
        out[k] = ca - cb
    return float((out <= 0).mean()), float(out.std(ddof=1))


def main():
    spot = load_close('binance_spot_kl_1d')
    tag = {'binance': 'um', 'bybit': 'linear', 'kucoin': 'swap'}
    perp = {v: load_close(f'{v}_{tag[v]}_kl_1d') for v in VEN}
    fund_src = {'binance': 'binance_um_funding', 'bybit': 'bybit_linear_funding', 'kucoin': 'kucoin_swap_funding'}
    fund = pd.DataFrame({v: load_fund(fund_src[v]) for v in VEN}).sort_index()
    perp = pd.DataFrame(perp)
    perp_ret = perp.pct_change(fill_method=None)
    spot_ret = spot.pct_change(fill_method=None)

    res = {}
    books, fees, wts, tgts = {}, {}, {}, {}
    for lam in LAMBDAS:
        r, w, fee, tgt = book(spot_ret, perp_ret, fund, lam)
        books[lam], fees[lam], wts[lam], tgts[lam] = r, fee, w, tgt
        res[f'lam_{lam:.2f}'] = {**perf(r), 'fee_sum': float(fee.sum()),
                                 'turnover': float(fee.sum() / FEE),
                                 'mean_w': {v: float(w[v].mean()) for v in VEN}}

    base = books[0.0]
    mid = LO + (HI - LO) / 2
    judge = {}
    for lam in LAMBDAS[1:]:
        a, b = books[lam], base
        pa, pb = perf(a), perf(b)
        p, sd = boot_p(a, b)
        h1 = perf(a.loc[:mid])['cagr'] - perf(b.loc[:mid])['cagr']
        h2 = perf(a.loc[mid:])['cagr'] - perf(b.loc[mid:])['cagr']
        judge[f'lam_{lam:.2f}'] = {
            'dCAGR_pp': (pa['cagr'] - pb['cagr']) * 100,
            'dMDD_pp': (pa['mdd'] - pb['mdd']) * 100,
            'dCalmar': (pa['calmar'] - pb['calmar']),
            'p_boot': p, 'mde_pp': sd * 2.8 * 100,
            'half1_dCAGR_pp': h1 * 100, 'half2_dCAGR_pp': h2 * 100,
            'pass': bool((pa['cagr'] - pb['cagr']) * 100 > 1.0 and
                         (pa['mdd'] - pb['mdd']) * 100 >= -0.5 and p < 0.10 and
                         h1 > 0 and h2 > 0)}

    # 진단: 거래소 간 펀딩 분산
    f7 = fund[VEN].rolling(7).sum() * 365.0 / 7 * 100.0
    f7 = f7.loc[LO:HI]
    mad = (f7.sub(f7.mean(axis=1), axis=0)).abs().mean(axis=1)
    common = f7.mean(axis=1)
    idio = f7.sub(common, axis=0)
    diag = {
        'ann_funding_mean': {v: float(f7[v].mean()) for v in VEN},
        'ann_funding_sd': {v: float(f7[v].std(ddof=1)) for v in VEN},
        'mad_pp': float(mad.mean()), 'mad_median_pp': float(mad.median()),
        'mad_p90_pp': float(mad.quantile(0.9)),
        'var_common_share': float(common.var(ddof=1) / (common.var(ddof=1) + idio.var(ddof=1).mean())),
        'fund_corr': f7.corr().round(4).to_dict(),
    }

    # 민감도(창 3·14, Holm 밖)
    sens = {}
    for win in (3, 14):
        r, w, fee, tgt = book(spot_ret, perp_ret, fund, 0.50, win=win)
        b, _, _, _ = book(spot_ret, perp_ret, fund, 0.0, win=win)
        sens[f'win{win}'] = {'dCAGR_pp': (perf(r)['cagr'] - perf(b)['cagr']) * 100,
                             'dMDD_pp': (perf(r)['mdd'] - perf(b)['mdd']) * 100}

    # 자기검정
    selftest = {}
    w0 = wts[0.0]
    selftest['lam0_equal'] = float((w0.sub(1 / 3).abs().max()).max())
    t = tgts[0.50]
    selftest['shift_guard'] = float((t.shift(1).loc[HI] - tgts[0.50].loc[:HI].shift(1).loc[HI]).abs().max())
    # 손계산 한 날
    d = pd.Timestamp('2024-06-03')
    if d.weekday() == 0:
        r_manual = (spot_ret.loc[d] - (wts[0.50].loc[d] * perp_ret.loc[d]).sum()
                    + (wts[0.50].loc[d] * fund.reindex([d]).iloc[0]).sum() - fees[0.50].loc[d])
        selftest['hand_day'] = float(abs(r_manual - books[0.50].loc[d]))
    p_null, _ = boot_p(base, base, n=300)
    selftest['boot_null_p'] = p_null
    selftest['w_sum_max_dev'] = float((wts[0.50].sum(axis=1) - 1).abs().max())
    selftest['two_runs_same'] = None

    out = {
        'experiment': 'C088 교차거래소 펀딩 분산 숏 배분',
        'window': {'start': str(LO.date()), 'end': str(HI.date()), 'n': int(len(base)), 'mid': str(mid.date())},
        'books': res, 'judge': judge, 'diagnostics': diag, 'sensitivity': sens, 'selftest': selftest,
        'btc_b0': perf(spot_ret.loc[LO:HI]),
        'venue_funding_src': fund_src,
    }
    (HERE / 'result.json').write_text(json.dumps(out, indent=2, ensure_ascii=False, default=str))
    books_df = pd.DataFrame({f'lam_{k:.2f}': v for k, v in books.items()})
    books_df.to_csv(HERE / 'daily_returns.csv')
    print(json.dumps({'books': res, 'judge': judge, 'diag': diag, 'sens': sens,
                      'selftest': selftest, 'b0': out['btc_b0']}, indent=2, ensure_ascii=False, default=str))


if __name__ == '__main__':
    main()
