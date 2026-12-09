"""R0131 을 원자료에서 다시 계산한다: 코어 + 알트 슬리브.

  python sleeve.py            계산해서 cache/computed/ 에 쓴다
  python sleeve.py --quiet    요약만 적게

읽는 것: cache/raw/spot_btcusdt_binance_1d.csv, cache/raw/btc_difficulty.csv,
        cache/raw/um/kl/*.csv (일별 종가·거래대금), cache/raw/um/fr/*.csv (펀딩)
쓰는 것: cache/computed/r0131_daily.csv (date,0)
        cache/computed/sleeve_positions_1y.csv (date,ticker,w)  슬리브 목표, 최근 1년
        cache/computed/sleeve_latest.csv (ticker,side,w,share)
        cache/computed/summary.json

코어와 슬리브는 서로 독립이다. 슬리브 배율 k 는 슬리브 자기 수익의 60일 변동성으로만 정한다.
코어는 BTC 종가의 w29(변동성·SMA 비율, 0.2 밴드)에 난이도 7일 게이트(하루 미룸)를 곱한다.
"""
import json
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

import config as C

HERE = Path(__file__).resolve().parent
RAW = HERE / 'cache' / 'raw'
OUT = HERE / 'cache' / 'computed'
QUIET = '--quiet' in sys.argv
EXCL = re.compile(C.EXCL_RE)


def step(m):
    if not QUIET:
        print(m, flush=True)


def panels():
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
    F = {}
    for f in sorted((RAW / 'um' / 'fr').glob('*.csv')):
        sym = f.stem
        if sym not in P['close'].columns:
            continue
        d = pd.read_csv(f, header=None)
        t = pd.to_numeric(d[0], errors='coerce')
        d = d[t.notna()]
        idx = pd.to_datetime(t[t.notna()].astype('int64'), unit='ms').dt.floor('D')
        F[sym] = pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum()
    P['fund'] = pd.DataFrame(F).reindex(P['close'].index)
    _idx = P['close'].index
    step(f'패널 {len(_idx)}행 x {P["close"].shape[1]}종목  '
         f'{_idx[0].date()}~{_idx[-1].date()} (달력 {(_idx[-1] - _idx[0]).days}일)')
    return P


def sleeve(P, n, min_hist=60):
    close, qv = P['close'], P['qv']
    ret = close.pct_change(fill_method=None)
    age = close.notna().cumsum()
    qv30 = qv.rolling(30, min_periods=20).mean()
    vol30 = np.log(close).diff().rolling(30, min_periods=20).std()
    mom = close / close.shift(C.LOOKBACK) - 1
    days = close.index[(close.index >= pd.Timestamp('2020-01-01'))
                       & (close.index.day_of_week == C.WEEKDAY)]
    W = {}
    for t in days:
        ok = (age.loc[t] >= C.MIN_AGE) & close.loc[t].notna()
        liq = qv30.loc[t][ok].dropna().nlargest(C.TOPLIQ).index
        sc = mom.loc[t].reindex(liq).dropna()
        if len(sc) < 2 * n:
            continue
        sc = sc.sort_values()
        lo, hi = sc.index[:n], sc.index[-n:]
        w = pd.Series(0.0, index=close.columns)
        iv = 1 / vol30.loc[t, hi]
        w[hi] = iv / iv.sum()
        iv = 1 / vol30.loc[t, lo]
        w[lo] = -iv / iv.sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(close.index).ffill().fillna(0)
    base = (Wd.shift() * ret.fillna(0)).sum(axis=1)
    k = pd.Series(np.nan, index=close.index)
    for t in W:
        h = base.loc[:t].iloc[-60:]
        s = h.std() * np.sqrt(C.ANN)
        k[t] = np.clip(C.VOL_TARGET / s, 0, C.K_CAP) if len(h) >= min_hist and s > 0 else 1.0
    k = k.ffill().fillna(0)
    Wf = Wd.mul(k, axis=0)
    turn = Wf.diff().abs().sum(axis=1).fillna(0)
    wh = Wf.shift().fillna(0)
    raw = (wh * ret.fillna(0)).sum(axis=1)
    fund = (wh * P['fund'].fillna(0)).sum(axis=1)
    r = raw - turn.shift().fillna(0) * C.FEE - fund
    return r, Wf, k


def band(w, th=C.BAND):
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


def sma(s, n):
    return s.rolling(n).mean()


def w29(c):
    vol = {L: np.log(c).diff().rolling(L).std() * np.sqrt(C.ANN) for L in C.VOL_WINDOWS}
    ens = sum((c > sma(c, n)).astype(float).where(sma(c, n).notna())
              for n in C.SMA_WINDOWS) / len(C.SMA_WINDOWS)
    raw = sum((tv / vol[L]).clip(upper=1.5)
              for L in C.VOL_WINDOWS for tv in C.TV) / (len(C.VOL_WINDOWS) * len(C.TV)) * ens
    return band(raw)


def diff_gate(index):
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(C.GATE_CHAIN)
    return (s.pct_change(C.DIFF_LOOKBACK) > 0).reindex(index).fillna(False).astype(bool)


