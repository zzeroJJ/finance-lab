#!/usr/bin/env python3
"""q202 — EQ3T를 섞으면 같은 롱 노출에서 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q202_book_mix (커밋 d2745b6).
보드 곡선(equity_daily.csv)의 일별 수익만 쓴다. 새 백테스트 없음.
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
GRID = (0.6, 0.7, 0.8, 0.9)
THR, ALPHA, NBOOT, BLOCK, SEED = 0.020, 0.10, 2000, 12, 20261215
SPREAD, LONG_TGT = 0.02, 2.195
LONG_LB1, LONG_EQ3T = 2.195, 1.421
BOARD = REPO / "projects/quant/knowledge/board"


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
    eq = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    eq = eq.loc[LO:HI]
    idx = pd.DatetimeIndex(eq.index)
    cal = pd.DatetimeIndex(A.CAL)
    tb = pd.Series(np.asarray(A.R_TB, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float) / 252.0
    rl = eq["LB1"].pct_change().fillna(0.0).to_numpy(float)
    re = eq["EQ3T"].pct_change().fillna(0.0).to_numpy(float)

    mb = metrics(rl)
    out = {"window": [LO, HI], "days": int(len(idx)), "base": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2),
           "calmar": round(mb[2], 3)}, "cells": {}}
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    best = None
    for a in GRID:
        long_a = a * LONG_LB1 + (1 - a) * LONG_EQ3T
        k = LONG_TGT / long_a
        r = k * (a * rl + (1 - a) * re) - (k - 1.0) * (tb + SPREAD / 252.0)
        m = metrics(r)
        p = boot_p(r, rl, idx)
        h1 = metrics(r[i1])[2] - metrics(rl[i1])[2]
        h2 = metrics(r[i2])[2] - metrics(rl[i2])[2]
        dcal = m[2] - mb[2]
        ok = (dcal >= THR) and (m[1] >= mb[1]) and (p <= ALPHA) and (h1 > 0) and (h2 > 0)
        out["cells"]["%.1f" % a] = {"long": round(long_a, 3), "k": round(k, 3),
                                    "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
                                    "dcalmar": round(dcal, 3), "dmdd": round(m[1] - mb[1], 2),
                                    "p": round(p, 4), "h1": round(h1, 3), "h2": round(h2, 3),
                                    "pass": bool(ok)}
        if ok and (best is None or dcal > best[1]):
            best = ("%.1f" % a, dcal)
    out["best"] = best[0] if best else None
    out["verdict"] = "채택" if best else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
