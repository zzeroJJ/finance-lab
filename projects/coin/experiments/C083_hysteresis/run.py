#!/usr/bin/env python3
"""C083 코어 추세 게이트의 퇴출 완충(가격 히스테리시스). 사전등록 projects/coin/prereg.md §C083.

발동 f = x (퇴출 완충, SMA 대비 비율). 창 n 마다 상태 h_n:
  h=1 if P>SMA_n, 이전 h=1 이고 P>SMA_n(1-x) 이면 1 유지, 아니면 0.  ens = mean(h_n).
x=0 이면 C080 core() 와 같은 지표다. 책 = 0.8*코어 + 0.2*슬리브(28·40%·N=4).
판정: 대표칸 x=0.05 ΔCalmar>0.15, ΔMDD>=-0.5%p, p<0.10, 반쪽 둘 다 >0.
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
sys.path.insert(0, str(ENG))
import config as C      # noqa: E402
import sleeve as S      # noqa: E402

HERE = Path(__file__).resolve().parent
LO, HI = pd.Timestamp('2020-01-01'), pd.Timestamp('2026-12-08')
HALF = pd.Timestamp('2023-06-20')
XS = [0.02, 0.05, 0.10]
PRIMARY = 0.05
DELTA_CALMAR = 0.15
MDD_GUARD_PP = 0.5
BLOCK, REPS, SEED, HAC_L = 20, 2000, 83, 30


def banded(w, th):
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


def hyst_state(c, n, x):
    sma = c.rolling(n).mean()
    p, s = c.to_numpy(), sma.to_numpy()
    st = np.full(len(p), np.nan)
    cur = 0.0
    for i in range(len(p)):
        if np.isnan(s[i]):
            cur = 0.0
            continue
        if p[i] > s[i]:
            cur = 1.0
        elif cur == 1.0 and p[i] > s[i] * (1.0 - x):
            cur = 1.0
        else:
            cur = 0.0
        st[i] = cur
    return pd.Series(st, index=c.index).where(sma.notna())


def core(c, gate, x, off=0.5, cost=True):
    vol = {L: np.log(c).diff().rolling(L).std() * np.sqrt(C.ANN) for L in C.VOL_WINDOWS}
    ens = sum(hyst_state(c, n, x) for n in C.SMA_WINDOWS) / len(C.SMA_WINDOWS)
    raw = sum((v / vol[L]).clip(upper=1.5) for L in C.VOL_WINDOWS for v in C.TV) \
        / (len(C.VOL_WINDOWS) * len(C.TV)) * ens
    target = banded(raw, C.BAND) * pd.Series(np.where(gate, 1.0, off), c.index)
    held = target.shift(1)
    fee = held.diff().abs().fillna(0) * C.FEE if cost else held.diff().abs().fillna(0) * 0.0
    return held * c.pct_change(fill_method=None) - fee, held


def sleeve_var(P, lookback=28, target=0.40, n=4):
    C.LOOKBACK, C.VOL_TARGET = lookback, target
    r, _, _ = S.sleeve(P, n, min_hist=60)
    return r


def stats(a: np.ndarray) -> dict:
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = float(lvl[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float('nan'))


def boot(rm: pd.Series, rc: pd.Series) -> tuple[float, float]:
    d = (rm - rc).to_numpy()
    rcv = rc.to_numpy()
    n = len(d)
    rng = np.random.default_rng(SEED)
    nb = int(math.ceil(n / BLOCK))
    out = np.empty(REPS)
    for i in range(REPS):
        starts = rng.integers(0, n - BLOCK, size=nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        rb = rcv[idx]
        out[i] = stats(rb + d[idx])['calmar'] - stats(rb)['calmar']
    return float(np.mean(out <= 0)), float(np.std(out, ddof=1))


def nw_t(x: np.ndarray, lag: int = HAC_L) -> tuple[float, float, float]:
    n = len(x)
    mu = x.mean()
    e = x - mu
    g0 = (e @ e) / n
    var = g0
    for k in range(1, lag + 1):
        gk = (e[k:] @ e[:-k]) / n
        var += 2.0 * (1 - k / (lag + 1)) * gk
    se = math.sqrt(max(var, 0.0) / n)
    se_iid = math.sqrt(g0 / n)
    rho1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    return mu / se, se / se_iid, rho1


def main() -> int:
    c = pd.read_csv(S.RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'],
                    index_col='date').close.astype(float).sort_index()
    gate = S.diff_gate(c.index)

    cores, helds = {}, {}
    for x in [0.0] + XS:
        cores[x], helds[x] = core(c, gate, x)
        print(f'코어 x={x:.2f} 계산', flush=True)
    cor0, _ = core(c, gate, 0.0, off=1.0)
    cor0c, _ = core(c, gate, 0.0, cost=False)
    cort, _ = core(c, gate, PRIMARY, cost=False)

    P = S.panels()
    sl = sleeve_var(P)
    print('슬리브 계산 완료', flush=True)

    B = pd.DataFrame({f'x{x:.2f}': 0.8 * v + 0.2 * sl for x, v in cores.items()}).loc[LO:HI].dropna()
    ref = pd.read_csv(ENG / 'cache' / 'computed' / 'r0131_daily.csv', header=0,
                      names=['date', 'r'], parse_dates=['date'], index_col='date').r.astype(float)
    ref = ref.loc[B.index]
    diff = (B['x0.00'] - ref).abs()
    print(f"검증 x=0 대 r0131_daily: 평균절대차 {diff.mean():.10f} 최대 {diff.max():.8f}")
    print(f"창 {B.index[0].date()}~{B.index[-1].date()} {len(B)}일")
    if diff.max() > 1e-6:
        print('검증 실패: 기본 책이 공표 계열과 다르다. 판정하지 않는다.')
        return 2

    rows = []
    for x in XS:
        rm, rc = B[f'x{x:.2f}'], B['x0.00']
        sM, sC = stats(rm.to_numpy()), stats(rc.to_numpy())
        h = rm.index < HALF
        d1 = stats(rm[h].to_numpy())['calmar'] - stats(rc[h].to_numpy())['calmar']
        d2 = stats(rm[~h].to_numpy())['calmar'] - stats(rc[~h].to_numpy())['calmar']
        p, se = boot(rm, rc)
        t_hac, se_ratio, rho1 = nw_t((rm - rc).to_numpy())
        rows.append(dict(
            x=x, n=int(len(rm)),
            M={k: round(v, 6) for k, v in sM.items()},
            C={k: round(v, 6) for k, v in sC.items()},
            dcalmar=round(sM['calmar'] - sC['calmar'], 4),
            dcagr=round(sM['cagr'] - sC['cagr'], 4),
            dmdd_pp=round((sM['mdd'] - sC['mdd']) * 100, 4),
            p=round(p, 4), mde=round(2.8 * se, 4), t_hac=round(t_hac, 3),
            se_hac_ratio=round(se_ratio, 3), rho1=round(rho1, 4),
            half=[round(d1, 4), round(d2, 4)],
            turnover_ann=round(float(helds[x].loc[B.index].diff().abs().sum() / len(B) * 365), 2),
            mean_expo=round(float(helds[x].loc[B.index].mean()), 4),
            on_frac=round(float((hyst_state(c, C.SMA_WINDOWS[2], x).loc[B.index] > 0).mean()), 4),
        ))
        r = rows[-1]
        print(f"x={x:.2f} CAGR {r['M']['cagr']*100:>6.2f} MDD {r['M']['mdd']*100:>7.2f} Calmar {r['M']['calmar']:>7.4f} "
              f"dCal {r['dcalmar']:>+6.3f} dMDD {r['dmdd_pp']:>+6.2f} p {r['p']:>5.3f} MDE {r['mde']:>5.3f} "
              f"반쪽 {r['half'][0]:>+6.3f}/{r['half'][1]:>+6.3f} 회전 {r['turnover_ann']:>5.2f} 노출 {r['mean_expo']:>5.3f} "
              f"tHAC {r['t_hac']:>+5.2f} se비 {r['se_hac_ratio']:>4.2f} rho1 {r['rho1']:>+5.3f}", flush=True)

    # 민감도 (Holm 밖)
    sens = {}
    for tag, cc in (('cost0', cort), ('off1.0', cor0), ('base_cost0', cor0c)):
        s = 0.8 * cc + 0.2 * sl
        s = s.loc[B.index]
        sens[tag] = round(stats(s.to_numpy())['calmar'] - stats(B['x0.00'].to_numpy())['calmar'], 4)
    print('민감도', sens)

    prim = [r for r in rows if r['x'] == PRIMARY][0]
    j1 = prim['dcalmar'] > DELTA_CALMAR
    j2 = prim['dmdd_pp'] >= -MDD_GUARD_PP
    j3 = prim['p'] < 0.10
    j4 = prim['half'][0] > 0 and prim['half'][1] > 0
    base = stats(B['x0.00'].to_numpy())
    bh = stats(c.pct_change().loc[B.index].dropna().to_numpy())

    out = dict(experiment='C083', prereg='dfc3980', kind='measurement', grade=None,
               window=[str(B.index[0].date()), str(B.index[-1].date())], half=str(HALF.date()),
               n_days=int(len(B)), primary=f'x={PRIMARY}', xs=XS, delta_calmar=DELTA_CALMAR,
               mdd_guard_pp=MDD_GUARD_PP, block=BLOCK, reps=REPS, seed=SEED, hac_lag=HAC_L,
               validation=dict(mean_abs_diff=float(diff.mean()), max_abs_diff=float(diff.max())),
               R0131={k: round(v, 6) for k, v in base.items()},
               B0={k: round(v, 6) for k, v in bh.items()},
               cells=rows, sensitivity=sens,
               judge=dict(dcalmar=j1, dmdd=j2, pval=j3, halves=j4, pass_all=bool(j1 and j2 and j3 and j4)))
    (HERE / 'result.json').write_text(json.dumps(out, indent=2, ensure_ascii=False))
    print('판정', out['judge'])
    print(f"R0131 같은 창 CAGR {base['cagr']*100:.2f}% MDD {base['mdd']*100:.2f}% Calmar {base['calmar']:.4f}")
    print(f"B0 같은 창 CAGR {bh['cagr']*100:.2f}% MDD {bh['mdd']*100:.2f}% Calmar {bh['calmar']:.4f}")
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
