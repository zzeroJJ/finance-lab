#!/usr/bin/env python3
"""C034 — 변동성 타깃 조절기가 같은 평균 노출 상수배율을 이기는가.

사전등록: projects/coin/prereg.md §C034 (커밋 1fd35da). 이 스크립트는 그 정의만 쓴다.

- 계열: cache/raw/r0131_daily.csv (공표 R0131 일별 수익)
- f_t = min(1, σ*_t / σ̂_t), σ̂ = W일 실현변동 연율, σ* = 확장 중앙값(최소 60), 오프셋 1일
- r^m_t = f_{t-1} r_t - 5bp |f_{t-1} - f_{t-2}|
- 대조 r^c: c_t = f의 확장 평균(최소 60), 같은 오프셋·같은 비용
"""
import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path('/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw/r0131_daily.csv')
OUT = Path(__file__).resolve().parent

W_GRID = [10, 20, 60]
MIN_OBS = 60
COST = 5e-4
BLOCK = 20
BOOT = 5000
SEED = 20261202
DELTA_THRESH = 0.20
P_THRESH = 0.10


def load():
    df = pd.read_csv(RAW)
    df.columns = ['date', 'r']
    df['date'] = pd.to_datetime(df['date'])
    df = df.dropna().sort_values('date').reset_index(drop=True)
    return df


def perf(r, dates):
    """CAGR(달력일/365.25), MDD(일별), Calmar. 첫날 하루 전에 1.0 을 둔다."""
    idx = np.concatenate([[1.0], np.cumprod(1.0 + r)])
    n_days = int((dates[-1] - dates[0]) / np.timedelta64(1, 'D')) + 2  # base 행 포함
    cagr = idx[-1] ** (365.25 / n_days) - 1.0
    peak = np.maximum.accumulate(idx)
    mdd = float((idx / peak - 1.0).min())
    calmar = cagr / abs(mdd) if mdd < 0 else float('nan')
    return dict(cagr=float(cagr), mdd=mdd, calmar=float(calmar), n_days=int(n_days))


def exposure_path(r, w):
    s = pd.Series(r)
    vol = s.rolling(w, min_periods=w).std(ddof=1) * math.sqrt(365.0)
    star = vol.expanding(min_periods=MIN_OBS).median()
    f = (star / vol).clip(lower=0.0, upper=1.0)
    return f.to_numpy()


def apply_exposure(r, f):
    """f 는 t일까지의 정보. t+1일 수익에 걸고, 노출 변화에 5bp."""
    n = len(r)
    f_applied = np.concatenate([[np.nan], f[:-1]])
    prev = np.concatenate([[np.nan, np.nan], f[:-2]])
    turn = np.abs(f_applied - prev)
    turn = np.where(np.isnan(turn), 0.0, turn)
    rm = np.where(np.isnan(f_applied), 0.0, f_applied * r) - COST * turn
    return rm, f_applied, turn


def control_from_f(r, f):
    n = len(r)
    c = pd.Series(f).expanding(min_periods=MIN_OBS).mean().to_numpy()
    c_applied = np.concatenate([[np.nan], c[:-1]])
    prev = np.concatenate([[np.nan, np.nan], c[:-2]])
    turn = np.abs(c_applied - prev)
    turn = np.where(np.isnan(turn), 0.0, turn)
    rc = np.where(np.isnan(c_applied), 0.0, c_applied * r) - COST * turn
    return rc, c_applied


def block_bootstrap_delta(rm, rc, dates):
    rng = np.random.default_rng(SEED)
    n = len(rm)
    nblocks = int(math.ceil(n / BLOCK))
    out = np.empty(BOOT)
    base = perf(rm, dates)
    base_c = perf(rc, dates)
    d0 = base['calmar'] - base_c['calmar']
    for i in range(BOOT):
        starts = rng.integers(0, max(1, n - BLOCK + 1), nblocks)
        idx = np.concatenate([np.arange(s, min(s + BLOCK, n)) for s in starts])[:n]
        a = perf(rm[idx], dates)
        b = perf(rc[idx], dates)
        out[i] = a['calmar'] - b['calmar']
    p = float((out <= 0).mean())
    return d0, p, float(np.percentile(out, 5)), float(np.percentile(out, 95))


