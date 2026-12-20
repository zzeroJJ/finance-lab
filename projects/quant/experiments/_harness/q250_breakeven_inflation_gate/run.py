#!/usr/bin/env python3
"""q250 — 10년 기대인플레이션(DGS10−DFII10) 63거래일 급등의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q250_breakeven_inflation_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
DGS10 = REPO / "data/raw/DGS10.csv"
DFII10 = REPO / "data/raw/dfii10_fred.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
MINOBS = 252
LB = 63
FFILL_LIMIT = 5


def metrics(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    dd = eq / np.maximum.accumulate(eq) - 1.0
    mdd = float(dd.min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def mdd_span(r, idx):
    eq = np.cumprod(1.0 + r)
    dd = eq / np.maximum.accumulate(eq) - 1.0
    j = int(np.argmin(dd))
    i = int(np.argmax(eq[: j + 1]))
    return str(idx[i].date()), str(idx[j].date())


def breakeven_signal():
    a = pd.read_csv(DGS10)
    a["date"] = pd.to_datetime(a["observation_date"], errors="coerce")
    a["dgs10"] = pd.to_numeric(a["DGS10"], errors="coerce")
    a = a.dropna(subset=["date", "dgs10"]).drop_duplicates("date", keep="first").set_index("date")["dgs10"]
    b = pd.read_csv(DFII10)
    b["date"] = pd.to_datetime(b["observation_date"], errors="coerce")
    b["dfii10"] = pd.to_numeric(b["DFII10"], errors="coerce")
    b = b.dropna(subset=["date", "dfii10"]).drop_duplicates("date", keep="first").set_index("date")["dfii10"]
    be = (a - b).dropna().sort_index().astype(float)
    x = (be - be.shift(LB)).dropna()
    mu = x.expanding(min_periods=MINOBS).mean()
    sd = x.expanding(min_periods=MINOBS).std(ddof=0)
    z = ((x - mu) / sd.replace(0.0, np.nan)).dropna()
    out = pd.DataFrame({"be": be.reindex(z.index), "x": x.reindex(z.index), "z": z})
    out["f"] = np.clip(out["z"], 0.0, 2.0) / 2.0
    meta = {"dgs10_start": str(a.index.min().date()), "dgs10_end": str(a.index.max().date()),
            "dfii10_start": str(b.index.min().date()), "dfii10_end": str(b.index.max().date()),
            "be_start": str(be.index.min().date()), "be_end": str(be.index.max().date()),
            "rows": int(len(be)), "signal_days": int(len(out)),
            "be_mean": round(float(be.mean()), 3),
            "x_mean": round(float(x.mean()), 3),
            "z_mean": round(float(out["z"].mean()), 3),
            "z_min": round(float(out["z"].min()), 3),
            "z_max": round(float(out["z"].max()), 3),
            "f_mean": round(float(out["f"].mean()), 3),
            "f_gt0_share": round(float((out["f"] > 0).mean()), 3)}
    return out, meta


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

    sig, smeta = breakeven_signal()
    fser = sig["f"].reindex(idx).ffill(limit=FFILL_LIMIT)
    zser = sig["z"].reindex(idx).ffill(limit=FFILL_LIMIT)
    f = np.nan_to_num(fser.to_numpy(float), nan=0.0)
    z = zser.to_numpy(float)
    f_prev = np.concatenate([[0.0], f[:-1]])

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for k in KS:
        m_exp = 1.0 - k * f_prev
        r_var = r_lb1a * m_exp
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1v = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2v = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1v[1] >= 0 and d1v[0] >= DCAGR_THR)
        ok2 = bool(d2v[1] >= 0 and d2v[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        dm = np.abs(np.diff(m_exp, prepend=m_exp[0]))
        cost = np.zeros_like(r_var)
        cost[1:] = dm[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"k_{k:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1v[0], "dmdd": d1v[1], "ok": ok1},
            "h2": {"dcagr": d2v[0], "dmdd": d2v[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dm.mean() * 252), 2),
            "pass": ok,
        }

    r_zero = r_lb1a * (1.0 - KS[-1] * 0.0)
    self_diff = float(np.max(np.abs(r_zero - r_lb1a)))

    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                      "f": round(float(f[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "asset": "10y breakeven inflation (DGS10 - DFII10), 63-day change, expanding z (min 252 obs, ddof=0), f=clip(z,0,2)/2, 1-day lag",
            "min_obs": MINOBS, "lookback": LB, "ffill_limit": FFILL_LIMIT,
            "sources": smeta,
            "last": {"date": str(sig.index[-1].date()), "be": round(float(sig["be"].iloc[-1]), 3),
                     "z": round(float(sig["z"].iloc[-1]), 3), "f": round(float(sig["f"].iloc[-1]), 3)},
            "f_mean_daily": round(float(f.mean()), 3),
            "f_gt0_share_daily": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "episodes": eps,
            "key_days": key,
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
