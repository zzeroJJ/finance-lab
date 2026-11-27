"""C031 — 슬리브가 더한 5.3%p를 펀딩 항과 가격(추세) 항으로 나눈다.

C030 measure.py 의 sleeve() 를 그대로 옮겨서 raw / 펀딩 / 비용을 따로 돌려준다.
검산: N=4 슬리브 단독과 책 0.8core+0.2sleeve 가 C029 표와 맞아야 한다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

EXP = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/projects/coin/experiments')
sys.path.insert(0, str(EXP / 'C030_sleeve_breadth_odd'))
import measure as M  # noqa: E402

OUT = Path(__file__).resolve().parent
N = 4
W0 = 0.20


def sleeve_parts(P, n):
    C, QV = P['close'], P['qv']
    R = C.pct_change(fill_method=None)
    age = C.notna().cumsum()
    qv30 = QV.rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    Mo = C / C.shift(M.LOOKBACK) - 1
    dates = C.index[(C.index >= pd.Timestamp('2020-01-01')) & (C.index.day_of_week == M.WEEKDAY)]
    W = {}
    for t in dates:
        ok = (age.loc[t] >= M.MIN_AGE) & C.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(M.TOPLIQ).index
        sc = Mo.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * n:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:n], sc.index[-n:]
        w = pd.Series(0.0, index=C.columns)
        iv = 1 / vol30.loc[t, hi]
        w[hi] = iv / iv.sum()
        iv = 1 / vol30.loc[t, lo]
        w[lo] = -iv / iv.sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(C.index).ffill().fillna(0)
    base = (Wd.shift() * R.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=C.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(M.ANN)
        k[t] = np.clip(M.VT / s, 0, M.KCAP) if len(h) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0)
    Wh = Wf.shift().fillna(0)
    raw = (Wh * R.fillna(0)).sum(axis=1)
    fund = (Wh * P['fund'].fillna(0)).sum(axis=1)
    fee = turn.shift().fillna(0) * M.FEE
    ret = raw - fee - fund
    long_fund = (Wh.clip(lower=0) * P['fund'].fillna(0)).sum(axis=1)      # 롱이 내는 몫(+면 지불)
    short_fund = -(Wh.clip(upper=0) * P['fund'].fillna(0)).sum(axis=1)    # 숏이 받는 몫(+면 수취)
    return dict(ret=ret, raw=raw, fund=fund, fee=fee,
                long_fund=long_fund, short_fund=short_fund,
                ret0=raw - fee, gross=Wf.abs().sum(axis=1), last=Wf)


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / M.ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd,
                calmar=float(cagr / abs(mdd)) if mdd else float('nan'), n=int(len(r)))


def main():
    P = M._load()
    print('패널', P['close'].shape, P['close'].index[0].date(), P['close'].index[-1].date())

    r_pub = pd.read_csv(M.ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(M.ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    idx0 = r_pub.index.intersection(frozen.index)
    core = ((r_pub - W0 * frozen) / (1 - W0)).loc[idx0]

    sv = sleeve_parts(P, N)
    for k_, v_ in sv.items():
        if isinstance(v_, pd.Series):
            sv[k_] = v_.loc[M.LO:M.HI]
    lo, hi = M.LO, M.HI
    ii = core.loc[lo:hi].index.intersection(sv['ret'].index)
    c = core.loc[ii]
    s, s0 = sv['ret'].loc[ii], sv['ret0'].loc[ii]

    mix = (1 - W0) * c + W0 * s
    mix0 = (1 - W0) * c + W0 * s0

    res = {
        'experiment': 'C031_sleeve_attrib',
        'grade': None,
        'window': [str(lo.date()), str(hi.date())],
        'n_days': int(len(ii)),
        'n_sleeve': N,
        'w_sleeve': W0,
        'perf': {
            'core': perf(c),
            'sleeve_fund': perf(s),
            'sleeve_nofund': perf(s0),
            'mix': perf(mix),
            'mix_nofund': perf(mix0),
        },
        'attrib': {},
        'fund_detail': {
            'sleeve_fund_sum_ann': float(sv['fund'].loc[ii].mean() * M.ANN),
            'long_pays_ann': float(sv['long_fund'].loc[ii].mean() * M.ANN),
            'short_receives_ann': float(sv['short_fund'].loc[ii].mean() * M.ANN),
            'fee_drag_ann': float(sv['fee'].loc[ii].mean() * M.ANN),
            'raw_cagr': perf(sv['raw'].loc[ii])['cagr'],
        },
    }

    p_core = res['perf']['core']['cagr']
    p_mix = res['perf']['mix']['cagr']
    p_mix0 = res['perf']['mix_nofund']['cagr']
    res['attrib']['total_pp'] = round((p_mix - p_core) * 100, 2)
    res['attrib']['fund_pp'] = round((p_mix - p_mix0) * 100, 2)
    res['attrib']['trend_pp'] = round((p_mix0 - p_core) * 100, 2)
    res['attrib']['sum_check'] = round(res['attrib']['fund_pp'] + res['attrib']['trend_pp'], 2)

    # 반쪽 두 창
    mid = ii[len(ii) // 2]
    halves = {}
    for name, sl in (('h1', slice(lo, mid - pd.Timedelta(days=1))), ('h2', slice(mid, hi))):
        cc = core.loc[sl]
        ssv = sv['ret'].loc[cc.index]
        ss0 = sv['ret0'].loc[cc.index]
        mm = (1 - W0) * cc + W0 * ssv
        mm0 = (1 - W0) * cc + W0 * ss0
        halves[name] = dict(
            start=str(cc.index[0].date()), end=str(cc.index[-1].date()),
            core_cagr=round(perf(cc)['cagr'] * 100, 2),
            mix_cagr=round(perf(mm)['cagr'] * 100, 2),
            mix_nofund_cagr=round(perf(mm0)['cagr'] * 100, 2),
            fund_pp=round((perf(mm)['cagr'] - perf(mm0)['cagr']) * 100, 2),
            trend_pp=round((perf(mm0)['cagr'] - perf(cc)['cagr']) * 100, 2),
        )
    res['halves'] = halves

    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print(json.dumps(res, indent=1, ensure_ascii=False))
    # 보유 비중 상세(롱/숏 펀딩 부호 확인용)
    lw = sv['last'].loc[:hi].iloc[-1]
    lw = lw[lw.abs() > 1e-9]
    print('최근 보유', len(lw), '총노출', round(float(lw.abs().sum()), 4))


if __name__ == '__main__':
    main()
