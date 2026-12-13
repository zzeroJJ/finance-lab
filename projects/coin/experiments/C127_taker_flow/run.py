#!/usr/bin/env python3
"""C127 테이커 매수 우위(주문 흐름) 국면 z 로 R0131 코어 노출 조절. 사전등록 projects/coin/prereg.md §C127.

s = 테이커 매수 수량/거래량 - 0.50, z = (s - 직전 252관측 평균)/표준편차, f = clip(z/2,-1,1),
m = clip(1 + λ·f, 0.5, 1.5). 신호는 t일 종가 확정, t+1일 적용(shift 1).
대조 = 같은 평균 배율 상수 책(확장평균, 최소 20관측, shift 1), 같은 조달비용.
판정: 대표칸 λ=0.50 ΔCalmar>=+0.15, ΔMDD>=-0.5%p, p<0.10, 반쪽 둘 다 >0. MDE>0.30 이면 판별 불가.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
RAW = ENG / 'cache' / 'raw'
COMP = ENG / 'cache' / 'computed'
SHARED = Path('/home/rakazo/shared/finance-lab-data/raw')
HERE = Path(__file__).resolve().parent

LO, HI = pd.Timestamp('2020-09-09'), pd.Timestamp('2026-10-31')
HALF = None            # 창 중앙으로 코드에서 정한다
LAMS = [0.25, 0.50, 0.75]
PRIMARY = 0.50
Z_WIN = 252
TKR = 'um/kl/BTCUSDT.csv'
M_LO, M_HI = 0.5, 1.5
FLOOR_SPREAD = 0.0050
DELTA_CALMAR = 0.15
MDD_GUARD_PP = 0.5
MDE_LIMIT = 0.30
BLOCK, REPS, SEED, HAC_L = 20, 2000, 87, 30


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


def load():
    c = pd.read_csv(RAW / 'spot_btcusdt_binance_1d.csv', parse_dates=['date'],
                    index_col='date').close.astype(float).sort_index()
    r = pd.read_csv(COMP / 'r0131_daily.csv', header=0, names=['date', 'r'],
                    parse_dates=['date'], index_col='date').r.astype(float)
    t = pd.read_csv(RAW / 'cash_DTB3.csv', parse_dates=['observation_date'],
                    index_col='observation_date').DTB3.astype(float).sort_index()
    cash = (t / 100.0 / 365.0).reindex(r.index).ffill()
    k = pd.read_csv(SHARED / TKR, header=None,
                    names=['ot', 'o', 'h', 'l', 'c', 'v', 'ct', 'qv', 'n', 'tb', 'tbq', 'ig'])
    k['date'] = pd.to_datetime(k.ot, unit='ms', utc=True).dt.tz_localize(None).dt.normalize()
    k = k[k.v > 0].set_index('date').sort_index()
    # 테이커 매수 비중은 창 밖 워밍업까지 전체 이력(2020-01-01~)으로 계산한 뒤 창을 자른다.
    tkr = (k.tb / k.v - 0.50).astype(float)
    f = pd.read_csv(SHARED / 'btcusdt_funding.csv', parse_dates=['dt'])
    f['d'] = f.dt.dt.normalize()
    fund = f.groupby('d').rate.mean() * 3.0 * 365.0
    return c, r, cash, tkr.sort_index(), fund.sort_index()


def flow_f(s: pd.Series, z_win: int = Z_WIN) -> pd.Series:
    mu = s.rolling(z_win).mean().shift(1)
    sd = s.rolling(z_win).std(ddof=1).shift(1)
    z = (s - mu) / sd
    return (z / 2.0).clip(-1.0, 1.0)


def book(r: pd.Series, cash: pd.Series, rfin: pd.Series, m: pd.Series) -> pd.Series:
    extra = (m - 1.0).clip(lower=0.0)
    return cash + m * (r - cash) - extra * rfin / 365.0


def main() -> int:
    c, r, cash, tkr, fund = load()
    idx = r.index
    rfin = pd.concat([cash + FLOOR_SPREAD, fund.reindex(idx)], axis=1).max(axis=1)
    rfin = rfin.rolling(21, min_periods=5).mean().shift(1).ffill()

    f = flow_f(tkr).reindex(idx)
    var = pd.DataFrame({'r': r, 'cash': cash, 'rfin': rfin, 'f': f, 's': tkr.reindex(idx)}).loc[LO:HI].dropna()
    half = var.index[len(var) // 2]
    print(f'창 {var.index[0].date()}~{var.index[-1].date()} {len(var)}일 반쪽 {half.date()}', flush=True)
    print(f'f 분포 평균 {var.f.mean():+.4f} SD {var.f.std(ddof=1):.4f} '
          f'f<-0.5 {(var.f < -0.5).mean():.3f} f>0.5 {(var.f > 0.5).mean():.3f}', flush=True)
    print(f's 평균 {var.s.mean():+.5f} SD {var.s.std(ddof=1):.5f}', flush=True)

    rows, books = [], {}
    for lam in LAMS:
        m = (1.0 + lam * var.f).clip(M_LO, M_HI).shift(1)
        mb = m.expanding(20).mean()
        ok = m.notna() & mb.notna()
        mm, mb2 = m[ok], mb[ok]
        rm = book(var.r[ok], var.cash[ok], var.rfin[ok], mm)
        rc = book(var.r[ok], var.cash[ok], var.rfin[ok], mb2)
        books[lam] = (rm, rc)
        sM, sC = stats(rm.to_numpy()), stats(rc.to_numpy())
        h = rm.index < half
        d1 = stats(rm[h].to_numpy())['calmar'] - stats(rc[h].to_numpy())['calmar']
        d2 = stats(rm[~h].to_numpy())['calmar'] - stats(rc[~h].to_numpy())['calmar']
        p, se = boot(rm, rc)
        t_hac, se_ratio, rho1 = nw_t((rm - rc).to_numpy())
        rows.append(dict(
            lam=lam, n=int(len(rm)),
            M={k: round(v, 6) for k, v in sM.items()},
            C={k: round(v, 6) for k, v in sC.items()},
            dcalmar=round(sM['calmar'] - sC['calmar'], 4),
            dcagr=round(sM['cagr'] - sC['cagr'], 4),
            dmdd_pp=round((sM['mdd'] - sC['mdd']) * 100, 4),
            p=round(p, 4), mde=round(2.8 * se, 4), t_hac=round(t_hac, 3),
            se_hac_ratio=round(se_ratio, 3), rho1=round(rho1, 4),
            half=[round(d1, 4), round(d2, 4)],
            mean_m=round(float(mm.mean()), 4), max_m=round(float(mm.max()), 4),
            min_m=round(float(mm.min()), 4), mean_mbar=round(float(mb2.mean()), 4),
            frac_cap_hi=round(float((mm >= M_HI - 1e-12).mean()), 4),
            frac_cap_lo=round(float((mm <= M_LO + 1e-12).mean()), 4),
            mean_fin_pp=round(float(var.rfin[ok].mean()) * 100, 3),
        ))
        q = rows[-1]
        print(f"λ={lam:.2f} CAGR {q['M']['cagr']*100:>6.2f} MDD {q['M']['mdd']*100:>7.2f} Calmar {q['M']['calmar']:>7.4f} "
              f"대조 {q['C']['calmar']:>7.4f} dCal {q['dcalmar']:>+6.3f} dMDD {q['dmdd_pp']:>+6.2f} dCAGR {q['dcagr']*100:>+5.2f}%p "
              f"p {q['p']:>5.3f} MDE {q['mde']:>5.3f} 반쪽 {q['half'][0]:>+6.3f}/{q['half'][1]:>+6.3f} "
              f"m평균 {q['mean_m']:.3f} [{q['min_m']:.3f},{q['max_m']:.3f}] 상한 {q['frac_cap_hi']:.3f} 하한 {q['frac_cap_lo']:.3f} "
              f"rfin {q['mean_fin_pp']:.2f}%", flush=True)

    # 검증 1: λ=0 이면 m=1 이고 r_M = r
    zero = (1.0 + 0.0 * var.f).clip(M_LO, M_HI).shift(1)
    okz = zero.notna()
    rz = book(var.r[okz], var.cash[okz], var.rfin[okz], zero[okz])
    ident = float((rz - var.r[okz]).abs().max())
    print(f'검증 λ=0 항등 최대차 {ident:.3e}', flush=True)

    # 검증 2: 적용 배율이 전날까지의 신호에서만 나오는가 (f 기준일 ≤ 적용일-1)
    m_prim = (1.0 + PRIMARY * var.f).clip(M_LO, M_HI).shift(1)
    src = (1.0 + PRIMARY * var.f).clip(M_LO, M_HI)
    aligned = pd.concat([m_prim.rename('m'), src.shift(1).rename('src')], axis=1).dropna()
    manual = float((aligned.m - aligned.src).abs().max())
    lag_violation = int((aligned.m - aligned.src).abs().gt(1e-12).sum())
    print(f'검증 shift 위반 {lag_violation} · 손계산 차 {manual:.3e}', flush=True)

    sens = {}
    for tag, zw, cap, fin0, sgn in (('z126', 126, M_HI, False, 1.0), ('z504', 504, M_HI, False, 1.0),
                                    ('nofin', Z_WIN, M_HI, True, 1.0), ('rev', Z_WIN, M_HI, False, -1.0)):
        fw = flow_f(tkr, zw).reindex(idx)
        vv = pd.DataFrame({'r': r, 'cash': cash, 'rfin': rfin, 'f': fw}).loc[LO:HI].dropna()
        m = (1.0 + sgn * PRIMARY * vv.f).clip(M_LO, cap).shift(1)
        mb = m.expanding(20).mean()
        o = m.notna() & mb.notna()
        rf = 0.0 * vv.rfin[o] if fin0 else vv.rfin[o]
        rm = book(vv.r[o], vv.cash[o], rf, m[o])
        rc = book(vv.r[o], vv.cash[o], rf, mb[o])
        sens[tag] = round(stats(rm.to_numpy())['calmar'] - stats(rc.to_numpy())['calmar'], 4)
    print('민감도', sens, flush=True)

    r0131 = stats(var.r.to_numpy())
    b0 = stats(c.pct_change().loc[var.index].dropna().to_numpy())
    prim = [q for q in rows if q['lam'] == PRIMARY][0]
    j1 = prim['dcalmar'] >= DELTA_CALMAR
    j2 = prim['dmdd_pp'] >= -MDD_GUARD_PP
    j3 = prim['p'] < 0.10
    j4 = prim['half'][0] > 0 and prim['half'][1] > 0
    if j1 and j2 and j3 and j4:
        verdict = 'pass'
    elif prim['mde'] > MDE_LIMIT:
        verdict = 'undecidable'
    else:
        verdict = 'fail'

    out = dict(experiment='C127', prereg='5c7e835', kind='measurement', grade=None,
               window=[str(var.index[0].date()), str(var.index[-1].date())], half=str(half.date()),
               n_days=int(len(var)), primary=f'lambda={PRIMARY}', lams=LAMS,
               z_win=Z_WIN, tkr=TKR, m_bounds=[M_LO, M_HI], floor_spread=FLOOR_SPREAD,
               delta_calmar=DELTA_CALMAR, mdd_guard_pp=MDD_GUARD_PP, mde_limit=MDE_LIMIT,
               block=BLOCK, reps=REPS, seed=SEED, hac_lag=HAC_L,
               taker_rows=int(len(tkr.dropna())),
               validation=dict(lambda0_identity_max_abs=ident, shift_violation=lag_violation,
                               manual_shift_max_abs=manual),
               verdict=verdict, rows=rows, sens=sens,
               R0131={k: round(v, 6) for k, v in r0131.items()},
               B0={k: round(v, 6) for k, v in b0.items()},
               checks=dict(dcalmar=j1, mdd=j2, p=j3, halves=j4))
    (HERE / 'result.json').write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: out[k] for k in ('verdict', 'checks')}, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
