#!/usr/bin/env python3
"""q196 — 총노출 상한 2.0에서 세 책(C0·EQ3T·LB1) 중 무엇이 가장 좋은가.

새 백테스트가 아니다. 보드 곡선(equity_daily.csv)의 일별 수익을 배율에 대해
정확히 분해해 다시 조립한다. 엔진의 일별 수익은
    r_t = L*mix_t - (L-1)*fin_t,   fin_t = T-bill + 2.0%/yr
이므로 mix_t = (r_t + (L-1)*fin_t)/L 로 되돌릴 수 있고, 비중은 L에 비례하므로
gross_t(L') = L'*gross_t(L)/L 이다. 회전 비용은 보드 곡선 규약대로 0이다.

두 가지 상한 방식을 본다.
  A 상수 배율: 평균 gross = 2.0 이 되게 L'을 고른다.
  B 매일 상한: s_t = min(1, 2.0/gross_t(L)) 로 그날그날 자른다(2배 ETF만 쓰는 경우).
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "projects/quant/code/c0_lib.py").exists())
sys.path.insert(0, str(REPO / "projects/quant/code"))

BOARD = REPO / "projects/quant/knowledge/board"
LO, HI = "2004-01-02", "2026-11-30"
CAP = 2.0
LEV = {"C0": 1.0, "EQ3T": 2.086, "LB1": 1.95}
SPREAD = 0.02

os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

cal = pd.DatetimeIndex(A.CAL)
fin = pd.Series(np.asarray(A.R_TB, float), index=cal) + SPREAD / 252.0

eq = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
w = pd.read_csv(BOARD / "weights_monthly.csv", parse_dates=["decision_date"])
gross_m = {b: w[w.book == b].set_index("decision_date")["gross"].sort_index() for b in ("EQ3T", "LB1")}


def gross_daily(book: str, lev: float) -> pd.Series:
    """그 책의 일별 gross (배율 L 기준). C0는 1.0, 나머지는 월별 장부값을 이어 붙인다."""
    if book == "C0":
        return pd.Series(1.0, index=cal)
    g = gross_m[book].reindex(cal, method="ffill")
    return g.fillna(g.iloc[0])


def metrics(r: pd.Series, lo=LO, hi=HI) -> dict:
    s = r.loc[lo:hi].fillna(0.0)
    e = (1 + s).cumprod()
    yrs = len(s) / 252.0
    cagr = e.iloc[-1] ** (1 / yrs) - 1
    mdd = (e / e.cummax() - 1).min()
    return {"cagr": round(float(cagr) * 100, 2), "mdd": round(float(mdd) * 100, 2),
            "calmar": round(float(cagr / abs(mdd)), 3), "n": int(len(s)),
            "mdd_trough": str(e.idxmin().date()) if False else str((e / e.cummax() - 1).idxmin().date())}


out: dict = {"window": [LO, HI], "cap": CAP, "rows": {}}

for book in ("C0", "EQ3T", "LB1"):
    L = LEV[book]
    r = eq[book].pct_change()
    mix = (r + (L - 1.0) * fin.reindex(r.index)) / L
    g = gross_daily(book, L).reindex(r.index)
    row = {"lev_now": L, "gross_mean_now": round(float(g.loc[LO:HI].mean()), 3),
           "now": metrics(r), "gross_max_now": round(float(g.loc[LO:HI].max()), 3)}
    # A 상수 배율
    LA = L * CAP / float(g.loc[LO:HI].mean())
    rA = LA * mix - (LA - 1.0) * fin.reindex(r.index)
    row["A"] = {"lev": round(LA, 3), "gross_mean": round(float(g.loc[LO:HI].mean() * LA / L), 3),
                "gross_max": round(float(g.loc[LO:HI].max() * LA / L), 3), **metrics(rA)}
    # B 매일 상한
    s = (CAP / (L * g)).clip(upper=1.0).fillna(1.0)
    Leff = s * L
    rB = Leff * mix - (Leff - 1.0) * fin.reindex(r.index)
    row["B"] = {"gross_mean": round(float((g * s).loc[LO:HI].mean()), 3),
                "gross_max": round(float((g * s).loc[LO:HI].max()), 3),
                "cut_pct": round(float((s < 1.0).loc[LO:HI].mean()) * 100, 1),
                "lev_mean": round(float(Leff.loc[LO:HI].mean()), 3), **metrics(rB)}
    out["rows"][book] = row

# 기준선
for b in ("B0", "B1"):
    out["rows"][b] = {"now": metrics(eq[b].pct_change())}

(HERE / "cap2.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
for k, v in out["rows"].items():
    print(k, json.dumps(v, ensure_ascii=False))
