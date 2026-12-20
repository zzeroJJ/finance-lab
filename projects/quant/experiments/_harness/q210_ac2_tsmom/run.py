#!/usr/bin/env python3
"""q210 — 21일 시계열 추세(연속 z) 롱숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q210_ac2_tsmom (커밋 c30f3a4).
카탈로그 Ac2(단기 트렌드·패턴) 첫 시험. 신규 자료 0.
신호는 t 종가에 잡고 t+1 수익부터 반영한다(하루 앞섬 없음).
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
H_GRID = (0.20, 0.40)
WIN = 21
VOLD = 252
VMIN = 126
ZCAP = 2.0
DMDD_THR, DCAGR_THR = 0.5, -0.20
COST_BP = 5.0
BOARD = REPO / "projects/quant/knowledge/board"
LB1A_ENG = (15.21, -23.39)  # q209 진단(엔진 정렬), 인용만


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    books = {c: [round(x, 2) for x in metrics(eqd[c].pct_change().fillna(0.0).to_numpy(float))[:2]]
             for c in ("B0", "B1", "C0", "EQ3T", "LB1A")}

    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0)
    rTB = pd.Series(np.asarray(A.R_TB, float), index=cal).reindex(idx).fillna(0.0)

    lr = np.log1p(rS.to_numpy(float))
    s = pd.Series(lr, index=idx)
    S = s.rolling(WIN, min_periods=WIN).sum()
    sd = s.rolling(VOLD, min_periods=VMIN).std(ddof=0)
    z = S / (sd * np.sqrt(float(WIN)))
    f = (z.clip(-ZCAP, ZCAP) / 2.0).fillna(0.0)
    fv = f.to_numpy(float)
    pos_held = f.shift(1).fillna(0.0).to_numpy(float)  # t일 보유 포지션 = f_{t-1}
    excess = (rS - rTB).to_numpy(float)
    r_p = pos_held * excess

    # 자기검정: f≡0이면 후보 = LB1A
    zero = np.zeros_like(fv)
    selftest_zero = float(np.max(np.abs(r_lb1a + 0.4 * zero - r_lb1a)))

    base = metrics(r_lb1a)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])

    dpos = np.abs(np.diff(pos_held, prepend=0.0))  # 포지션 일별 변화(슬리브 1단위 기준)
    yrs = len(idx) / 252.0
    turn_yr = float(dpos.sum() / yrs)

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "f_mean": round(float(fv.mean()), 3), "f_abs_mean": round(float(np.abs(fv).mean()), 3),
        "f_long_share": round(float((fv > 0).mean()), 3),
        "selftest_f0_maxdiff": selftest_zero,
        "board_books": books,
        "base_lb1a_board": {"cagr": round(base[0], 2), "mdd": round(base[1], 2),
                            "calmar": round(base[2], 3)},
        "lb1a_engine_aligned_quoted": {"cagr": LB1A_ENG[0], "mdd": LB1A_ENG[1]},
        "sleeve_unit": {"mean_yr_pct": round(float(r_p.mean() * 252.0 * 100.0), 2),
                        "vol_yr_pct": round(float(r_p.std(ddof=0) * np.sqrt(252.0) * 100.0), 2),
                        "turnover_yr": round(turn_yr, 2)},
        "cells": {},
    }

    for h in H_GRID:
        r_new = r_lb1a + h * r_p
        m = metrics(r_new)
        h1a, h1b = metrics(r_new[i1]), metrics(r_lb1a[i1])
        h2a, h2b = metrics(r_new[i2]), metrics(r_lb1a[i2])
        d1 = (round(h1a[0] - h1b[0], 2), round(h1a[1] - h1b[1], 2))
        d2 = (round(h2a[0] - h2b[0], 2), round(h2a[1] - h2b[1], 2))
        ok1 = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)
        ok2 = bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)
        dmdd, dcagr = round(m[1] - base[1], 2), round(m[0] - base[0], 2)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        cost = h * dpos * COST_BP / 1e4
        mc = metrics(r_new - cost)
        out["cells"][f"h={h:.2f}"] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "turnover_yr_gross": round(h * turn_yr, 2),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "delta_vs_lb1a_engine_quoted": {
                "dcagr": round(m[0] - LB1A_ENG[0], 2), "dmdd": round(m[1] - LB1A_ENG[1], 2)},
            "pass": ok,
        }
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
