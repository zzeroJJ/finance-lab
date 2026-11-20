"""q044 — 슬리브 하나만 쓴 2다리 책이 3다리 책(EQ3T·LB1)을 이기는가.

사전등록: projects/quant/prereg.md §q044_single_sleeve (758388d).

책: B(w, X) = w*C0 + (1-w)*X, X ∈ {G, T}, w ∈ 0.1..0.9
비교: EQ3T = 1/3 C0 + 1/3 G + 1/3 T (변동성 목표 L 2.086), LB1 = 0.5 C0 + 0.5 T (L 적용)
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

# q043의 계열 생성기 재사용(총수익 규약 통일)
spec = importlib.util.spec_from_file_location(
    "q043_run", EXP / "q043_credit_sleeve" / "run.py")
Q43 = importlib.util.module_from_spec(spec)
sys.modules["q043_run"] = Q43
spec.loader.exec_module(Q43)

BP = 5.0
LO, HI = "2004-01", "2026-08"
H1 = ("2004-01", "2015-04")
H2 = ("2015-05", "2026-08")
TOL = 0.05
L43 = 2.086          # q037 EQ3T의 고정 배율(전 구간에서 한 번 정한 값)
WS = [round(0.1 * i, 1) for i in range(1, 10)]
ASSETS = Q6B.ASSETS


def to_lev(r: pd.Series, tb: pd.Series, L: float) -> pd.Series:
    t = tb.reindex(r.index).fillna(0.0)
    return L * r - (L - 1.0) * (t + 0.004 / 12.0)


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()

    def total_with_cash(card) -> pd.Series:
        ret, wts = card
        gross = wts.abs() if isinstance(wts, pd.Series) else wts.abs().sum(axis=1)
        gross = gross.reindex(ret.index).fillna(0.0)
        return ret + (1.0 - gross).clip(lower=0.0) * tb.reindex(ret.index).fillna(0.0)

    G = total_with_cash(S.gold_card(tb, BP))
    T = total_with_cash(S.tsmom_card(tb, BP))
    b = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b["m"]["D"])
    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    b0 = S.mret_daily(A.simulate(ASSETS[["SPX"]], pd.DataFrame({"SPX": 1.0}, index=D0),
                                 fin_mode="tb")["r"])
    b1 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]],
                                 pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=D0),
                                 fin_mode="tb")["r"])

    parts = {"C0": c0, "G": G, "T": T}
    idx = c0.index.intersection(G.index).intersection(T.index)

    # 3다리 책(같은 규약)
    eq3t_raw = Q43.blend(parts, {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, tb)
    eq3t = to_lev(eq3t_raw, tb, L43)
    lb1_raw = Q43.blend(parts, {"C0": 0.5, "T": 0.5}, tb)
    lb1 = to_lev(lb1_raw, tb, L43)

    books = {"B0": b0, "B1": b1, "C0": c0, "EQ3T": eq3t, "LB1": lb1}
    for k, v in books.items():
        print(k, Q43.metrics(v, tb, LO, HI), flush=True)

    ref = {"EQ3T": Q43.metrics(eq3t, tb, LO, HI), "LB1": Q43.metrics(lb1, tb, LO, HI)}
    rows = []
    for X in ("G", "T"):
        for w in WS:
            r = Q43.blend(parts, {"C0": w, X: 1.0 - w}, tb)
            m = Q43.metrics(r, tb, LO, HI)
            r_h1 = r[(r.index >= pd.Period(H1[0], "M")) & (r.index <= pd.Period(H1[1], "M"))]
            r_h2 = r[(r.index >= pd.Period(H2[0], "M")) & (r.index <= pd.Period(H2[1], "M"))]
            m_h1 = Q43.metrics(r_h1, tb, H1[0], H1[1])
            m_h2 = Q43.metrics(r_h2, tb, H2[0], H2[1])
            e_h1 = Q43.metrics(eq3t[(eq3t.index >= pd.Period(H1[0], "M")) & (eq3t.index <= pd.Period(H1[1], "M"))], tb, H1[0], H1[1])
            l_h1 = Q43.metrics(lb1[(lb1.index >= pd.Period(H1[0], "M")) & (lb1.index <= pd.Period(H1[1], "M"))], tb, H1[0], H1[1])
            e_h2 = Q43.metrics(eq3t[(eq3t.index >= pd.Period(H2[0], "M")) & (eq3t.index <= pd.Period(H2[1], "M"))], tb, H2[0], H2[1])
            l_h2 = Q43.metrics(lb1[(lb1.index >= pd.Period(H2[0], "M")) & (lb1.index <= pd.Period(H2[1], "M"))], tb, H2[0], H2[1])

            def dmine(mx, refs):
                return round(min(mx["cagr"] - rf["cagr"] for rf in refs) if False else
                             min(min(mx["cagr"] - rf["cagr"], mx["mdd"] - rf["mdd"]) for rf in refs), 2)

            full = dmine(m, [ref["EQ3T"], ref["LB1"]])
            h1f = dmine(m_h1, [e_h1, l_h1])
            h2f = dmine(m_h2, [e_h2, l_h2])
            rows.append({"sleeve": X, "w_c0": w, "cagr": m["cagr"], "mdd": m["mdd"],
                         "sharpe": m["sharpe"], "vol": m["vol"],
                         "f_full": full, "f_H1": h1f, "f_H2": h2f,
                         "robust": bool(full >= TOL and h1f >= TOL and h2f >= TOL)})
            print(X, w, m["cagr"], m["mdd"], "f", full, "H1", h1f, "H2", h2f, flush=True)

    f_max = max(r["f_full"] for r in rows)
    winners = [r for r in rows if r["robust"]]
    adopt = bool(winners)
    out = {"exp": "q044_single_sleeve", "prereg": "758388d", "window": [LO, HI], "bp": BP,
           "tol": TOL, "lev": L43, "ref": ref, "rows": rows,
           "f_max": f_max, "robust_cells": winners, "n_cells": len(rows),
           "verdict": ("채택: 단순 2다리 책으로 충분" if adopt
                       else "기각: 단순 2다리 책이 3다리 책을 못 이긴다")}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n",
                                      encoding="utf-8")
    print("f_max", f_max, "robust", len(winners), out["verdict"])
    return out


if __name__ == "__main__":
    main()
