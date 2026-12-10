#!/usr/bin/env python3
"""C094 코어 게이트가 닫힌 날 1배 숏 다리. 사전등록 projects/coin/prereg.md §C094 (0aef9cb).

규칙:
  a_t = band(w_t) * g_t   (R0131 그대로: w = 9칸 역변동성 가중 x SMA 130~170 비율, band 0.2,
                           g = 1[난이도 7일 성장 > 0] 이면 1, 아니면 0.5)
  f_t = a_t - s * max(0, 1 - a_t)
  n_t = s * max(0, 1 - a_t)                     (숏 명목)
  ret_t = f_{t-1} * r_t + n_{t-1} * fund_t - 5bp * |f_t - f_{t-1}|
판정: 주 칸 s=0.5 에서 dCalmar >= 0.15, dMDD >= 0, p < 0.10, 반쪽 둘 다 > 0. MDE > 0.30 -> 판별 불가.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
RAW = ENG / 'cache' / 'raw'
HERE = Path(__file__).resolve().parent

ANN = 365.0
FEE = 0.0005
BAND = 0.2
VOLS = (20, 30, 60)
TVS = (0.4, 0.5, 0.6)
SMAS = (130, 140, 150, 160, 170)
K_CAP = 1.5
GATE_MULT = 0.5

W = ('2020-01-01', '2026-12-09')
HALF = '2023-06-20'
S_MAIN = 0.5
S_GRID = (0.25, 0.5, 1.0)
BLOCK, REPS, SEED = 20, 2000, 87
D_CALMAR, P_MAX, MDE_LIMIT = 0.15, 0.10, 0.30
BORROW = 0.20


def load_close(p: Path) -> pd.Series:
    d = pd.read_csv(p, parse_dates=['date'], index_col='date')
    return d['close'].astype(float).sort_index()


def build_price():
    src = {'coinbase': load_close(RAW / 'spot_btcusd_coinbase_1d.csv'),
           'binance': load_close(RAW / 'spot_btcusdt_binance_1d.csv')}
    idx = pd.date_range(min(s.index.min() for s in src.values()),
                        max(s.index.max() for s in src.values()), freq='D')
    px = pd.Series(np.nan, index=idx)
    lab = pd.Series('', index=idx)
    for name in ('coinbase', 'binance'):
        s = src[name].reindex(idx)
        px = px.where(s.isna(), s)
        lab = lab.where(s.isna(), name)
    px = px.dropna()
    return px, lab.reindex(px.index)


def ret_splice(px: pd.Series, lab: pd.Series) -> pd.Series:
    r = px.pct_change()
    same = (lab.shift(1) == lab).fillna(False)
    return r.where(same, 0.0).iloc[1:]


def band(w: pd.Series, th: float = BAND) -> pd.Series:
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


def core_alpha(c: pd.Series) -> pd.Series:
    lr = np.log(c).diff()
    vol = {L: lr.rolling(L).std() * np.sqrt(ANN) for L in VOLS}
    ens = sum((c > c.rolling(n).mean()).astype(float).where(c.rolling(n).mean().notna()) for n in SMAS) / 5.0
    raw = sum((tv / vol[L]).clip(upper=K_CAP) for L in VOLS for tv in TVS) / 9.0 * ens
    w = band(raw)
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), c.index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    g = (s.pct_change(7) > 0).reindex(c.index).fillna(False).astype(bool)
    mult = pd.Series(np.where(g > 0, 1.0, GATE_MULT), index=c.index)
    return w * mult


def fund_daily(index: pd.DatetimeIndex) -> pd.Series:
    f = pd.read_csv(RAW / 'um' / 'fr' / 'BTCUSDT.csv', header=None, names=['ts', 'hrs', 'rate'])
    t = pd.to_datetime(f['ts'].astype('int64'), unit='ms')
    s = pd.Series(f['rate'].astype(float).values, index=t).sort_index()
    d = s.groupby(s.index.normalize()).sum()
    return d.reindex(index).fillna(0.0)


def stats(r: pd.Series) -> dict:
    r = r.dropna()
    lvl = (1 + r).cumprod()
    if isinstance(lvl.index, pd.DatetimeIndex):
        days = (lvl.index[-1] - lvl.index[0]).days
    else:
        days = max(len(lvl) - 1, 1)
    cagr = float(lvl.iloc[-1] ** (365.25 / days) - 1)
    mdd = float((lvl / lvl.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-12 else float('nan'),
                n=int(len(r)),
                start=str(lvl.index[0].date()) if isinstance(lvl.index, pd.DatetimeIndex) else '-',
                end=str(lvl.index[-1].date()) if isinstance(lvl.index, pd.DatetimeIndex) else '-')


def mb_boot(a: np.ndarray, b: np.ndarray, reps=REPS, mb=BLOCK, seed=SEED):
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(np.ceil(n / mb))
    d = np.empty(reps)
    for k in range(reps):
        st = rng.integers(0, n - mb + 1, size=nb)
        idx = (st[:, None] + np.arange(mb)[None, :]).ravel()[:n]
        d[k] = stats(pd.Series(a[idx]))['calmar'] - stats(pd.Series(b[idx]))['calmar']
    return float((d <= 0).mean()), d


def judge(test: pd.Series, base: pd.Series, cut: str | None = None) -> dict:
    st, sb = stats(test), stats(base)
    p, d = mb_boot(test.values, base.values)
    c = cut if cut else str(test.index[len(test) // 2].date())
    halves = {}
    for k, (x, y) in {'pre': (test.loc[:c], base.loc[:c]), 'post': (test.loc[c:], base.loc[c:])}.items():
        halves[k] = dict(d=stats(x)['calmar'] - stats(y)['calmar'],
                         test=stats(x), base=stats(y),
                         d_cagr=stats(x)['cagr'] - stats(y)['cagr'],
                         d_mdd=stats(x)['mdd'] - stats(y)['mdd'])
    return dict(test=st, base=sb, d_cagr=st['cagr'] - sb['cagr'], d_mdd=st['mdd'] - sb['mdd'],
                d_calmar=st['calmar'] - sb['calmar'], p=p, mde=float(d.std() * 2.8),
                boot_mean=float(d.mean()), halves=halves)


def book(a: pd.Series, r: pd.Series, fd: pd.Series, s: float, borrow: float | None = None) -> pd.Series:
    short = s * (1.0 - a).clip(lower=0.0)
    f = a - short
    pos, npos = f.shift(1), short.shift(1)
    carry = npos * fd if borrow is None else -npos * borrow / 365.0
    turn = f.diff().abs()
    return (pos * r + carry - FEE * turn).dropna()


def main():
    L, out = [], {}
    px, lab = build_price()
    r = ret_splice(px, lab)
    a = core_alpha(px)
    fd = fund_daily(px.index)
    L.append(f'C094 숏 오버레이. 가격 {px.index[0].date()}~{px.index[-1].date()} ({len(px)}일), 수익 {len(r)}일, '
             f'소스 {lab.value_counts().to_dict()}')

    # 자기검정 1: s=0 기준 책이 공표 r0131_daily.csv 와 같은가
    base = book(a, r, fd, 0.0)
    pub = pd.read_csv(RAW / 'r0131_daily.csv', parse_dates=['date'], index_col='date').iloc[:, 0].astype(float)
    j = base.index.intersection(pub.index)
    L.append(f'  [검정1] 공표 대조: 교집합 {len(j)}일, 평균절대차 {float((base.loc[j]-pub.loc[j]).abs().mean()):.3e}, '
             f'최대차 {float((base.loc[j]-pub.loc[j]).abs().max()):.3e}')

    # 자기검정 2: 표본 안 기준 책 통계 (C086/C089 판 R0131 44.46%/-21.05%/2.1123, 창 끝 2026-12-09)
    sb = stats(base.loc[W[0]:W[1]])
    L.append(f'  [검정2] 기준 책 {W[0]}~{W[1]}: {sb["cagr"]*100:.2f}%/{sb["mdd"]*100:.2f}%/{sb["calmar"]:.4f} '
             f'(C086 판 44.46%/-21.05%/2.1123), n {sb["n"]}')

    # 자기검정 3: 노출·숏 명목 성질
    aw = a.loc[W[0]:W[1]]
    L.append(f'  [검정3] 평균 롱 노출 {float(aw.mean()):.4f}, a=0 인 날 {float((aw<=1e-12).mean()):.4f}, '
             f'a<1 인 날 {float((aw<1).mean()):.4f}, 평균 숏 명목(s=0.5) {float((0.5*(1-aw).clip(lower=0)).mean()):.4f}')
    fw = fd.loc[W[0]:W[1]]
    L.append(f'  [검정4] 펀딩 일합 평균 {float(fw.mean()):.6f} (연 {float(fw.mean())*ANN*100:.2f}%), '
             f'양수 날 비율 {float((fw>0).mean()):.4f}, 결측 {int((fw==0).sum())}일')

    rows = {}
    for s in S_GRID:
        t = book(a, r, fd, s).loc[W[0]:W[1]]
        res = judge(t, base.loc[W[0]:W[1]], HALF)
        rows[f's={s}'] = res
        L.append(f'  s={s}: {res["test"]["cagr"]*100:.2f}%/{res["test"]["mdd"]*100:.2f}%/{res["test"]["calmar"]:.4f} '
                 f'dCal {res["d_calmar"]:+.4f} dCAGR {res["d_cagr"]*100:+.2f}%p dMDD {res["d_mdd"]*100:+.2f}%p '
                 f'p {res["p"]:.4f} MDE {res["mde"]:.4f} 반쪽 {res["halves"]["pre"]["d"]:+.4f}/{res["halves"]["post"]["d"]:+.4f}')

    # 민감도: 고정 차입비용 20%/yr (펀딩 수취 없음)
    t = book(a, r, fd, S_MAIN, borrow=BORROW).loc[W[0]:W[1]]
    sens = judge(t, base.loc[W[0]:W[1]], HALF)
    rows['s=0.5 차입 20%/yr'] = sens
    L.append(f'  민감도 s=0.5 차입 20%/yr: {sens["test"]["cagr"]*100:.2f}%/{sens["test"]["mdd"]*100:.2f}%/{sens["test"]["calmar"]:.4f} '
             f'dCal {sens["d_calmar"]:+.4f} p {sens["p"]:.4f} MDE {sens["mde"]:.4f}')

    # 진단(판정 아님): 숏 다리의 가격 다리와 펀딩 다리 분해
    s = S_MAIN
    short = s * (1.0 - a).clip(lower=0.0)
    npos = short.shift(1)
    price_leg = (-npos * r).loc[W[0]:W[1]]   # 숏은 가격 상승에 손실
    fund_leg = (npos * fd).loc[W[0]:W[1]]
    nn = len(price_leg)
    L.append(f'  진단: 숏 다리 가격 연 {float(price_leg.sum())*ANN/nn*100:+.2f}%, 펀딩 연 {float(fund_leg.sum())*ANN/nn*100:+.2f}%, '
             f'합 연 {float((price_leg+fund_leg).sum())*ANN/nn*100:+.2f}%')
    L.append(f'  진단: a=0 인 날만의 펀딩 수취 누적 {float(((a.shift(1).le(1e-12)).astype(float)*fd).loc[W[0]:W[1]].sum())*100:+.2f}%')
    vol_base = float(base.loc[W[0]:W[1]].std() * np.sqrt(ANN))
    vol_t = float(book(a, r, fd, S_MAIN).loc[W[0]:W[1]].std() * np.sqrt(ANN))
    L.append(f'  진단: 연 변동성 기준 {vol_base*100:.2f}% 대 s=0.5 {vol_t*100:.2f}%, 평균 일수익 차 '
             f'{float((book(a, r, fd, S_MAIN).loc[W[0]:W[1]].mean()-base.loc[W[0]:W[1]].mean())*ANN*100):+.2f}%/yr')
    L.append(f'  진단: 숏 다리 최악 5일 ' + ', '.join(f'{i.date()} {v*100:+.1f}%' for i, v in price_leg.nsmallest(5).items()))

    k = rows[f's={S_MAIN}']
    cond = dict(d_calmar=k['d_calmar'] >= D_CALMAR, d_mdd=k['d_mdd'] >= 0, p=k['p'] < P_MAX,
                h_pre=k['halves']['pre']['d'] > 0, h_post=k['halves']['post']['d'] > 0)
    if k['mde'] > MDE_LIMIT:
        verdict = '판별 불가'
    elif all(cond.values()):
        verdict = '통과'
    else:
        verdict = '미달'
    L.append(f'  조건 {cond}')
    L.append(f'  판정: {verdict} (MDE {k["mde"]:.4f})')

    d = book(a, r, fd, S_MAIN).loc[W[0]:W[1]]
    pd.DataFrame({'base': base.loc[W[0]:W[1]], 's_main': d}).to_csv(HERE / 'daily.csv', index_label='date')

    out = dict(prereg='C094', prereg_commit='0aef9cb', verdict=verdict, cond=cond, rows=rows,
               window=W, half=HALF, fee=FEE, band=BAND, gate_mult=GATE_MULT,
               block=BLOCK, reps=REPS, seed=SEED, n_ret=int(len(r)))
    (HERE / 'run.log').write_text('\n'.join(L) + '\n')
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
