#!/usr/bin/env python3
"""C095 판정 통계량 검정력 감사. 사전등록 projects/coin/prereg.md §C095 (e0e8850).

코어 노출 f(C090 규칙 그대로)를 원형 이동 k 로 돌린 경로를 귀무로 두고,
네 통계량(ΔCalmar, ΔCAGR, ΔMDD, ln Calmar 비)의 MDE_s = 2.8×SD_귀무 와
검출 여유 R_s = |C090 관측 효과| / MDE_s 를 잰다.

판정: (a) R_s >= 1.0, (b) 귀무 기각률 <= 10% (1.96×SD 문턱), (c) 두 창에서 R 순위 1위가 같은 통계량.
등급 없음. 과거 판정 재판정 없음. 새 자료 없음. 수치만.
"""
from __future__ import annotations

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
N_PLACEBO, SEED = 200, 20261210
R_MIN, REJ_MAX = 1.0, 0.10
STATS = ('d_calmar', 'd_cagr', 'd_mdd', 'ln_ratio')


def load_csv_close(p: Path) -> pd.Series:
    d = pd.read_csv(p, parse_dates=['date'], index_col='date')
    return d['close'].astype(float).sort_index()


def build_price(use_bitstamp: bool = True):
    src = {'binance': load_csv_close(RAW / 'spot_btcusdt_binance_1d.csv'),
           'coinbase': load_csv_close(RAW / 'spot_btcusd_coinbase_1d.csv')}
    if use_bitstamp:
        b = pd.read_csv(SH / 'btc_spot_bitstamp_1d.csv', parse_dates=['date'], index_col='date')['close'].astype(float)
        src['bitstamp'] = b.sort_index()
    idx = pd.date_range(min(s.index.min() for s in src.values()), max(s.index.max() for s in src.values()), freq='D')
    px = pd.Series(np.nan, index=idx)
    lab = pd.Series('', index=idx)
    for name in ('bitstamp', 'coinbase', 'binance'):
        if name in src:
            s = src[name].reindex(idx)
            px = px.where(s.isna(), s)
            lab = lab.where(s.isna(), name)
    px = px.dropna()
    return px, lab.reindex(px.index)


def ret_with_splice(px, lab):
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


def core_weight(c: pd.Series) -> pd.Series:
    lr = np.log(c).diff()
    vol = {L: lr.rolling(L).std() * np.sqrt(ANN) for L in VOLS}
    ens = sum((c > c.rolling(n).mean()).astype(float).where(c.rolling(n).mean().notna()) for n in SMAS) / 5.0
    raw = sum((tv / vol[L]).clip(upper=K_CAP) for L in VOLS for tv in TVS) / 9.0 * ens
    w = band(raw)
    d = pd.read_csv(RAW / 'btc_difficulty.csv', header=None, names=['date', 'value'])
    s = pd.Series(d['value'].astype(float).values, pd.to_datetime(d['date'])).sort_index()
    grid = pd.date_range(s.index.min(), c.index.max(), freq='D')
    s = s.reindex(grid).ffill().shift(1)
    g = (s.pct_change(7) > 0).reindex(c.index).fillna(False).astype(float)
    return w * pd.Series(np.where(g > 0, 1.0, GATE_MULT), index=c.index)


