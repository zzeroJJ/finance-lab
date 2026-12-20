#!/usr/bin/env python3
"""q217 — 브렌트유 63거래일 로그수익 확장창 z가 양일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q217_brent_shock_gate.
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
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"

RAW = REPO / "data/raw"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
LOOK, MINOBS = 63, 252


def metrics(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def main():
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    px = pd.read_csv(RAW / "brent_fred_1d_20261113.csv")
    px.columns = ["date", "px"]
    px["date"] = pd.to_datetime(px["date"])
    px["px"] = pd.to_numeric(px["px"], errors="coerce")
    px = px.dropna().set_index("date")["px"]
    lr = np.log(px).diff(LOOK)
    mu = lr.expanding(MINOBS).mean()
    sd = lr.expanding(MINOBS).std()
    z_full = (lr - mu) / sd
    f_full = z_full.clip(lower=0.0, upper=2.0) / 2.0
    f_full = f_full.dropna()
    last_date = f_full.index.max()

    f = f_full.reindex(idx, method="ffill").fillna(0.0).to_numpy(float)
    f_free = f_full.reindex(idx).to_numpy(float)
    f_prev = np.concatenate([[0.0], f[:-1]])
    r63 = lr.reindex(idx, method="ffill").to_numpy(float)
    z = z_full.reindex(idx, method="ffill").to_numpy(float)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    base_h1, base_h2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for k in KS:
        m_exp = 1.0 - k * f_prev
        r_var = r_lb1a * m_exp
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1 = (round(v1[0] - base_h1[0], 2), round(v1[1] - base_h1[1], 2))
        d2 = (round(v2[0] - base_h2[0], 2), round(v2[1] - base_h2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)
        ok2 = bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        dm = np.abs(np.diff(m_exp, prepend=m_exp[0]))
        cost = np.zeros_like(r_var)
        cost[1:] = dm[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"k_{k:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dm.mean() * 252), 2),
            "pass": ok,
        }

    # 자기검정: f≡0 -> 후보 = LB1A
    r_zero = r_lb1a * (1.0 - KS[-1] * 0.0)
    self_diff = float(np.max(np.abs(r_zero - r_lb1a)))

    # 발동 에피소드
    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    fz = f[f_free == f_free]  # non-nan portion (before freeze)
    z_ok = z[~np.isnan(z)]

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
        "signal": {
            "look": LOOK, "minobs": MINOBS, "data_end": str(last_date.date()),
            "f_mean": round(float(f.mean()), 3),
            "f_gt0_share": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "z_mean": round(float(np.nanmean(z_ok)), 3),
            "z_max": round(float(np.nanmax(z_ok)), 3),
            "episodes": eps,
        },
        "variants": variants,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
