#!/usr/bin/env python3
"""C075 FOMC 결정일 앞 노출 추가(이벤트 커널). 사전등록 projects/coin/prereg.md §C075, 78b2f7a.

d_t = 다음 결정일까지 남은 날(결정일 0). f_t = exp(-d_t/tau). e_t = 1 + h(f_t - fbar_{t-1}).
책 r_M = r_cash + e(r0131 - r_cash) - 차입(50bp) - 회전 5bp*|de|. 대조는 R0131(e=1).
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ENGINE = Path("/home/rakazo/tmp/cf_v8/coin-frontier")
FOMC = Path("/home/rakazo/shared/finance-lab-data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv")

WIN_START = "2021-01-01"
WIN_END = "2026-12-05"
HALF = "2024-01-01"
TAUS = [1.0, 2.0, 3.0]
HS = [0.5, 1.0]
BORROW_SPREAD = 0.0050
TURN_COST = 0.0005


def load():
    r = pd.read_csv(ENGINE / "cache/computed/r0131_daily.csv")
    r.columns = ["date", "ret"]
    r["date"] = pd.to_datetime(r["date"])
    r = r.set_index("date")["ret"].astype(float)
    c = pd.read_csv(ENGINE / "cache/raw/cash_DTB3.csv")
    c.columns = ["date", "rate"]
    c["date"] = pd.to_datetime(c["date"])
    cash = (c.set_index("date")["rate"].astype(float).reindex(r.index).ffill() / 100.0) / 365.0
    f = pd.read_csv(FOMC, parse_dates=["date"])
    return r, cash, f["date"].sort_values().to_numpy()


def days_to_next(idx: pd.DatetimeIndex, dates: np.ndarray) -> pd.Series:
    d = np.array([min([(x - pd.Timestamp(t)).days for x in dates if x >= pd.Timestamp(t)] or [999])
                  for t in idx], dtype=float)
    return pd.Series(d, index=idx)


def stats(a: np.ndarray) -> dict:
    lvl = np.cumprod(1 + a)
    n = len(a)
    cagr = float(lvl[-1] ** (365.25 / n) - 1)
    mdd = float((lvl / np.maximum.accumulate(lvl) - 1).min())
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd < -1e-9 else float("nan"))


def boot_p(rm: pd.Series, rc: pd.Series, block: int = 20, reps: int = 2000, seed: int = 75) -> float:
    d = (rm - rc).to_numpy()
    n = len(d)
    rng = np.random.default_rng(seed)
    nb = int(math.ceil(n / block))
    out = np.empty(reps)
    for i in range(reps):
        starts = rng.integers(0, n - block, size=nb)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])[:n]
        rb = rc.to_numpy()[idx]
        mb = rb + d[idx]
        out[i] = stats(mb)["calmar"] - stats(rb)["calmar"]
    return float(np.mean(out <= 0))


def book(r0131: pd.Series, cash: pd.Series, e: pd.Series) -> pd.Series:
    ex = r0131 - cash
    borrow = np.where(e > 1, (e - 1) * (cash + BORROW_SPREAD / 365.0), 0.0)
    turn = e.diff().abs().fillna(0.0) * TURN_COST
    return cash + e * ex - borrow - turn


def run_cell(r0131, cash, dser, tau: float, h: float) -> dict:
    f = np.exp(-dser / tau)
    fbar = f.expanding(min_periods=20).mean().shift(1).fillna(f.mean())
    e = 1.0 + h * (f - fbar)
    rM = book(r0131, cash, e)
    rC = r0131
    win = (r0131.index >= WIN_START) & (r0131.index <= WIN_END)
    rm, rc = rM[win], rC[win]
    sM, sC = stats(rm.to_numpy()), stats(rc.to_numpy())
    h1 = rm.index < pd.Timestamp(HALF)
    d1 = stats(rm[h1].to_numpy())["calmar"] - stats(rc[h1].to_numpy())["calmar"]
    d2 = stats(rm[~h1].to_numpy())["calmar"] - stats(rc[~h1].to_numpy())["calmar"]
    return dict(tau=tau, h=h, n=int(win.sum()),
                M={k: round(v, 6) for k, v in sM.items()},
                dcalmar=round(sM["calmar"] - sC["calmar"], 4),
                dcagr=round(sM["cagr"] - sC["cagr"], 4),
                dmdds=round(sM["mdd"] - sC["mdd"], 4),
                p=round(boot_p(rm, rc), 4),
                half=[round(d1, 4), round(d2, 4)],
                mean_e=round(float(e[win].mean()), 4),
                max_e=round(float(e[win].max()), 4),
                min_e=round(float(e[win].min()), 4),
                avg_turn=round(float(e.diff().abs()[win].mean()), 5),
                event_days=int((dser[win] <= 1).sum()))


def main() -> int:
    r0131, cash, dates = load()
    dser = days_to_next(r0131.index, dates)
    rows = [run_cell(r0131, cash, dser, t, h) for t in TAUS for h in HS]
    win = (r0131.index >= WIN_START) & (r0131.index <= WIN_END)
    base = stats(r0131[win].to_numpy())
    res = dict(prereg="78b2f7a", window=[WIN_START, WIN_END], half=HALF,
               R0131={k: round(v, 6) for k, v in base.items()},
               params=dict(taus=TAUS, hs=HS, borrow_spread=BORROW_SPREAD, turn_cost=TURN_COST),
               n_events=int(sum(1 for x in dates if WIN_START <= str(pd.Timestamp(x).date()) <= WIN_END)),
               cells=rows)
    (HERE / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    print(f"표본 {WIN_START} ~ {WIN_END} {rows[0]['n']}일, 사건 {res['n_events']}개")
    print(f"R0131 CAGR {base['cagr']*100:.2f}% MDD {base['mdd']*100:.2f}% Calmar {base['calmar']:.4f}")
    print(f"{'tau':>4} {'h':>4} {'CAGR%':>7} {'MDD%':>7} {'Calmar':>7} {'dCal':>7} {'p':>6} {'반쪽':>15} {'e':>5} {'hi':>5} {'lo':>5}")
    for c in rows:
        print(f"{c['tau']:>4.0f} {c['h']:>4.1f} {c['M']['cagr']*100:>7.2f} {c['M']['mdd']*100:>7.2f} "
              f"{c['M']['calmar']:>7.4f} {c['dcalmar']:>+7.3f} {c['p']:>6.3f} "
              f"{c['half'][0]:>+7.3f}/{c['half'][1]:>+7.3f} {c['mean_e']:>5.2f} {c['max_e']:>5.2f} {c['min_e']:>5.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
