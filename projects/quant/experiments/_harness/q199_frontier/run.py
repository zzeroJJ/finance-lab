#!/usr/bin/env python3
"""q199 — 보드 프론티어(CAGR·MDD) 지배 관계와 반쪽 안정성.

새 백테스트가 아니다. 보드 곡선(equity_daily.csv)의 일별 수익만 쓴다.
지배 정의는 사전등록(prereg §q199, 커밋 613cfc0)에 잠근 그대로다.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "projects/quant/code").exists())
BOARD = REPO / "projects/quant/knowledge/board"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
TOL = 0.05
BOOKS = ["B0", "B1", "C0", "EQ3T", "LB1"]

eq = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")


def metrics(r: pd.Series, lo: str, hi: str) -> tuple[float, float, float]:
    s = r.loc[lo:hi].fillna(0.0)
    e = (1 + s).cumprod()
    yrs = len(s) / 252.0
    cagr = float(e.iloc[-1] ** (1 / yrs) - 1) * 100
    mdd = float((e / e.cummax() - 1).min()) * 100
    return cagr, mdd, cagr / abs(mdd)


def frontier(pts: dict[str, tuple[float, float]]) -> list[str]:
    keep = []
    for a, (ca, ma) in pts.items():
        dom = False
        for b, (cb, mb) in pts.items():
            if a == b:
                continue
            if cb >= ca + TOL and mb >= ma + TOL:
                dom = True
                break
        if not dom:
            keep.append(a)
    return keep


out: dict = {"window": [LO, HI], "tol": TOL, "halves": [list(H1), list(H2)], "books": {}, "frontier": {}}

for lo, hi in ((LO, HI), H1, H2):
    pts = {b: metrics(eq[b].pct_change(), lo, hi)[:2] for b in BOOKS}
    full = {b: metrics(eq[b].pct_change(), lo, hi) for b in BOOKS}
    f = frontier(pts)
    key = "%s~%s" % (lo, hi)
    out["frontier"][key] = f
    if (lo, hi) == (LO, HI):
        out["books"] = {b: {"cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
                            "dominated": b not in f} for b, v in full.items()}

f1 = set(out["frontier"]["%s~%s" % H1])
f2 = set(out["frontier"]["%s~%s" % H2])
out["retention"] = round(len(f1 & f2) / max(1, len(f1)), 3)
out["F1"], out["F2"] = sorted(f1), sorted(f2)

# 배율 참조선: LB1 곡선을 배율에 대해 분해해 다시 조립(비용 0 규약).
import os
import sys

sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

cal = pd.DatetimeIndex(A.CAL)
tb = pd.Series(np.asarray(A.R_TB, float), index=cal).reindex(eq.index).fillna(0.0)
r = eq["LB1"].pct_change()
mix = (r + (1.47 - 1.0) * tb) / 1.47
line = {}
for L in (1.0, 1.5, 2.0, 2.5, 3.0):
    rr = (L * mix - (L - 1.0) * tb).loc[LO:HI]
    c, m, cm = metrics(rr, LO, HI)
    line["%.1f" % L] = {"cagr": round(c, 2), "mdd": round(m, 2), "calmar": round(cm, 3)}
out["lev_line"] = line

(HERE / "frontier199.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
