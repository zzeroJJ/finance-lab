#!/usr/bin/env python3
"""q294 — EDGAR 8-K 일별 공시 건수 몰림 게이트를 보드 LB1G에 얹으면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q294_8k_disclosure_gate.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
BOARD = REPO / "projects/quant/knowledge/board"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
SHORT, LONG, ZMIN, FFILL, KS = 21, 252, 252, 5, (0.25, 0.50)
E8K = RAW / "edgar_8k_daily_20261221.csv"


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


def signal():
    d = pd.read_csv(E8K)
    d["date"] = pd.to_datetime(d["date"])
    d["c"] = pd.to_numeric(d["count_8k"], errors="coerce")
    d = d.dropna(subset=["c"]).drop_duplicates("date", keep="first").sort_values("date")
    c = d.set_index("date")["c"].astype(float)
    a21 = c.rolling(SHORT, min_periods=SHORT).mean()
    a252 = c.rolling(LONG, min_periods=LONG).mean()
    s = np.log(a21 / a252)
    mu = s.expanding(min_periods=ZMIN).mean()
    sd = s.expanding(min_periods=ZMIN).std(ddof=0)
    z = (s - mu) / sd.replace(0.0, np.nan)
    out = pd.DataFrame({"s": s, "z": z, "f": np.clip(z, 0.0, 2.0) / 2.0}).dropna(subset=["z"])
    return out, str(c.index.min().date()), str(c.index.max().date()), int(len(d))


def main():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_base = eqd["LB1G"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_base)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1G"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    sig, d0, d1, nrows = signal()
    fs = sig["f"].reindex(idx).ffill(limit=FFILL)
    f0 = np.nan_to_num(fs.to_numpy(float), nan=0.0)
    f_prev = np.concatenate([[0.0], f0[:-1]])
    f_pos = (f0 > 0)
    episodes = int(np.sum(f_pos & ~np.concatenate([[False], f_pos[:-1]])))
    first_sig = str(sig.index.min().date())

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_base[i1]), metrics(r_base[i2])

    variants = {}
    any_pass = False
    for k in KS:
        m_exp = 1.0 - k * f_prev
        r_var = r_base * m_exp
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
        variants["k_%.2f" % k] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"cagr": round(v1[0], 2), "mdd": round(v1[1], 2), "dcagr": d1v[0], "dmdd": d1v[1], "ok": ok1},
            "h2": {"cagr": round(v2[0], 2), "mdd": round(v2[1], 2), "dcagr": d2v[0], "dmdd": d2v[1], "ok": ok2},
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dm.mean() * 252), 2),
            "mdd_span": mdd_span(r_var, idx),
            "pass": ok,
        }

    key_days = {d: {"f": round(float(sig["f"].reindex([pd.Timestamp(d)]).ffill(limit=FFILL).iloc[0]), 3)
                    if len(sig["f"].reindex([pd.Timestamp(d)]).ffill(limit=FFILL).dropna()) else 0.0}
                for d in ("2008-10-10", "2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05")}
    top = sig["f"].sort_values(ascending=False).head(5)
    sha = hashlib.sha256(E8K.read_bytes()).hexdigest()
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board": board,
        "base_lb1g": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_base, idx)},
        "data": {"file": "edgar_8k_daily_20261221.csv", "sha256": sha, "rows": nrows,
                 "range": [d0, d1], "manifest": "미등록"},
        "signal": {"def": "s=ln(mean21/mean252 of count_8k); z=expanding z of s (min 252); f=clip(z,0,2)/2; lag 1",
                   "first_signal_date": first_sig,
                   "f_mean_daily": round(float(f0.mean()), 3), "f_gt0_share_daily": round(float(f_pos.mean()), 3),
                   "episodes": episodes,
                   "top_days": {str(k.date()): round(float(v), 3) for k, v in top.items()},
                   "key_days": key_days},
        "variants": variants,
        "any_pass": bool(any_pass),
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
