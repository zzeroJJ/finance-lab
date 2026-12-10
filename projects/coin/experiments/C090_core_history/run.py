#!/usr/bin/env python3
"""C090 R0131 코어 규칙의 표본 확장. 사전등록 projects/coin/prereg.md §C090.

규칙(2020년 이후 자료로 정한 그대로, 조정 없음):
  w_t = (1/9) Σ_{L∈20,30,60} Σ_{tv∈0.4,0.5,0.6} min(tv/σ_L, 1.5) × ens_t
  ens_t = (1/5) Σ_{n∈130..170} 1[c_t > SMA_n],  band 0.2 히스테리시스, g_t = 1[Δ7 난이도 > 0]
  f_t = band(w_t) × g_t,  보유 = f.shift(1),  core_ret = 보유×r − 5bp×|Δ보유|
판정: ΔCalmar>0.15, ΔMDD>=0, p<0.10, 반쪽 둘 다 >0, 확장구간 ΔCalmar>0. MDE>0.30 → 판별 불가.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
RAW = ENG / 'cache' / 'raw'
SH = Path('/home/rakazo/shared/finance-lab-data/raw')
HERE = Path(__file__).resolve().parent

ANN = 365.0
FEE = 0.0005
BAND = 0.2
VOLS = (20, 30, 60)
TVS = (0.4, 0.5, 0.6)
SMAS = (130, 140, 150, 160, 170)
K_CAP = 1.5
GATE_MULT = 0.5

W_MAIN = ('2015-07-20', '2026-12-09')
W_EXT = ('2015-07-20', '2019-12-31')
W_IN = ('2020-01-01', '2026-12-09')
HALF = '2021-03-31'
W_BIT = ('2012-02-04', '2026-12-09')   # Bitstamp 2011-08-18 + 170일 워밍업
BLOCK, REPS, SEED = 20, 2000, 87
D_CALMAR, P_MAX, MDE_LIMIT = 0.15, 0.10, 0.30


def load_csv_close(p: Path) -> pd.Series:
    d = pd.read_csv(p, parse_dates=['date'], index_col='date')
    return d['close'].astype(float).sort_index()


def build_price(use_bitstamp: bool):
    """소스 우선순위(늦게 시작한 소스가 유동적): binance > coinbase > bitstamp.
    수익률은 소스 안에서만 계산하고 소스가 바뀌는 첫날은 0. 반환: (가격, 소스라벨)."""
    src = {}
    src['binance'] = load_csv_close(RAW / 'spot_btcusdt_binance_1d.csv')
    src['coinbase'] = load_csv_close(RAW / 'spot_btcusd_coinbase_1d.csv')
    if use_bitstamp:
        b = pd.read_csv(SH / 'btc_spot_bitstamp_1d.csv', parse_dates=['date'], index_col='date')['close'].astype(float)
        src['bitstamp'] = b.sort_index()
    idx = pd.date_range(min(s.index.min() for s in src.values()), max(s.index.max() for s in src.values()), freq='D')
    px = pd.Series(np.nan, index=idx)
    lab = pd.Series('', index=idx)
    for name in ('bitstamp', 'coinbase', 'binance'):
        if name in src:
            s = src[name].reindex(idx)
            px = px.where(s.isna(), s)          # 뒤 소스가 이김
            lab = lab.where(s.isna(), name)
    px = px.dropna()
    lab = lab.reindex(px.index)
    return px, lab


def ret_with_splice(px: pd.Series, lab: pd.Series) -> pd.Series:
    r = px.pct_change()
    same = lab.shift(1) == lab
    r = r.where(same.fillna(False), 0.0)     # 소스 경계일 수익 0
    return r.iloc[1:]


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


def core_weight(c: pd.Series, gate_on: bool) -> pd.Series:
    lr = np.log(c).diff()
    vol = {L: lr.rolling(L).std() * np.sqrt(ANN) for L in VOLS}
    ens = sum((c > c.rolling(n).mean()).astype(float).where(c.rolling(n).mean().notna()) for n in SMAS) / 5.0
    raw = sum((tv / vol[L]).clip(upper=K_CAP) for L in VOLS for tv in TVS) / 9.0 * ens
    w = band(raw)
    if not gate_on:
        return w
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), c.index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    g = (s.pct_change(7) > 0).reindex(c.index).fillna(False).astype(bool).astype(float)
    mult = np.where(g > 0, 1.0, GATE_MULT)
    return w * pd.Series(mult, index=c.index)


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


def judge(core: pd.Series, b0: pd.Series, lo: str, hi: str, half: str | None = None) -> dict:
    c, b = core.loc[lo:hi], b0.loc[lo:hi]
    sc, sb = stats(c), stats(b)
    p, d = mb_boot(c.values, b.values)
    mde = float(d.std() * 2.8)
    h = {}
    cut = half if half is not None else str(c.index[len(c) // 2].date())
    a, z = c.loc[:cut], c.loc[cut:]
    for k, (x, y) in {'pre': (a, b.loc[:cut]), 'post': (z, b.loc[cut:])}.items():
        h[k] = dict(d=stats(x)['calmar'] - stats(y)['calmar'],
                    core=stats(x), b0=stats(y))
    return dict(core=sc, b0=sb, d_cagr=sc['cagr'] - sb['cagr'], d_mdd=sc['mdd'] - sb['mdd'],
                d_calmar=sc['calmar'] - sb['calmar'], p=p, mde=mde, halves=h)


def main():
    out, L = {}, []
    px, lab = build_price(use_bitstamp=True)
    r = ret_with_splice(px, lab)
    L.append(f'C090 코어 규칙 표본 확장. 가격 {px.index[0].date()}~{px.index[-1].date()} ({len(px)}일), 수익 {len(r)}일')
    L.append(f'  소스 라벨 분포: {lab.value_counts().to_dict()}')

    gate = core_weight(px, gate_on=True)
    gate_off = core_weight(px, gate_on=False)

    def book(w):
        pos = w.shift(1)
        turn = pos.diff().abs().fillna(0.0)
        return (pos * r - FEE * turn).dropna()

    core = book(gate)
    core_off = book(gate_off)
    b0 = r.copy()

    # 자기검정 1: 표본 안(2020~) 바이앤홀드가 공표 B0 와 같은가
    s_b0 = stats(b0.loc[W_IN[0]:W_IN[1]])
    L.append(f'  [검정1] 표본 안 B0 {s_b0["cagr"]*100:.2f}%/{s_b0["mdd"]*100:.2f}% '
             f'(공표 2020-01-06~2026-12-09 30.84%/−76.63%, 2020-01-01~2026-12-09 C087 판 32.03%/−76.63%)')

    # 자기검정 2: 표본 안 코어가 엔진 경로 재구성과 같은가
    c_b = load_csv_close(RAW / 'spot_btcusdt_binance_1d.csv')
    g_b = core_weight(c_b, gate_on=True)
    rb = c_b.pct_change()
    pos_b = g_b.shift(1)
    core_b = (pos_b * rb - FEE * pos_b.diff().abs().fillna(0.0)).dropna()
    a = core_b.loc['2020-01-01':'2026-12-09']
    b = core.loc['2020-01-01':'2026-12-09']
    j = a.index.intersection(b.index)
    L.append(f'  [검정2] 표본 안 코어 대조: 교집합 {len(j)}일, 최대차 {float((a.loc[j]-b.loc[j]).abs().max()):.3e}, '
             f'상관 {float(a.loc[j].corr(b.loc[j])):.9f}')

    # 자기검정 3: 게이트 발동 비율·flat 대조
    L.append(f'  [검정3] 난이도 게이트 켬 비율 {float(gate.loc[W_IN[0]:W_IN[1]].gt(0).mean()):.4f} '
             f'(표본 안), 평균 목표노출 {float(gate.loc[W_IN[0]:W_IN[1]].mean()):.4f}, '
             f'게이트 끔 평균 {float(gate_off.loc[W_IN[0]:W_IN[1]].mean()):.4f}')

    rows = {}
    grids = [('주: 게이트 켬', core, W_MAIN), ('민감도1: 게이트 끔', core_off, W_MAIN),
             ('민감도2: Bitstamp 2011 확장', core, W_BIT)]
    for name, ser, (lo, hi) in grids:
        res = judge(ser, b0, lo, hi, HALF if lo == W_MAIN[0] and hi == W_MAIN[1] else None)
        rows[name] = res
        L.append(f'  {name} [{lo}~{hi}]')
        L.append(f'    코어 {res["core"]["cagr"]*100:.2f}%/{res["core"]["mdd"]*100:.2f}%/{res["core"]["calmar"]:.4f}  '
                 f'B0 {res["b0"]["cagr"]*100:.2f}%/{res["b0"]["mdd"]*100:.2f}%/{res["b0"]["calmar"]:.4f}')
        L.append(f'    ΔCAGR {res["d_cagr"]*100:+.2f}%p  ΔMDD {res["d_mdd"]*100:+.2f}%p  ΔCalmar {res["d_calmar"]:+.4f}  '
                 f'p {res["p"]:.4f}  MDE {res["mde"]:.4f}')
        cut = HALF if (lo == W_MAIN[0] and hi == W_MAIN[1]) else '창 중앙'
        L.append(f'    반쪽({cut}) ΔCalmar {res["halves"]["pre"]["d"]:+.4f} / {res["halves"]["post"]["d"]:+.4f}')

    # 확장 구간(판정 보조 조건)
    ext = judge(core, b0, *W_EXT, None)
    rows['확장구간'] = ext
    L.append(f'  확장구간 [{W_EXT[0]}~{W_EXT[1]}] 코어 {ext["core"]["cagr"]*100:.2f}%/{ext["core"]["mdd"]*100:.2f}%/{ext["core"]["calmar"]:.4f}  '
             f'B0 {ext["b0"]["cagr"]*100:.2f}%/{ext["b0"]["mdd"]*100:.2f}%/{ext["b0"]["calmar"]:.4f}  '
             f'ΔCalmar {ext["d_calmar"]:+.4f} p {ext["p"]:.4f} MDE {ext["mde"]:.4f}')
    ins = judge(core, b0, *W_IN, HALF)
    rows['표본안'] = ins
    L.append(f'  표본 안 [{W_IN[0]}~{W_IN[1]}] 코어 {ins["core"]["cagr"]*100:.2f}%/{ins["core"]["mdd"]*100:.2f}%/{ins["core"]["calmar"]:.4f} '
             f'대 B0 ΔCalmar {ins["d_calmar"]:+.4f}')

    # 연도별(판정 아님)
    yr = []
    for y, seg in r.groupby(r.index.year):
        if len(seg) < 60:
            continue
        yr.append(dict(year=int(y), core=float((1 + core.reindex(seg.index).fillna(0)).prod() - 1),
                       b0=float((1 + seg).prod() - 1)))
    L.append('  연도별 코어/바이앤홀드: ' + ', '.join(f'{x["year"]} {x["core"]*100:+.1f}/{x["b0"]*100:+.1f}%' for x in yr))

    k = rows['주: 게이트 켬']
    cond = dict(d_calmar=k['d_calmar'] > D_CALMAR, d_mdd=k['d_mdd'] >= 0, p=k['p'] < P_MAX,
                h_pre=k['halves']['pre']['d'] > 0, h_post=k['halves']['post']['d'] > 0,
                ext=ext['d_calmar'] > 0)
    if k['mde'] > MDE_LIMIT:
        verdict = '판별 불가'
    elif all(cond.values()):
        verdict = '통과'
    else:
        verdict = '미달'
    L.append(f'  조건 {cond}')
    L.append(f'  판정: {verdict} (대표칸 MDE {k["mde"]:.4f} {">" if k["mde"]>MDE_LIMIT else "≤"} {MDE_LIMIT})')

    res = dict(prereg='C090', verdict=verdict, cond=cond, rows=rows, yearly=yr,
               fee=FEE, band=BAND, gate_mult=GATE_MULT, block=BLOCK, reps=REPS, seed=SEED,
               price_sha=hashlib.sha256((SH / 'btc_spot_bitstamp_1d.csv').read_bytes()).hexdigest()[:16],
               n_price=len(px), n_ret=len(r))
    (HERE / 'run.log').write_text('\n'.join(L) + '\n')
    (HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
