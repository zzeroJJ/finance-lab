#!/usr/bin/env python3
"""q223 — 브레드스 문턱 밴드(중심 0.5)로 q203 A의 C0′를 바꾸면 LB1A의 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q223_breadth_band.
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
HS = (0.15, 0.25)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
BOARD = REPO / "projects/quant/knowledge/board"
SEC = REPO / "data/raw/sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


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


def breadth(cal, win):
    out = []
    for c in SECTORS:
        px = pd.read_csv(SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = px.reindex(cal).ffill()
        ma = px.rolling(win, min_periods=win).mean()
        out.append((px > ma).astype(float).where(ma.notna()))
    return pd.concat(out, axis=1).mean(axis=1)


def band(b, h):
    return np.clip((b - (0.5 - h)) / (2.0 * h), 0.0, 1.0)


def main():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    eqd = eqd.loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    r_c0 = eqd["C0"].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    rB = pd.Series(np.asarray(A.R_B10, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)

    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w.book == "C0"].copy()
    w["decision_date"] = pd.to_datetime(w["decision_date"])
    w = w.sort_values("decision_date").set_index("decision_date")
    wS = w["SPX"].reindex(idx, method="ffill").fillna(1.0).to_numpy(float)

    b200 = breadth(cal, 200)
    b_m = b200.reindex(w.index).reindex(idx, method="ffill").fillna(0.5).to_numpy(float)

    # 기준 재구성 (q203 A 그대로: f=b)
    wd_base = wS * b_m
    r_c0a_base = wd_base * rS + (1.0 - wd_base) * rB
    r_lb1 = r_lb1a - 0.5 * (r_c0a_base - r_c0)
    lb1_re = metrics(r_lb1)

    # 자기검정: h=0.5 -> f=b -> 보드 LB1A와 같아야 함
    f_self = band(b_m, 0.5)
    wd_self = wS * f_self
    r_self = r_lb1 + 0.5 * ((wd_self * rS + (1.0 - wd_self) * rB) - r_c0)
    self_maxdiff = float(np.max(np.abs(r_self - r_lb1a)))

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for h in HS:
        f_h = band(b_m, h)
        wd = wS * f_h
        r_c0a = wd * rS + (1.0 - wd) * rB
        r_var = r_lb1 + 0.5 * (r_c0a - r_c0)
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1 = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2 = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)
        ok2 = bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        extra_w = wS * (1.0 - f_h)
        dw = np.abs(np.diff(extra_w, prepend=extra_w[0]))
        cost = np.zeros_like(r_var)
        cost[1:] = dw[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"h_{h:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dw.mean() * 252), 2),
            "f_mean": round(float(f_h.mean()), 3),
            "f_eq0_share": round(float((f_h <= 0).mean()), 3),
            "f_eq1_share": round(float((f_h >= 1).mean()), 3),
            "wS_eff_mean": round(float(wd.mean()), 3),
            "pass": ok,
        }

    # 월말 b와 f 분포 (결정일 표본)
    dec = pd.DataFrame({"b": b_m, "wS": wS}, index=idx)
    dmask = idx.isin(w.index)
    bd = dec.loc[dmask, "b"]

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "ref_lb1_reconstructed": {"cagr": round(lb1_re[0], 2), "mdd": round(lb1_re[1], 2)},
        "breadth_monthly": {"n_decisions": int(dmask.sum()), "mean": round(float(bd.mean()), 3),
                            "min": round(float(bd.min()), 3), "max": round(float(bd.max()), 3),
                            "above_0.65_share": round(float((bd > 0.65).mean()), 3),
                            "below_0.35_share": round(float((bd < 0.35).mean()), 3)},
        "monthly_f_base_mean": round(float(b_m.mean()), 3),
        "self_test_max_diff": self_maxdiff,
        "variants": variants,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
