#!/usr/bin/env python3
"""C082 분기물 연율화 베이시스로 R0131 노출 조절. 사전등록 projects/coin/prereg.md §C082.

b_t = ln(F_near/S)*365/만기일수, z_t = (b_t - 롤링평균_L)/롤링표준편차_L,
f_t = clip(z_{t-1}/2, -1, 1), m_t = clip(1 - 0.5 f_t, 0.5, 1.5).
책 r_M = cash + m(r0131 - cash) - 차입 - 회전. 대조 m̄ = t-1까지 확장평균 상수.
"""
from __future__ import annotations

import glob
import json
import math
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/raw")
QDIR = Path("/home/rakazo/shared/finance-lab-data/raw/binance_quarterly")

WIN_START = "2021-10-01"
WIN_END = "2026-11-20"
HALF = "2024-04-26"
LS = [60, 90, 180]
LAM = 0.5
CAP = (0.5, 1.5)
BORROW_SPREAD = 0.0050
TURN_COST = 0.0005
BLOCK = 20
REPS = 2000
SEED = 82
HAC_L = 30


def load_book() -> tuple[pd.Series, pd.Series]:
    r = pd.read_csv(Path("/home/rakazo/tmp/cf_v8/coin-frontier/cache/computed/r0131_daily.csv"))
    r.columns = ["date", "ret"]
    r["date"] = pd.to_datetime(r["date"])
    r = r.set_index("date")["ret"].astype(float)
    c = pd.read_csv(RAW / "cash_DTB3.csv")
    c.columns = ["date", "rate"]
    c["date"] = pd.to_datetime(c["date"])
    c = c.set_index("date")["rate"].astype(float)
    cash = (c.reindex(r.index).ffill() / 100.0) / 365.0
    return r, cash


def load_spot() -> pd.Series:
    b = pd.read_csv(RAW / "spot_btcusdt_binance_1d.csv")
    b.columns = ["date", "open", "high", "low", "close", "vol"]
    b["date"] = pd.to_datetime(b["date"])
    return b.set_index("date")["close"].astype(float)


def basis_series(spot: pd.Series) -> pd.DataFrame:
    frames = []
    for p in sorted(glob.glob(str(QDIR / "BTCUSDT_*.csv"))):
        exp = pd.Timestamp("20" + os.path.basename(p).split("_")[1].split(".")[0])
        d = pd.read_csv(p)
        d["date"] = pd.to_datetime(d["date"])
        s = d.set_index("date")["close"].astype(float)
        frames.append((exp, s))
    idx = spot.index
    out = pd.DataFrame(index=idx, columns=["F", "days", "expiry"], dtype=float)
    for t in idx:
        cands = [(e, s[t]) for e, s in frames if t in s.index and e >= t and s[t] > 0]
        if not cands:
            continue
        e, f = min(cands, key=lambda z: z[0])
        out.loc[t, "F"] = f
        out.loc[t, "days"] = max((e - t).days, 1)
        out.loc[t, "expiry"] = e.value
    out["S"] = spot.reindex(idx)
    out["basis"] = np.log(out["F"] / out["S"]) * 365.0 / out["days"]
    out["expiry"] = pd.to_datetime(out["expiry"])
    return out


