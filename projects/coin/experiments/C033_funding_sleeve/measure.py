"""C033 — 펀딩 순위 슬리브: 상위 숏, 하위 롱 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C033 (커밋 e4da679), 실행 전 push.

f = −(최근 7일 일별 펀딩 합 × 365). 유동성 상위 50·상장 60일에서 f 상위 n 롱, 하위 n 숏.
역변동성, 변동성 타깃 40%(k ≤ 1.5), 주 1회, 비용 5bp/회전, 펀딩 지급·수취 포함.
판정 (a) ΔCalmar ≥ 0.10 (b) p < .10 (c) 반쪽 부호 동일, 기준은 R0131 N=4(모멘텀 슬리브).
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / 'data' / 'raw'
PANELS = Path('/tmp/c030_panels.pkl')
ANN = 365.0
W0 = 0.20
N_TEST, N_REF = 2, 3
LOOKBACK, TOPLIQ, MIN_AGE, WEEKDAY, VT, KCAP, FEE = 28, 50, 60, 6, 0.40, 1.5, 0.0005
FD_WIN = 7
LO, HI = pd.Timestamp('2020-04-13'), pd.Timestamp('2026-10-31')
BLOCK, NBOOT, SEED = 20, 2000, 20261127
BAR_D, BAR_P = 0.10, 0.10
EXCL = re.compile(r'^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|'
                  r'BLUEBIRD|USDE|RLUSD|PAXG|XAUT)USDT$')


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd else float('nan'),
                n=int(len(r)), years=round(years, 2))


def panels():
    return pd.read_pickle(PANELS)


def sleeve(P, n, key):
    """key='fund' 이면 펀딩 순위, key='mom' 이면 모멘텀(기준 계열)."""
    C, QV, F = P['close'], P['qv'], P['fund']
    R = C.pct_change(fill_method=None)
    age = C.notna().cumsum()
    qv30 = QV.rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    Mo = C / C.shift(LOOKBACK) - 1
    f7 = (F.rolling(FD_WIN, min_periods=4).sum() * ANN / ANN)  # 7일 합(일별 펀딩 단위)
    score_all = (f7 * ANN) if key == 'fund' else Mo      # 펀딩은 연율, 모멘텀은 28일 수익
    dates = C.index[(C.index >= pd.Timestamp('2020-01-01')) & (C.index.day_of_week == WEEKDAY)]
    W, nreb = {}, 0
    for t in dates:
        ok = (age.loc[t] >= MIN_AGE) & C.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(TOPLIQ).index
        sc = score_all.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * n:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:n], sc.index[-n:]
        # 모멘텀은 상위 롱, 펀딩은 상위(비싼 쪽) 숏
        up, dn = (hi, lo) if key == 'mom' else (lo, hi)
        w = pd.Series(0.0, index=C.columns)
        iv = 1 / vol30.loc[t, up]
        w[up] = iv / iv.sum()
        iv = 1 / vol30.loc[t, dn]
        w[dn] = -iv / iv.sum()
        if not np.isfinite(w.values).all() or w.abs().sum() == 0:
            continue
        W[t] = w
        nreb += 1
    Wd = pd.DataFrame(W).T.reindex(C.index).ffill().fillna(0)
    base = (Wd.shift() * R.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=C.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(ANN)
        k[t] = np.clip(VT / s, 0, KCAP) if len(h) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0)
    Wh = Wf.shift().fillna(0)
    raw = (Wh * R.fillna(0)).sum(axis=1)
    fr = (Wh * F.fillna(0)).sum(axis=1)
    ret = raw - turn.shift().fillna(0) * FEE - fr
    long_f = -(Wh.clip(lower=0) * F.fillna(0)).sum(axis=1)   # +면 롱이 수취
    short_f = -(Wh.clip(upper=0) * F.fillna(0)).sum(axis=1)  # +면 숏이 수취
    gross = Wf.abs().sum(axis=1)
    return dict(ret=ret, gross=gross, turn=turn, rebs=nreb, long_f=long_f, short_f=short_f,
                fund=fr, last=Wf.loc[:HI].iloc[-1] if len(Wf.loc[:HI]) else None,
                n_pos=(Wf.loc[:HI].iloc[-1].abs() > 1e-9).sum() if len(Wf.loc[:HI]) else 0)


def core_series():
    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    idx = r_pub.index.intersection(frozen.index)
    return ((r_pub - W0 * frozen) / (1 - W0)).loc[idx]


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
    P = panels()
    core = core_series().loc[LO:HI]
    ii = core.index

    ref = sleeve(P, 4, 'mom')
    r_mom = ref['ret'].loc[LO:HI]
    mix_mom = (0.8 * core + 0.2 * r_mom).dropna()
    chk = perf(mix_mom)
    print('검산 R0131 N=4', round(chk['cagr'] * 100, 2), round(chk['mdd'] * 100, 2), round(chk['calmar'], 4))

    res = {
        'experiment': 'C033_funding_sleeve',
        'grade': None,
        'prereg_commit': 'e4da679',
        'window': [str(ii[0].date()), str(ii[-1].date())],
        'n_days': int(len(ii)),
        'w_sleeve': W0,
        'bars': {'d_calmar': BAR_D, 'p': BAR_P},
        'check_mom4_book': dict(chk, ok=abs(chk['cagr'] - 0.500111) < 0.0015 and abs(chk['mdd'] + 0.205205) < 0.0015),
        'rows': [],
    }
    jj = ii.intersection(r_mom.index)
    ii = jj
    core = core.loc[ii]
    mix_mom = mix_mom.loc[ii]

    for n in (N_TEST, N_REF):
        sv = sleeve(P, n, 'fund')
        r_f = sv['ret'].loc[ii]
        mix = (0.8 * core + 0.2 * r_f).dropna()
        obs, pv, ci = boot_dcalmar(mix.values, mix_mom.loc[mix.index].values)
        mid = ii[len(ii) // 2]
        halves = {}
        for nm, sl in (('h1', slice(ii[0], mid - pd.Timedelta(days=1))), ('h2', slice(mid, ii[-1]))):
            mm = mix.loc[sl]
            d = perf(mm)['calmar'] - perf(mix_mom.loc[mm.index])['calmar']
            halves[nm] = {'start': str(mm.index[0].date()), 'end': str(mm.index[-1].date()),
                          'mix': perf(mm), 'mom': perf(mix_mom.loc[mm.index]), 'd_calmar': round(d, 4)}
        row = {
            'n_per_side': n, 'positions': 2 * n,
            'sleeve': perf(r_f), 'mix': perf(mix),
            'd_calmar': round(obs, 4), 'p_boot': pv, 'boot_ci': [round(v, 4) for v in ci],
            'halves': halves,
            'avg_gross': round(float(sv['gross'].loc[ii].mean()), 4),
            'ann_turn': round(float(sv['turn'].loc[ii].sum() / (len(ii) / ANN)), 2),
            'rebalances': sv['rebs'],
            'long_fund_ann': round(float(sv['long_f'].loc[ii].mean() * ANN), 4),
            'short_fund_ann': round(float(sv['short_f'].loc[ii].mean() * ANN), 4),
            'fund_net_ann': round(float(-sv['fund'].loc[ii].mean() * ANN), 4),
        }
        if n == N_TEST:
            conds = {'a_d': obs >= BAR_D, 'b_p': pv < BAR_P,
                     'c_halves': (halves['h1']['d_calmar'] > 0) == (halves['h2']['d_calmar'] > 0)}
            row['conditions'] = {k: bool(v) for k, v in conds.items()}
            row['verdict'] = '채택' if all(conds.values()) else '접음'
            res['verdict'] = row['verdict']
            w = sv['last']
            if w is not None:
                w = w[w.abs() > 1e-9]
                row['latest'] = {'n': int(len(w)),
                                 'longs': {k: round(float(v), 4) for k, v in w[w > 0].items()},
                                 'shorts': {k: round(float(v), 4) for k, v in w[w < 0].items()}}
        res['rows'].append(row)

    (HERE / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == '__main__':
    main()
