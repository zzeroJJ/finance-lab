"""C032 — R0131 비트코인 코어만 운용 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C032 (커밋 e4da679, 보완 3492d87), 실행 전 push.

core = (r_R0131 − 0.2·r_sleeve7)/0.8  (N=7 얼린 표, C028 검산 통과 계열)
판정 (a) Calmar ≥ 1.94 (b) MDD ≤ 25.0% (c) 반쪽 두 창 Calmar ≥ 1.5 (d) p(ΔCalmar vs B0 ≤ 0) < .05
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / 'data' / 'raw'
ANN = 365.0
W0 = 0.20
LO, HI = pd.Timestamp('2020-04-13'), pd.Timestamp('2026-10-31')
BLOCK, NBOOT, SEED = 20, 2000, 20261127
BAR_CALMAR, BAR_MDD, BAR_HALF, BAR_P = 1.94, -0.25, 1.5, 0.05


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd else float('nan'),
                n=int(len(r)), years=round(years, 2))


def core_series():
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    idx = r_pub.index.intersection(frozen.index)
    return ((r_pub - W0 * frozen) / (1 - W0)).loc[idx]


def btc(index):
    d = pd.read_csv(RAW / 'btcusdt_binance_1d.csv', parse_dates=['date'], index_col='date')
    c = d.close.astype(float).sort_index()
    return c.pct_change().reindex(index).fillna(0)


def cash(index):
    d = pd.read_csv(RAW / 'DTB3.csv')
    d.columns = ['date', 'dtb3']
    d['date'] = pd.to_datetime(d['date'])
    s = d.set_index('date')['dtb3'].astype(float) / 100.0
    s = s.reindex(pd.date_range(s.index.min(), index.max(), freq='D')).ffill()
    return (s.reindex(index).ffill() / ANN).fillna(0)


def boot_dcalmar(x, y, reps=NBOOT, block=BLOCK, seed=SEED):
    rng = np.random.default_rng(seed)
    x, y = np.asarray(x, float), np.asarray(y, float)
    obs = perf(pd.Series(x))['calmar'] - perf(pd.Series(y))['calmar']
    n = len(x)
    step = int(np.ceil(n / block))
    out = np.empty(reps)
    for b in range(reps):
        starts = rng.integers(0, n - block, step)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        out[b] = perf(pd.Series(x[idx]))['calmar'] - perf(pd.Series(y[idx]))['calmar']
    return float(obs), float((out <= 0).mean()), [float(np.quantile(out, .025)), float(np.quantile(out, .975))]


def main():
    core = core_series().loc[LO:HI]
    ii = core.index
    c = core.loc[ii]
    # R0131 N=4 책
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen7 = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                          parse_dates=['date']).set_index('date')['ret'].astype(float)
    book7 = (0.8 * c + 0.2 * frozen7.reindex(ii)).dropna()  # 참고: N=7 책
    b0 = btc(ii)
    b1 = cash(ii)

    res = {
        'experiment': 'C032_btc_only',
        'grade': None,
        'prereg_commit': 'e4da679',
        'prereg_amend_commit': '3492d87',
        'window': [str(ii[0].date()), str(ii[-1].date())],
        'n_days': int(len(ii)),
        'positions': 1,
        'perf': {'core_100': perf(c), 'b0_btc': perf(b0), 'b1_cash': perf(b1)},
        'bars': {'calmar': BAR_CALMAR, 'mdd': BAR_MDD, 'half_calmar': BAR_HALF, 'p': BAR_P},
    }

    # 등가 MDD 비교(참고)
    mdd_book = -0.205205
    s_eq = abs(mdd_book) / abs(res['perf']['core_100']['mdd'])
    res['equal_mdd'] = {'scale': round(float(s_eq), 4),
                        'core_scaled': perf(c * s_eq),
                        'r0131_n4': {'cagr': 0.500111, 'mdd': -0.205205, 'calmar': 2.4371},
                        'gap_pp': round((0.500111 - perf(c * s_eq)['cagr']) * 100, 2)}

    # 반쪽
    mid = ii[len(ii) // 2]
    halves = {}
    for name, sl in (('h1', slice(ii[0], mid - pd.Timedelta(days=1))), ('h2', slice(mid, ii[-1]))):
        cc = c.loc[sl]
        halves[name] = {'start': str(cc.index[0].date()), 'end': str(cc.index[-1].date()),
                        'core': perf(cc), 'b0': perf(b0.loc[cc.index])}
    res['halves'] = halves

    # 부트스트랩 vs B0
    obs, pv, ci = boot_dcalmar(c.values, b0.loc[ii].values)
    res['boot_B0'] = {'d_calmar': round(obs, 4), 'p': pv, 'ci': [round(v, 4) for v in ci], 'reps': NBOOT, 'block': BLOCK}

    conds = {
        'a_calmar': res['perf']['core_100']['calmar'] >= BAR_CALMAR,
        'b_mdd': res['perf']['core_100']['mdd'] >= BAR_MDD,
        'c_halves': all(halves[h]['core']['calmar'] >= BAR_HALF for h in halves),
        'd_p': pv < BAR_P,
    }
    res['conditions'] = {k: bool(v) for k, v in conds.items()}
    res['verdict'] = '채택' if all(conds.values()) else '접음'
    res['sleeve7_book_ref'] = perf(book7)
    (HERE / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
