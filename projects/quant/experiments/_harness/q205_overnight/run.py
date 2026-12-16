#!/usr/bin/env python3
"""q205 — SPY 주식 다리를 오버나이트 보유로 바꾸면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q205_overnight (커밋 368cc32).
A: f≡1, B: f_t = clip((VIX_{t−1}−15)/15, 0, 1). 편도 1bp(왕복 2bp) 판정 비용,
편도 2bp 스트레스는 참고용.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.020, 0.10, 2000, 12, 20261216
ONE_SIDE = 0.0001  # 편도 1bp
BOARD = REPO / "projects/quant/knowledge/board"
SPY = REPO / "data/raw/spy_yahoo_1d.csv"
VIX = REPO / "data/raw/cboe_vix_history.csv"


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    dif = a - b
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK + 1, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        fs[i] = float(np.sum([dif[per == m].sum() for m in take]))
    lo_, hi_ = np.percentile(fs, [5, 95])
    return float(min((fs <= 0).mean(), (fs >= 0).mean()) * 2.0) if lo_ * hi_ > 0 else 1.0


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1 = eqd["LB1"].pct_change().fillna(0.0).to_numpy(float)
    r_c0 = eqd["C0"].pct_change().fillna(0.0).to_numpy(float)
    cal = pd.DatetimeIndex(A.CAL)
    rB = pd.Series(np.asarray(A.R_B10, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)

    s = pd.read_csv(SPY, parse_dates=["date"]).set_index("date").loc[LO:HI]
    s["fac"] = s["adjclose"] / s["close"]
    c2c = (s["adjclose"].pct_change()).fillna(0.0)
    o = (s["open"] / s["close"].shift(1) * (s["fac"] / s["fac"].shift(1))).fillna(1.0) - 1.0
    # 첫날(2004-01-02)은 shift로 값이 없다: c2c 0, o 0으로 둔다.
    o_raw = o.reindex(idx).fillna(0.0).to_numpy(float)
    c2c_v = c2c.reindex(idx).fillna(0.0).to_numpy(float)

    v = pd.read_csv(VIX)
    v.columns = ["date", "open", "high", "low", "close"]
    v["date"] = pd.to_datetime(v["date"], format="%m/%d/%Y")
    v = v.set_index("date")["close"].sort_index()
    vix_prev = v.shift(1).reindex(idx).ffill().to_numpy(float)
    f_b = np.clip((vix_prev - 15.0) / 15.0, 0.0, 1.0)

    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w.book == "C0"].copy()
    w["decision_date"] = pd.to_datetime(w["decision_date"])
    w = w.sort_values("decision_date").set_index("decision_date")
    wS = w["SPX"].reindex(idx, method="ffill").fillna(1.0).to_numpy(float)

    mb = metrics(r_lb1)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    out = {"window": [LO, HI], "days": int(len(idx)),
           "fB_mean": round(float(f_b.mean()), 3),
           "base": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2), "calmar": round(mb[2], 3)}, "cells": {}}

    for nm, f in (("A_always", np.ones(len(idx))), ("B_vix", f_b)):
        for cost_tag, side in (("c1bp", ONE_SIDE), ("c2bp_stress", 2 * ONE_SIDE)):
            rS_new = (1.0 - f) * c2c_v + f * (o_raw - 2.0 * side)
            rC0n = wS * rS_new + (1.0 - wS) * rB
            r_new = r_lb1 + 0.5 * (rC0n - r_c0)
            m = metrics(r_new)
            key = nm if cost_tag == "c1bp" else nm + "_" + cost_tag
            if cost_tag == "c1bp":
                p = boot_p(r_new, r_lb1, idx)
                h1 = metrics(r_new[i1])[2] - metrics(r_lb1[i1])[2]
                h2 = metrics(r_new[i2])[2] - metrics(r_lb1[i2])[2]
                dcal = m[2] - mb[2]
                ok = (dcal >= THR) and (m[1] >= mb[1]) and (p <= ALPHA) and (h1 > 0) and (h2 > 0)
                out["cells"][key] = {"cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
                                     "dcalmar": round(dcal, 3), "dmdd": round(m[1] - mb[1], 2),
                                     "p": round(p, 4), "h1": round(h1, 3), "h2": round(h2, 3), "pass": bool(ok)}
            else:
                out["cells"][key] = {"cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3)}
    out["verdict"] = "채택" if any(c.get("pass") for c in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