def main():
    df = load()
    r = df['r'].to_numpy()
    dates = df['date'].to_numpy()

    base = perf(r, dates)
    print(f'검산 R0131  CAGR {base["cagr"]*100:.2f}%  MDD {base["mdd"]*100:.2f}%  '
          f'Calmar {base["calmar"]:.3f}  n_days {base["n_days"]}')

    half = len(r) // 2
    res = {'book': {'name': 'R0131', **base}, 'grid': W_GRID, 'windows': {},
           'threshold_delta_calmar': DELTA_THRESH, 'threshold_p': P_THRESH,
           'bootstrap': {'block': BLOCK, 'reps': BOOT, 'seed': SEED},
           'start': str(pd.Timestamp(dates[0]).date()), 'end': str(pd.Timestamp(dates[-1]).date())}

    fpaths = {}
    for w in W_GRID:
        f = exposure_path(r, w)
        fpaths[w] = f
        rm, fa, turn = apply_exposure(r, f)
        rc, ca = control_from_f(r, f)
        m = perf(rm, dates)
        c = perf(rc, dates)
        d, p, lo, hi = block_bootstrap_delta(rm, rc, dates)
        dh = (perf(rm[:half], dates[:half])['calmar'] - perf(rc[:half], dates[:half])['calmar'],
              perf(rm[half:], dates[half:])['calmar'] - perf(rc[half:], dates[half:])['calmar'])
        res['windows'][f'W{w}'] = {
            'managed': m, 'control': c, 'unmanaged': base,
            'delta_calmar': d, 'p_boot': p, 'ci5': lo, 'ci95': hi,
            'delta_halves': {'first': float(dh[0]), 'second': float(dh[1])},
            'avg_exposure': float(np.nanmean(fa)), 'avg_exposure_sd': float(np.nanstd(fa)),
            'avg_control': float(np.nanmean(ca)),
            'annual_turnover': float(np.nansum(turn) / (len(r) / 365.25)),
            'gate_a': bool(d >= DELTA_THRESH), 'gate_b': bool(p < P_THRESH),
            'gate_c': bool(dh[0] * dh[1] > 0),
        }
        ok = d >= DELTA_THRESH and p < P_THRESH and dh[0] * dh[1] > 0
        print(f'W{w:>3}  관리 CAGR {m["cagr"]*100:6.2f}% MDD {m["mdd"]*100:6.2f}% Calmar {m["calmar"]:.3f} | '
              f'상수배율 {c["cagr"]*100:6.2f}% {c["mdd"]*100:6.2f}% {c["calmar"]:.3f} | '
              f'Δ {d:+.3f} p {p:.4f} 반쪽 {dh[0]:+.3f}/{dh[1]:+.3f} 노출 {np.nanmean(fa):.3f} '
              f'{"채택" if ok else "미달"}')

    # 유효 시험 수: 세 f 의 상관
    ff = pd.DataFrame({f'W{w}': fpaths[w] for w in W_GRID}).dropna()
    corr = ff.corr()
    res['f_corr'] = corr.round(4).to_dict()
    ev = 1.0 + (1 - corr.values[np.triu_indices(len(W_GRID), 1)].mean()) * (len(W_GRID) - 1)
    res['n_eff_f'] = float(ev)
    print('f 상관 중앙값', float(np.median(corr.values[np.triu_indices(3, 1)])), '유효 시험 수 근사', round(ev, 3))

    # Holm
    ps = [res['windows'][f'W{w}']['p_boot'] for w in W_GRID]
    order = np.argsort(ps)
    holm = {}
    for rank, i in enumerate(order):
        holm[f'W{W_GRID[i]}'] = float(min(1.0, ps[i] * (len(ps) - rank)))
    res['holm_p'] = holm
    print('Holm p', holm)

    passed = [w for w in res['windows'] if all(res['windows'][w][g] for g in ('gate_a', 'gate_b', 'gate_c'))]
    res['passed'] = passed
    res['verdict'] = '채택' if passed else '접음'
    print('판정', res['verdict'], passed)

    (OUT / 'result.json').write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print('result.json 기록')


if __name__ == '__main__':
    main()