def core_series():
    c = pd.read_csv(RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'],
                    index_col='date').close.astype(float).sort_index()
    gate = diff_gate(c.index)
    target = w29(c) * pd.Series(np.where(gate, 1.0, 0.5), c.index)
    held = target.shift(1)
    fee = held.diff().abs().fillna(0) * C.FEE
    r = held * c.pct_change(fill_method=None) - fee
    return c, target, held, r


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    years = len(r) / C.ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    mdd = float((eq / eq.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd else float('nan'),
                n=len(r), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def main():
    P = panels()
    n_sym = int(P['close'].shape[1])
    span = (P['close'].index[-1] - P['close'].index[0]).days
    if n_sym < 50:
        print(f'선물 패널이 {n_sym}종목뿐이라 슬리브를 다시 계산하지 않는다.')
        print('  fetch.py 로 종목을 먼저 받아야 한다(3~5분). 동봉 계열을 그대로 쓴다.')
        return 0
    cover = int((P['close'].notna().sum() >= 400).sum())   # 400일 이상 관측이 있는 종목
    # 긴/짧은 판정은 지수 폭이 아니라 날짜별로 쓸 수 있는 종목 수로 한다.
    # 지수 폭으로 보면 BTC 하나만 길어도 긴 패널로 넘어간다(2026-12-01에 밟은 버그).
    age = P['close'].notna().cumsum()
    dates = P['close'].index[(P['close'].index >= pd.Timestamp('2020-01-01'))
                             & (P['close'].index.day_of_week == C.WEEKDAY)]
    eligible = [int(((age.loc[t] >= C.MIN_AGE) & P['close'].loc[t].notna()).sum())
                for t in dates]
    med = float(pd.Series(eligible).median()) if eligible else 0.0
    deep = P['close'].index[0] <= pd.Timestamp('2020-01-01') and med >= 2 * C.N_SLEEVE
    if not deep:
        # 얕은 패널에서는 아무것도 쓰지 않는다. 쓰면 검증된 보유 목록이 덮인다.
        print(f"패널이 얕다: {P['close'].index[0].date()}~{P['close'].index[-1].date()} "
              f"되짚기 날짜별 쓸 수 있는 종목 중앙값 {med:.0f}종목(필요 {2 * C.N_SLEEVE}), "
              f"400일 이상 관측 {cover}/{n_sym}종목.")
        print('  보유 목록도 성과 계열도 쓰지 않고 그대로 둔다. 긴 패널을 받아야 한다.')
        return 0
    with_series = '--series' in sys.argv or '--live' in sys.argv
    sv, Wf, k = sleeve(P, C.N_SLEEVE, min_hist=60)

    # 슬리브 보유: 최근 1년, 목표 비중(슬리브 자본 대비)
    end = Wf.index[-1]
    lo = end - pd.Timedelta(days=370)
    rows = []
    for t, row in Wf.loc[(Wf.index > lo) & (Wf.index <= end)].iterrows():
        nz = row[row.abs() > 1e-9]
        for tick, v in nz.items():
            rows.append(dict(date=t.date(), ticker=tick, w=round(float(v), 6)))
    pos = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    pos.to_csv(OUT / 'sleeve_positions_1y.csv', index=False)

    last = Wf.loc[end]
    nz = last[last.abs() > 1e-9].sort_values()
    gross = float(nz.abs().sum())
    lat = pd.DataFrame([dict(ticker=t.replace('USDT', ''), side='long' if v > 0 else 'short',
                             w=round(float(v), 6), share=round(float(abs(v) / gross), 6))
                        for t, v in nz.items()])
    lat.to_csv(OUT / 'sleeve_latest.csv', index=False, float_format='%.6f')

    summ = dict(n=C.N_SLEEVE, w=C.W_SLEEVE, sleeve_end=str(end.date()),
                sleeve_gross=round(gross, 4), k=round(float(k.loc[end]), 4),
                names=int(len(nz)), panel_days=int(span),
                panel_rows=int(P['close'].shape[0]),
                panel=[str(P['close'].index[0].date()), str(P['close'].index[-1].date())],
                symbols=int(P['close'].shape[1]), cover400=cover,
                note='긴 패널: 보유 목록을 새로 낸다' +
                     ('  성과 계열도 다시 낸다(--series)' if with_series else
                      '  성과 계열(cache/raw/r0131_daily.csv)은 공표본 그대로 둔다'))
    print(f"슬리브 끝 {end.date()}  총노출 {gross:.6f}  배율 k {float(k.loc[end]):.4f}  "
          f"종목 {len(nz)}  (패널 {P['close'].shape[0]}행, 달력 {span}일, {n_sym}종목)")
    for t, v in nz.items():
        print(f"  {t.replace('USDT', ''):10s} {v:+.6f}  책 기준 {C.W_SLEEVE * v:+.6f}")

    if with_series:
        c, target, held, core = core_series()
        idx = core.dropna().index.intersection(sv.dropna().index)
        r = (C.W_CORE * core.loc[idx] + C.W_SLEEVE * sv.loc[idx]).dropna()
        p = perf(r)
        r.rename('0').to_csv(OUT / 'r0131_daily.csv', index_label='date', float_format='%.10g')
        summ.update(r0131=p, sleeve=perf(sv), core=perf(core.loc[idx]))
        print(f"R0131  {p['start']}~{p['end']}  CAGR {p['cagr'] * 100:.2f}%  "
              f"MDD {p['mdd'] * 100:.2f}%  Calmar {p['calmar']:.2f}  n {p['n']}")
        print(f"  슬리브 단독 {summ['sleeve']['cagr'] * 100:.2f}%/{summ['sleeve']['mdd'] * 100:.2f}%"
              f"   코어 단독 {summ['core']['cagr'] * 100:.2f}%/{summ['core']['mdd'] * 100:.2f}%")
    else:
        print('  성과 계열은 쓰지 않았다(공표본 cache/raw/r0131_daily.csv 유지). 다시 내려면 --series.')

    (OUT / 'summary.json').write_text(json.dumps(summ, indent=1, ensure_ascii=False),
                                      encoding='utf-8')
    print(f'저장 {OUT.relative_to(HERE)}/sleeve_positions_1y.csv')
    return 0


if __name__ == '__main__':
    sys.exit(main())