def stats(a: np.ndarray) -> dict:
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = float(lvl[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float("nan"))


def book(r: pd.Series, cash: pd.Series, m: pd.Series, cost: bool = True) -> pd.Series:
    ex = r - cash
    borrow = np.where(m > 1, (m - 1) * (cash + BORROW_SPREAD / 365.0), 0.0)
    turn = m.diff().abs().fillna(0.0) * TURN_COST
    if not cost:
        borrow = np.zeros_like(borrow)
        turn = turn * 0.0
    return cash + m * ex - borrow - turn


def boot(rm: pd.Series, rc: pd.Series) -> tuple[float, float]:
    d = (rm - rc).to_numpy()
    n = len(d)
    rng = np.random.default_rng(SEED)
    nb = int(math.ceil(n / BLOCK))
    out = np.empty(REPS)
    rcv = rc.to_numpy()
    for i in range(REPS):
        starts = rng.integers(0, n - BLOCK, size=nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[:n]
        rb = rcv[idx]
        out[i] = stats(rb + d[idx])["calmar"] - stats(rb)["calmar"]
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


def cell(r: pd.Series, cash: pd.Series, b: pd.Series, L: int, sign: int) -> dict:
    mu = b.rolling(L, min_periods=L).mean()
    sd = b.rolling(L, min_periods=L).std(ddof=1)
    z = ((b - mu) / sd).replace([np.inf, -np.inf], np.nan)
    f = (z / 2.0).clip(-1, 1).shift(1)
    m = (1.0 - sign * LAM * f).clip(*CAP).fillna(1.0)
    mbar = m.expanding(min_periods=20).mean().shift(1).fillna(1.0)
    rM, rC = book(r, cash, m), book(r, cash, mbar)
    rM0, rC0 = book(r, cash, m, cost=False), book(r, cash, mbar, cost=False)
    win = (r.index >= WIN_START) & (r.index <= WIN_END)
    rm, rc = rM[win], rC[win]
    sM, sC = stats(rm.to_numpy()), stats(rc.to_numpy())
    h = rm.index < pd.Timestamp(HALF)
    d1 = stats(rm[h].to_numpy())["calmar"] - stats(rc[h].to_numpy())["calmar"]
    d2 = stats(rm[~h].to_numpy())["calmar"] - stats(rc[~h].to_numpy())["calmar"]
    p, se = boot(rm, rc)
    t_hac, se_ratio, rho1 = nw_t((rm - rc).to_numpy())
    zero = stats(rM0[win].to_numpy())["calmar"] - stats(rC0[win].to_numpy())["calmar"]
    return dict(L=L, sign=sign, n=int(win.sum()),
                M={k: round(v, 6) for k, v in sM.items()},
                C={k: round(v, 6) for k, v in sC.items()},
                dcalmar=round(sM["calmar"] - sC["calmar"], 4),
                dcagr=round(sM["cagr"] - sC["cagr"], 4),
                dmdd_pp=round((sM["mdd"] - sC["mdd"]) * 100, 4),
                dcalmar_cost0=round(zero, 4),
                p=round(p, 4), mde=round(2.8 * se, 4), t_hac=round(t_hac, 3),
                se_hac_ratio=round(se_ratio, 3), rho1=round(rho1, 4),
                half=[round(d1, 4), round(d2, 4)],
                mean_m=round(float(m[win].mean()), 4),
                frac_lo=round(float((m[win] <= CAP[0] + 1e-9).mean()), 4),
                frac_hi=round(float((m[win] >= CAP[1] - 1e-9).mean()), 4))


def main() -> int:
    r, cash = load_book()
    spot = load_spot()
    bs = basis_series(spot)
    b = bs["basis"].reindex(r.index)
    print(f"베이시스 계열 {b.first_valid_index().date()} ~ {b.last_valid_index().date()}  유효 {b.notna().sum()}일")
    dm = (bs["days"]).describe()
    print("만기 잔여일 중앙값", dm["50%"], " 기간구조 기울기(2계약 겹침) 2023-09-29 이후만")
    # 계약 롤 횟수
    rolls = (bs["expiry"].dropna().diff().dt.days > 0).sum()
    print(f"근월 계약 교체 {int(rolls)}회")
    rows = []
    for sign, tag in ((1, "base"), (-1, "reverse")):
        for L in LS:
            c = cell(r, cash, b, L, sign)
            c["tag"] = tag
            rows.append(c)
            print(f"{tag:>7} L{L:>4} CAGR {c['M']['cagr']*100:>7.2f} MDD {c['M']['mdd']*100:>7.2f} Calmar {c['M']['calmar']:>7.4f} "
                  f"dCal {c['dcalmar']:>+7.3f} dMDD {c['dmdd_pp']:>+6.2f} p {c['p']:>6.3f} MDE {c['mde']:>5.3f} "
                  f"반쪽 {c['half'][0]:>+6.3f}/{c['half'][1]:>+6.3f} m {c['mean_m']:>5.2f} lo {c['frac_lo']:>4.2f} hi {c['frac_hi']:>4.2f} "
                  f"cost0 {c['dcalmar_cost0']:>+6.3f} tHAC {c['t_hac']:>+5.2f} se비 {c['se_hac_ratio']:>4.2f} rho1 {c['rho1']:>+5.3f}")
    base = stats(r[(r.index >= WIN_START) & (r.index <= WIN_END)].to_numpy())
    bh = stats((spot.pct_change().reindex(r.index))[(r.index >= WIN_START) & (r.index <= WIN_END)].dropna().to_numpy())
    prim = [c for c in rows if c["L"] == 90 and c["sign"] == 1][0]
    res = dict(prereg="(이 커밋)", window=[WIN_START, WIN_END], half=HALF, n_days=prim["n"],
               R0131={k: round(v, 6) for k, v in base.items()},
               B0={k: round(v, 6) for k, v in bh.items()},
               params=dict(ls=LS, lam=LAM, cap=list(CAP), borrow=BORROW_SPREAD, turn=TURN_COST,
                           block=BLOCK, reps=REPS, seed=SEED, hac_lag=HAC_L),
               primary="base L=90", cells=rows)
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"R0131 {WIN_START}~{WIN_END} {prim['n']}일  CAGR {base['cagr']*100:.2f}%  MDD {base['mdd']*100:.2f}%  Calmar {base['calmar']:.4f}")
    print(f"B0 같은 창 CAGR {bh['cagr']*100:.2f}%  MDD {bh['mdd']*100:.2f}%  Calmar {bh['calmar']:.4f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
