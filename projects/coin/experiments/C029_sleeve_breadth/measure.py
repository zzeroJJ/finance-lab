"""C029 — 알트 슬리브 상하위 종목 수 2·4·6·8 대 10 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C029 (커밋 234c94b, 실행 전 push).

슬리브 식은 code/xs.py 의 backtest 와 같게 다시 쓴다(모멘텀 28일, 유동성 상위 50,
상장 60일, 다리 안 역변동성, 변동성 타깃 40%·k<=1.5, 주간, 비용 5bp/회전).
N=10 에서 얼린 code/sleeve/r3_ret.csv 와 성과가 맞는지 먼저 검산한다.
산출: result.json, results.md 의 표
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / 'projects' / 'coin').is_dir() and (q / 'data' / 'raw').exists())
OUT = Path(__file__).resolve().parent
RAW = ROOT / 'data' / 'raw'
CACHE = Path('/tmp/c029_panels.pkl')
ANN = 365.0
EXCL = re.compile(r'^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|'
                  r'BLUEBIRD|USDE|RLUSD|PAXG|XAUT)USDT$')
GRID = [2, 4, 6, 8, 10]
BASE = 10
LOOKBACK, TOPLIQ, MIN_AGE, WEEKDAY, VT, KCAP, FEE = 28, 50, 60, 6, 0.40, 1.5, 0.0005
W0 = 0.20
BLOCK, NBOOT, SEED = 20, 2000, 20261127
LO, HI = pd.Timestamp('2020-04-13'), pd.Timestamp('2026-10-31')


def panels():
    if CACHE.exists():
        return pd.read_pickle(CACHE)
    close, qv = {}, {}
    for f in sorted((RAW / 'um' / 'kl').glob('*.csv')):
        sym = f.stem
        if '_' in sym or EXCL.match(sym):
            continue
        d = pd.read_csv(f, header=None, usecols=[0, 4, 7])
        idx = pd.to_datetime(d[0].astype('int64'), unit='ms').dt.floor('D')
        s = pd.Series(d[4].astype(float).values, idx)
        q = pd.Series(d[7].astype(float).values, idx)
        keep = ~s.index.duplicated(keep='last')
        close[sym] = s[keep]
        qv[sym] = q[keep]
    P = dict(close=pd.DataFrame(close).sort_index(), qv=pd.DataFrame(qv).sort_index())
    P['fund'] = funding_panel(P['close'].columns, P['close'].index)
    pd.to_pickle(P, CACHE)
    return P


def funding_panel(cols, index):
    """일별 펀딩 합(비율). 얼린 표(r3_ret)와 검산이 맞으려면 이 항이 있어야 한다."""
    F = {}
    for f in sorted((RAW / 'um' / 'fr').glob('*.csv')):
        sym = f.stem
        if sym not in cols:
            continue
        d = pd.read_csv(f, header=None)
        t = pd.to_numeric(d[0], errors='coerce')
        d = d[t.notna()]
        idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
        F[sym] = pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum()
    return pd.DataFrame(F).reindex(index)


def _load():
    P = panels()
    if 'fund' not in P:                      # 예전 캐시
        P['fund'] = funding_panel(P['close'].columns, P['close'].index)
        pd.to_pickle(P, CACHE)
    return P


def sleeve(P, n):
    C, QV = P['close'], P['qv']
    R = C.pct_change(fill_method=None)
    age = C.notna().cumsum()
    qv30 = QV.rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    M = C / C.shift(LOOKBACK) - 1          # 28일 모멘텀 패널(한 번만 계산)
    dates = C.index[(C.index >= pd.Timestamp('2020-01-01')) & (C.index.day_of_week == WEEKDAY)]
    W = {}
    for t in dates:
        ok = (age.loc[t] >= MIN_AGE) & C.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(TOPLIQ).index
        sc = M.loc[t].reindex(liq).dropna()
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
    base = (Wd.shift() * R.fillna(0)).sum(1)
    k = pd.Series(np.nan, index=C.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(ANN)
        k[t] = np.clip(VT / s, 0, KCAP) if len(h) >= 60 and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(1).fillna(0)
    Wh = Wf.shift().fillna(0)
    raw = (Wh * R.fillna(0)).sum(1)
    # 숏은 펀딩을 받고 롱은 낸다. 부호 그대로 더하면 그게 된다(검산 43.18/−47.32).
    fr = (Wh * P['fund'].fillna(0)).sum(1)
    ret = raw - turn.shift().fillna(0) * FEE - fr
    return dict(ret=ret, gross=Wf.abs().sum(1), turn=turn, n_dates=len(W))


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=float(cagr / abs(mdd)) if mdd else float('nan'),
                n=int(len(r)), years=round(years, 2))


def mixperf(core, sv):
    return perf((1 - W0) * core + W0 * sv)


def main():
    P = _load()
    print('패널', P['close'].shape, P['close'].index[0].date(), P['close'].index[-1].date())

    r_pub = pd.read_csv(ROOT / 'log' / 'coin-bot' / '2026-11-19-r0131-daily.csv',
                        index_col=0, parse_dates=True).iloc[:, 0].astype(float)
    frozen = pd.read_csv(ROOT / 'projects' / 'coin' / 'code' / 'sleeve' / 'r3_ret.csv',
                         parse_dates=['date']).set_index('date')['ret'].astype(float)
    base_idx = r_pub.index.intersection(frozen.index)
    core = ((r_pub - W0 * frozen) / (1 - W0)).loc[base_idx]

    series, diag = {}, {}
    for n in GRID:
        s = sleeve(P, n)
        series[n] = s['ret']
        g = s['gross'].loc[LO:HI]
        t = s['turn'].loc[LO:HI]
        diag[n] = dict(avg_gross=round(float(g.mean()), 4),
                       ann_turn=round(float(t.sum() / (len(t) / ANN)), 2),
                       rebalances=int(s['n_dates']))
        print('N=%2d  재밸런스 %d  평균 총노출 %.2f  연 회전 %.1f'
              % (n, s['n_dates'], g.mean(), t.sum() / (len(t) / ANN)))

    chk = perf(series[BASE].loc[LO:HI])
    fz = perf(frozen.loc[LO:HI])
    ok = bool(abs(chk['cagr'] - fz['cagr']) <= 0.005 and abs(chk['mdd'] - fz['mdd']) <= 0.005)
    print('검산 N=10 재구성 %.2f/%.2f  얼린표 %.2f/%.2f  ok %s'
          % (chk['cagr'] * 100, chk['mdd'] * 100, fz['cagr'] * 100, fz['mdd'] * 100, ok))

    series10 = series[BASE].reindex(base_idx).dropna()
    idx = core.index.intersection(series10.index)
    core, s10 = core.loc[idx], series10.loc[idx]

    rows = []
    for n in GRID:
        sv = series[n].reindex(idx).dropna()
        ii = idx.intersection(sv.index)
        p = mixperf(core.loc[ii], sv.loc[ii])
        sp = perf(sv.loc[LO:HI])
        rows.append(dict(n=n, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), n_days=p['n'],
                         sleeve_cagr=round(sp['cagr'], 6), sleeve_mdd=round(sp['mdd'], 6),
                         sleeve_calmar=round(sp['calmar'], 4), **diag[n]))
    base_cal = next(d for d in rows if d['n'] == BASE)['calmar']
    mid = idx[len(idx) // 2]

    rng = np.random.default_rng(SEED)
    tests = {}
    for n in GRID:
        if n == BASE:
            continue
        sv = series[n].reindex(idx).dropna()
        ii = idx.intersection(sv.index)
        c, s = core.loc[ii], sv.loc[ii]
        d_obs = mixperf(c, s)['calmar'] - mixperf(c, s10.loc[ii])['calmar']
        x, y, z = c.values, s.values, s10.loc[ii].values
        bd = np.empty(NBOOT)
        step = int(np.ceil(len(x) / BLOCK))
        for b in range(NBOOT):
            starts = rng.integers(0, len(x) - BLOCK + 1, step)
            pick = np.concatenate([np.arange(t0, t0 + BLOCK) for t0 in starts])[:len(x)]
            cc = pd.Series(x[pick]).reset_index(drop=True)
            ss = pd.Series(y[pick]).reset_index(drop=True)
            bb = pd.Series(z[pick]).reset_index(drop=True)
            bd[b] = mixperf(cc, ss)['calmar'] - mixperf(cc, bb)['calmar']
        p_boot = float((bd <= 0).mean())
        dh = {}
        for tag, sub in (('h1', ii[ii < mid]), ('h2', ii[ii >= mid])):
            dh[tag] = round(mixperf(core.loc[sub], sv.loc[sub])['calmar']
                            - mixperf(core.loc[sub], s10.loc[sub])['calmar'], 4)
        tests[n] = dict(d_calmar=round(d_obs, 4), p_boot=p_boot, halves=dh,
                        sign_same=bool(dh['h1'] * dh['h2'] > 0),
                        ci=[round(float(np.quantile(bd, 0.025)), 3),
                            round(float(np.quantile(bd, 0.975)), 3)])
        print('N=%2d dCalmar %+.3f  p %.4f  반쪽 %+.2f/%+.2f'
              % (n, d_obs, p_boot, dh['h1'], dh['h2']))

    adopt = []
    for n in GRID:
        if n == BASE:
            continue
        t = tests[n]
        cand = next(d for d in rows if d['n'] == n)
        good = (cand['calmar'] - base_cal >= 0) and (t['p_boot'] < 0.10) and t['sign_same']
        t['adopt'] = bool(good)
        if good:
            adopt.append(n)
    pick = min(adopt) if adopt else BASE
    print('채택', adopt, '->', pick)

    res = dict(experiment='C029_sleeve_breadth', grade=None, window=[str(LO.date()), str(HI.date())],
               n_days=len(idx), grid=GRID, base=BASE, w_sleeve=W0,
               check=dict(rebuilt=[round(chk['cagr'], 6), round(chk['mdd'], 6)],
                          frozen=[round(fz['cagr'], 6), round(fz['mdd'], 6)], ok=ok),
               rows=rows, tests=tests, base_calmar=base_cal, adopt=adopt, pick=pick,
               boot=dict(reps=NBOOT, block=BLOCK, seed=SEED),
               verdict=('N=%d 채택' % pick) if pick != BASE else '채택 없음, N=10 유지',
               purge='등급 없음, 누적 시행 311 유지(슬리브 패밀리 변형 4)',
               note='상폐 종목 부재 편향은 모든 N에 공통이라 N 사이 비교에는 상쇄된다. N이 작을수록 종목 고유 리스크가 크다.')
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print('저장 result.json')


if __name__ == '__main__':
    main()