def stats(r: pd.Series) -> dict:
    r = pd.Series(r).dropna()
    lvl = (1 + r).cumprod()
    days = (lvl.index[-1] - lvl.index[0]).days if isinstance(lvl.index, pd.DatetimeIndex) else max(len(lvl) - 1, 1)
    cagr = float(lvl.iloc[-1] ** (365.25 / days) - 1)
    mdd = float((lvl / lvl.cummax() - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-12 else float('nan'), n=int(len(r)),
                start=str(lvl.index[0].date()) if isinstance(lvl.index, pd.DatetimeIndex) else '-',
                end=str(lvl.index[-1].date()) if isinstance(lvl.index, pd.DatetimeIndex) else '-')


def book(w: pd.Series, r: pd.Series) -> pd.Series:
    pos = w.shift(1)
    return (pos * r - FEE * pos.diff().abs().fillna(0.0)).dropna()


def diff_stats(a: pd.Series, b: pd.Series) -> dict:
    sa, sb = stats(a), stats(b)
    return dict(d_calmar=sa['calmar'] - sb['calmar'], d_cagr=sa['cagr'] - sb['cagr'],
                d_mdd=sa['mdd'] - sb['mdd'],
                ln_ratio=float(np.log(sa['calmar'] / sb['calmar'])) if sa['calmar'] > 0 and sb['calmar'] > 0 else float('nan'),
                core=sa, b0=sb)


def audit(f: pd.Series, r: pd.Series, lo: str, hi: str, tag: str) -> dict:
    """한 창에서 관측 효과와 귀무 분포(원형 이동 200개)로 통계량별 R·기각률."""
    rr = r.loc[lo:hi]
    ff = f.loc[lo:hi]
    obs = diff_stats(book(ff, rr), rr)
    T = len(ff)
    rng = np.random.default_rng(SEED)
    ks = rng.choice(np.arange(1, T), size=N_PLACEBO, replace=False)
    draws = {s: [] for s in STATS}
    for k in ks:
        g = pd.Series(np.roll(ff.values, int(k)), index=ff.index)
        d = diff_stats(book(g, rr), rr)
        for s in STATS:
            draws[s].append(d[s])
    rows = {}
    for s in STATS:
        arr = np.array(draws[s], dtype=float)
        sd = float(np.nanstd(arr, ddof=1))
        mde = 2.8 * sd
        eff = abs(obs[s])
        thr = 1.96 * sd
        rej = float(np.nanmean(np.abs(arr) > thr))
        # 분할 검정(민감도): 앞 100개로 SD, 뒤 100개로 기각률
        sd_a = float(np.nanstd(arr[:100], ddof=1))
        rej_b = float(np.nanmean(np.abs(arr[100:]) > 1.96 * sd_a))
        rows[s] = dict(effect=eff, placebo_sd=sd, mde=mde, R=eff / mde if mde > 0 else float('inf'),
                       reject_rate=rej, reject_rate_split=rej_b, placebo_mean=float(np.nanmean(arr)),
                       placebo_p5=float(np.nanpercentile(arr, 5)), placebo_p95=float(np.nanpercentile(arr, 95)))
    rank = sorted(rows, key=lambda s: -rows[s]['R'])
    return dict(window=tag, lo=lo, hi=hi, n_days=int(obs['core']['n']), obs=obs,
                obs_effect={s: obs[s] for s in STATS}, stats=rows, rank=rank)


def main():
    out, L = {}, []
    px, lab = build_price(True)
    r = ret_with_splice(px, lab)
    L.append(f'가격 {px.index[0].date()}~{px.index[-1].date()} ({len(px)}일), 수익 {len(r)}일, 소스 {lab.value_counts().to_dict()}')
    f = core_weight(px)

    core = book(f, r)
    b0 = r.copy()
    s_core = stats(core.loc[W_MAIN[0]:W_MAIN[1]])
    s_b0 = stats(b0.loc[W_MAIN[0]:W_MAIN[1]])
    L.append(f'[검정1] 전체 창 코어 {s_core["cagr"]*100:.2f}%/{s_core["mdd"]*100:.2f}%/{s_core["calmar"]:.4f} '
             f'대 B0 {s_b0["cagr"]*100:.2f}%/{s_b0["mdd"]*100:.2f}%/{s_b0["calmar"]:.4f} '
             f'(C090 재현 목표 58.40/−33.74/1.7309 대 58.05/−83.19/0.6978)')

    # 자기검정 2: 귀무 경로가 평균 노출을 보존하는가, k=0 이면 관측과 같은가
    g0 = pd.Series(f.values, index=f.index)
    d0 = diff_stats(book(g0, r.loc[W_MAIN[0]:W_MAIN[1]]), r.loc[W_MAIN[0]:W_MAIN[1]])
    L.append(f'[검정2] k=0 항등: ΔCalmar {d0["d_calmar"]:+.4f} (이론 0)')

    out['main'] = audit(f, r, *W_MAIN, 'full')
    out['ext'] = audit(f, r, *W_EXT, 'ext')

    for tag, key in (('전체 2015-07-20~2026-12-09', 'main'), ('확장 구간 2015-07-20~2019-12-31', 'ext')):
        a = out[key]
        L.append(f'--- {tag} ({a["n_days"]}일) ---')
        for s in STATS:
            v = a['stats'][s]
            L.append(f'  {s:9s} 효과 {v["effect"]:+.4f}  귀무SD {v["placebo_sd"]:.4f}  MDE {v["mde"]:.4f}  '
                     f'R {v["R"]:.2f}  기각률 {v["reject_rate"]*100:.1f}% (분할 {v["reject_rate_split"]*100:.1f}%)')
        L.append(f'  R 순위: {a["rank"]}')

    # 판정
    good = []
    for s in STATS:
        m, e = out['main']['stats'][s], out['ext']['stats'][s]
        if m['R'] >= R_MIN and m['reject_rate'] <= REJ_MAX and out['main']['rank'][0] == out['ext']['rank'][0] == s:
            good.append(s)
    out['pass_stats'] = good
    out['top_main'] = out['main']['rank'][0]
    out['top_ext'] = out['ext']['rank'][0]
    out['verdict'] = 'pass' if good else 'fail'
    L.append(f'판정: {out["verdict"]} 통과 통계량 {good} '
             f'(전체 1위 {out["top_main"]}, 확장 1위 {out["top_ext"]})')

    # 참고: C090 이 쓴 블록 부트스트랩 MDE 대조(같은 창, 2.8×SD)
    rng = np.random.default_rng(87)
    a, b = core.loc[W_MAIN[0]:W_MAIN[1]].values, b0.loc[W_MAIN[0]:W_MAIN[1]].values
    n, mb = len(a), 20
    nb = int(np.ceil(n / mb))
    d = np.empty(2000)
    for i in range(2000):
        st = rng.integers(0, n - mb + 1, size=nb)
        idx = (st[:, None] + np.arange(mb)[None, :]).ravel()[:n]
        d[i] = stats(pd.Series(a[idx]))['calmar'] - stats(pd.Series(b[idx]))['calmar']
    out['boot_calmar_mde_28sd'] = float(d.std() * 2.8)
    out['boot_calmar_p'] = float((d <= 0).mean())
    L.append(f'참고: C090 식 블록 부트스트랩 ΔCalmar MDE 2.8×SD {out["boot_calmar_mde_28sd"]:.4f}, p {out["boot_calmar_p"]:.4f} '
             f'(C090 보고 1.4529 / 0.0475)')

    (HERE / 'run.log').write_text('\n'.join(L) + '\n')
    (HERE / 'result.json').write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    print('\n'.join(L))


if __name__ == '__main__':
    main()
