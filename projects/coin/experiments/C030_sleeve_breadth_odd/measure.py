"""C030 — 알트 슬리브 상하위 종목 수 7·9 추가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md ## C030 (커밋 8dfb07e, 실행 전 push).

C029 measure.py 와 같은 식. 격자만 7·9 로 바꾸고, 참조로 8·10 을 같이 낸다.
판정은 7·9 에만 하고 8·10 은 비교용이다.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
OUT = HERE
RAW = ROOT / 'data' / 'raw'
CACHE = Path('/tmp/c030_panels.pkl')
OLD = Path('/tmp/c029_panels.pkl')
ANN = 365.0
EXCL = re.compile(r'^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|'
                  r'BLUEBIRD|USDE|RLUSD|PAXG|XAUT)USDT$')
TEST = [7, 9]
REF = [8, 10]
ALL = TEST + REF
BASE = 10
LOOKBACK, TOPLIQ, MIN_AGE, WEEKDAY, VT, KCAP, FEE = 28, 50, 60, 6, 0.40, 1.5, 0.0005
W0 = 0.20
BLOCK, NBOOT, SEED = 20, 2000, 20261127
LO, HI = pd.Timestamp('2020-04-13'), pd.Timestamp('2026-10-31')


def panels():
    if CACHE.exists():
        return pd.read_pickle(CACHE)
    if OLD.exists():
        P = pd.read_pickle(OLD)
        if 'fund' in P:
            pd.to_pickle(P, CACHE)
            return P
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
    if 'fund' not in P:
        P['fund'] = funding_panel(P['close'].columns, P['close'].index)
        pd.to_pickle(P, CACHE)
    return P


def sleeve(P, n):
    C, QV = P['close'], P['qv']
    R = C.pct_change(fill_method=None)
    age = C.notna().cumsum()
    qv30 = QV.rolling(30, min_periods=20).mean()
    vol30 = np.log(C).diff().rolling(30, min_periods=20).std()
    M = C / C.shift(LOOKBACK) - 1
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
    fr = (Wh * P['fund'].fillna(0)).sum(1)
    ret = raw - turn.shift().fillna(0) * FEE - fr
    return dict(ret=ret, gross=Wf.abs().sum(1), turn=turn, n_dates=len(W),
                last_w=Wf.loc[:HI].iloc[-1] if len(Wf.loc[:HI]) else None)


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
    for n in ALL:
        s = sleeve(P, n)
        series[n] = s['ret']
        g = s['gross'].loc[LO:HI]
        t = s['turn'].loc[LO:HI]
        diag[n] = dict(avg_gross=round(float(g.mean()), 4),
                       ann_turn=round(float(t.sum() / (len(t) / ANN)), 2),
                       rebalances=int(s['n_dates']))
        print('N=%2d  재밸런스 %d  평균 총노출 %.2f  연 회전 %.1f'
              % (n, s['n_dates'], g.mean(), t.sum() / (len(t) / ANN)))
        if n in TEST:
            lw = s['last_w'].dropna()
            lw = lw[lw.abs() > 1e-9]
            print('   최근 보유 %d종목 총노출 %.3f' % (len(lw), float(lw.abs().sum())))

    chk = perf(series[BASE].loc[LO:HI])
    fz = perf(frozen.loc[LO:HI])
    ok = bool(abs(chk['cagr'] - fz['cagr']) <= 0.005 and abs(chk['mdd'] - fz['mdd']) <= 0.005)
    print('검산 N=10 재구성 %.2f/%.2f  얼린표 %.2f/%.2f  ok %s'
          % (chk['cagr'] * 100, chk['mdd'] * 100, fz['cagr'] * 100, fz['mdd'] * 100, ok))

    series10 = series[BASE].reindex(base_idx).dropna()
    idx = core.index.intersection(series10.index)
    core, s10 = core.loc[idx], series10.loc[idx]

    rows = []
    for n in ALL:
        sv = series[n].reindex(idx).dropna()
        ii = idx.intersection(sv.index)
        p = mixperf(core.loc[ii], sv.loc[ii])
        sp = perf(sv.loc[LO:HI])
        rows.append(dict(n=n, cagr=round(p['cagr'], 6), mdd=round(p['mdd'], 6),
                         calmar=round(p['calmar'], 4), n_days=p['n'],
                         sleeve_cagr=round(sp['cagr'], 6), sleeve_mdd=round(sp['mdd'], 6),
                         sleeve_calmar=round(sp['calmar'], 4), **diag[n]))
        print('N=%2d  포트 %.2f/%.2f Calmar %.3f | 슬리브 %.2f/%.2f'
              % (n, p['cagr'] * 100, p['mdd'] * 100, p['calmar'], sp['cagr'] * 100, sp['mdd'] * 100))

    base_cal = next(d for d in rows if d['n'] == BASE)['calmar']
    mid = idx[len(idx) // 2]

    rng = np.random.default_rng(SEED)
    tests = {}
    for n in TEST:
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
    for n in TEST:
        t = tests[n]
        cand = next(d for d in rows if d['n'] == n)
        good = (cand['calmar'] - base_cal >= 0) and (t['p_boot'] < 0.10) and t['sign_same']
        t['adopt'] = bool(good)
        if good:
            adopt.append(n)
    pick = max(adopt) if adopt else None
    print('조건 통과', adopt)

    by_cagr = max(rows, key=lambda d: d['cagr'])
    print('CAGR 최고 N=%d  %.2f%% (MDD %.2f%%)' % (by_cagr['n'], by_cagr['cagr'] * 100,
                                                  by_cagr['mdd'] * 100))
    seg = dict((str(d['n']), dict(cagr=round(d['cagr'] * 100, 2), mdd=round(d['mdd'] * 100, 2),
                                  calmar=d['calmar'])) for d in rows)
    print(seg)

    res = dict(experiment='C030_sleeve_breadth_odd', grade=None,
               window=[str(LO.date()), str(HI.date())], n_days=len(idx),
               grid=ALL, test=TEST, ref=REF, base=BASE, w_sleeve=W0,
               check=dict(rebuilt=[round(chk['cagr'], 6), round(chk['mdd'], 6)],
                          frozen=[round(fz['cagr'], 6), round(fz['mdd'], 6)], ok=ok),
               rows=rows, tests=tests, base_calmar=base_cal, adopt=adopt,
               cagr_max=dict(n=by_cagr['n'], cagr=by_cagr['cagr'], mdd=by_cagr['mdd'],
                             calmar=by_cagr['calmar']),
               boot=dict(reps=NBOOT, block=BLOCK, seed=SEED),
               verdict=('N=7·9 중 조건 통과 %s' % adopt) if adopt else '7·9 조건 통과 없음',
               purge='등급 없음, 누적 시행 311 유지(슬리브 패밀리 변형 6)',
               note='8 채택 뒤 격자를 6칸으로 넓혔다. p는 보정 없이 보고한다. 상폐 부재 편향은 모든 N에 공통이다.')
    (OUT / 'result.json').write_text(json.dumps(res, indent=1, ensure_ascii=False), encoding='utf-8')
    print('저장 result.json')


if __name__ == '__main__':
    sys.exit(main())
