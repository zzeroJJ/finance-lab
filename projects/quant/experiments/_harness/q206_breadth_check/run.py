#!/usr/bin/env python3
"""q206 — 브레드스 q203 A가 반쪽 CAGR·MDD와 5bp 비용 뒤에도 통과하는가.

사전등록: projects/quant/prereg.md §q206_breadth_check (커밋 53f9df4).
q203 A와 같은 신호·같은 정렬을 쓴다. 새로 재는 것은 반쪽의 CAGR·MDD 두 축과
결정일 추가 회전 |Δ(wS(1−f))| 에 왕복 c bp(판정 5bp) 를 매긴 값뿐이다.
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
COSTS = (0.0, 5.0, 10.0)
JUDGE_C = 5.0
DMDD_THR, DCAGR_THR = 0.5, -0.20
BOARD = REPO / "projects/quant/knowledge/board"
SEC = REPO / "data/raw/sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def breadth(cal: pd.DatetimeIndex) -> pd.Series:
    out = []
    for c in SECTORS:
        px = pd.read_csv(SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = px.reindex(cal).ffill()
        ma = px.rolling(200, min_periods=200).mean()
        out.append((px > ma).astype(float).where(ma.notna()))
    return pd.concat(out, axis=1).mean(axis=1)


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1 = eqd["LB1"].pct_change().fillna(0.0).to_numpy(float)
    r_c0 = eqd["C0"].pct_change().fillna(0.0).to_numpy(float)

    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    rB = pd.Series(np.asarray(A.R_B10, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)

    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w.book == "C0"].copy()
    w["decision_date"] = pd.to_datetime(w["decision_date"])
    w = w.sort_values("decision_date").set_index("decision_date")
    wS = w["SPX"].reindex(idx, method="ffill").fillna(1.0).to_numpy(float)

    f_all = breadth(cal)
    f_dec = f_all.reindex(w.index)
    f = f_dec.reindex(idx, method="ffill").fillna(0.5).to_numpy(float)

    w_new = wS * f
    r_gross = r_lb1 + 0.5 * (w_new * rS + (1.0 - w_new) * rB - r_c0)

    # 결정일 추가 회전: 후보는 LB1 에 0.5(C0'−C0) 를 더한 것이라 주식·채권 양다리 합이 |Δg| 다.
    g = (w["SPX"] * (1.0 - f_dec)).fillna(0.0)
    dg = g.diff().fillna(0.0)
    pos = idx.get_indexer(pd.DatetimeIndex(g.index))
    turn = np.zeros(len(idx))
    for p, d in zip(pos, dg.to_numpy(float)):
        if p >= 0:
            turn[p] += abs(d)
    yrs_total = len(idx) / 252.0
    turn_yr = float(turn.sum()) / yrs_total

    lb = metrics(r_lb1)
    cells = {}
    for c in COSTS:
        r = r_gross - turn * c / 1e4
        m = metrics(r)
        cells[str(c)] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2),
            "dcagr": round(m[0] - lb[0], 2), "dmdd": round(m[1] - lb[1], 2),
        }

    r5 = r_gross - turn * JUDGE_C / 1e4
    halves = {}
    for c in (0.0, JUDGE_C):
        rc = r_gross - turn * c / 1e4
        for nm, (lo, hi) in (("H1", H1), ("H2", H2)):
            s = (idx >= lo) & (idx <= hi)
            mb = metrics(r_lb1[s])
            mc = metrics(rc[s])
            halves.setdefault(str(c), {})[nm] = {
                "window": [lo, hi], "days": int(s.sum()),
                "lb1": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2)},
                "cand": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2),
                         "dcagr": round(mc[0] - mb[0], 2), "dmdd": round(mc[1] - mb[1], 2)},
                "ok": bool((mc[1] - mb[1] >= 0.0) and (mc[0] - mb[0] >= DCAGR_THR)),
            }

    judge = cells[str(JUDGE_C)]
    h5 = halves[str(JUDGE_C)]
    passed = bool(judge["dmdd"] >= DMDD_THR and judge["dcagr"] >= DCAGR_THR
                  and h5["H1"]["ok"] and h5["H2"]["ok"])
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "f_mean": round(float(f.mean()), 3), "wS_mean": round(float(wS.mean()), 3),
        "wS_new_mean": round(float(w_new.mean()), 3),
        "turnover_yr": round(turn_yr, 3),
        "base_lb1": {"cagr": round(lb[0], 2), "mdd": round(lb[1], 2)},
        "cells": cells, "halves": halves, "judge_c": JUDGE_C,
        "passed": passed, "verdict": "통과" if passed else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
