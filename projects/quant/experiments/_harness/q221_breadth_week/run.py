#!/usr/bin/env python3
"""q221 — 브레드스 갱신 주기를 주간으로 줄이면(100·200일선) LB1A의 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q221_breadth_weight (커밋 e93dc7ea).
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
NS = (100, 200)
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


def weekly_map(b_all, idx):
    """주간: t일은 t일보다 앞선 가장 최근 주 마지막 거래일의 b를 쓴다."""
    per = pd.PeriodIndex(idx, freq="W-FRI")
    by = pd.Series(b_all.values, index=per)
    w_end = by.groupby(level=0).last()
    prev = w_end.shift(1)
    cur = per.map(prev)
    return pd.Series(np.asarray(cur, float), index=idx)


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
    # 월말 200일선 (q203 A 그대로): 결정일 값 ffill
    f_m = b200.reindex(w.index).reindex(idx, method="ffill").fillna(0.5).to_numpy(float)
    wd_m = wS * f_m
    r_c0a_m = wd_m * rS + (1.0 - wd_m) * rB
    r_lb1 = r_lb1a - 0.5 * (r_c0a_m - r_c0)   # 기준 재구성
    lb1_re = metrics(r_lb1)
    self_maxdiff = float(np.max(np.abs((r_lb1 + 0.5 * (r_c0a_m - r_c0)) - r_lb1a)))

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for n in NS:
        b = b200 if n == 200 else breadth(cal, n)
        f_w = weekly_map(b.reindex(idx), idx).fillna(0.5).to_numpy(float)
        wd = wS * f_w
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
        dw = np.abs(np.diff(wd, prepend=wd[0])) * 0.5
        cost = np.zeros_like(r_var)
        cost[1:] = dw[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"n{n}_week"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dw.mean() * 252), 2),
            "f_mean": round(float(f_w.mean()), 3),
            "f_gt0_share": round(float((f_w > 0).mean()), 3),
            "wS_mean_eff": round(float(wd.mean()), 3),
            "pass": ok,
        }

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "ref_lb1_reconstructed": {"cagr": round(lb1_re[0], 2), "mdd": round(lb1_re[1], 2)},
        "daily_breadth200_mean": round(float(np.nanmean(b200.reindex(idx).to_numpy(float))), 3),
        "monthly_f200_mean": round(float(f_m.mean()), 3),
        "self_test_max_diff": self_maxdiff,
        "variants": variants,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
