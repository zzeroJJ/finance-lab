"""q037 — CAGR·MDD 평면의 파레토 프론티어 (측정).

사전등록: projects/quant/prereg.md §q037_pareto_frontier (3de8ff9).
실행: /home/rakazo/venv/bin/python run.py

책 8종을 같은 창·같은 비용(5bp)·같은 조달로 다시 계산한다.
- 창 A 2004-01~2026-08 (금·상품·DXY 공통), 창 B 1990-01~2026-08 (B0·B1·C0·C0L)
- 지배: CAGR_A ≥ CAGR_B+0.05 이고 MDD_A ≥ MDD_B+0.05 (MDD는 음수, 클수록 좋다)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

KS = A.KS
BP = 5.0
LO_A, HI_A = "2004-01", "2026-08"
LO_B, HI_B = "1990-01", "2026-08"
LO_C, HI_C = "2008-01", "2026-08"
TOL = 0.05
ASSETS = Q6B.ASSETS
TB_FIN = 0.004


def fixed_lev(r: pd.Series, tb: pd.Series, L: float) -> pd.Series:
    t = tb.reindex(r.index).fillna(0.0)
    return L * r - (L - 1.0) * (t + TB_FIN / 12.0)


def run() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    G = S.gold_card(tb, BP)
    T = S.tsmom_card(tb, BP)
    S_etf = S.etf_card(tb, BP)

    per: dict[str, dict[int, pd.Series]] = {}

    # B0 / B1
    b0 = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b0["m"]["D"])
    for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
        per[nm] = {0: S.mret_daily(A.simulate(ASSETS[list(w)], pd.DataFrame([w] * len(D0), index=D0), fin_mode="tb")["r"])}

    # C0 계열 · R0430 · EQ3T · LB1 · C4
    for k in KS:
        b = Q6B.monthly_books(k)
        D = pd.DatetimeIndex(b["m"]["D"])
        c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
        idx = c0.index
        g = G[0].reindex(idx)
        t = T[0].reindex(idx)
        gg = G[1].reindex(idx).fillna(0.0)
        tg = T[1].reindex(idx).fillna(0.0)

        per.setdefault("C0", {})[k] = c0
        per.setdefault("R0430", {})[k] = S.mixn({"C0": c0, "G": g}, {"C0": 0.5, "G": 0.5},
                                                {"G": gg}, tb, bp=BP)[0]
        per.setdefault("EQ3T", {})[k] = S.mixn({"C0": c0, "G": g, "T": t},
                                               {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
                                               {"G": gg, "T": tg}, tb, bp=BP)[0]
        per.setdefault("LB1", {})[k] = S.mixn({"C0": c0, "T": t}, {"C0": 0.5, "T": 0.5},
                                              {"T": tg}, tb, bp=BP, cap=3.0)[0]

        # C4: w = 30% if (S&P < 12개월 평균) 또는 C0 branch == INFL else 10%
        Tb = b["T"]
        lab = pd.PeriodIndex(Tb.index, freq="M")
        spx_all = pd.Series(b["m"]["spx_price"].to_numpy(float), index=pd.PeriodIndex(b["m"].index, freq="M"))
        spx = spx_all.reindex(lab)
        sma = spx_all.rolling(12, min_periods=12).mean().reindex(lab)
        down = (spx < sma).to_numpy()
        infl = (Tb["branch"].astype(str).to_numpy() == "INFL")
        w = pd.Series(np.where(down | infl, 0.30, 0.10), index=lab)
        j = c0.index.intersection(S_etf[0].index).intersection(w.index)
        c0i, si, wi = c0.reindex(j), S_etf[0].reindex(j), w.reindex(j)
        blend = (1.0 - wi) * c0i + wi * si
        drift = (wi * (1.0 + si) / (1.0 + blend) - wi).abs()
        c4 = blend - (wi.diff().abs().fillna(wi.iloc[0]) + drift) * BP / 1e4
        per.setdefault("C4", {})[k] = c4

        if k == 0:
            out_diag = {"c0_start": str(c0.index[0]), "c4_start": str(c4.index[0]),
                        "w30_share": round(float((wi >= 0.299).mean()), 3)}

    out = {"exp": "q037_pareto_frontier", "prereg": "3de8ff9", "bp": BP, "tol": TOL,
           "windows": {"A": [LO_A, HI_A], "B": [LO_B, HI_B], "C": [LO_C, HI_C]},
           "books": {}, "diag": out_diag, "ray": {}, "frontier": {}, "frontier_C": {}}

    def met(nm: str, lo: str, hi: str) -> dict:
        return S.metrics_m(S.avg_over_k(per[nm]), tb, lo, hi)

    names = ["B0", "B1", "C0", "C0L", "R0430", "EQ3T", "LB1", "C4"]
    # C0L은 LB1 평균 레버리지로 C0를 고정한 책
    lb_mean_L = float(S.mixn({"C0": per["C0"][0], "T": T[0].reindex(per["C0"][0].index)},
                             {"C0": 0.5, "T": 0.5},
                             {"T": T[1].reindex(per["C0"][0].index).fillna(0.0)},
                             tb, bp=BP, cap=3.0)[1].mean())
    per["C0L"] = {k: fixed_lev(per["C0"][k], tb, lb_mean_L) for k in KS}
    out["diag"]["c0l_L"] = round(lb_mean_L, 3)

    for nm in names:
        out["books"][nm] = {
            "A": met(nm, LO_A, HI_A),
            "B": met(nm, LO_B, HI_B) if nm in ("B0", "B1", "C0", "C0L") else None,
            "C": met(nm, LO_C, HI_C),
        }

    # C0 레버리지 참조선
    for L in (1.0, 1.5, 2.0, 2.5, 3.0):
        r = fixed_lev(per["C0"][0], tb, L)
        out["ray"][f"{L:.1f}"] = S.metrics_m(r, tb, LO_A, HI_A)

    def frontier(win: str, book_list) -> list:
        pts = {nm: out["books"][nm][win] for nm in book_list if out["books"][nm].get(win)}
        keep = []
        for a, ma in pts.items():
            dom = False
            for b, mb in pts.items():
                if a == b or not ma or not mb:
                    continue
                if (mb["cagr"] >= ma["cagr"] + TOL and mb["mdd"] >= ma["mdd"] + TOL
                        and (mb["cagr"] > ma["cagr"] + TOL or mb["mdd"] > ma["mdd"] + TOL)):
                    dom = True
                    break
            if not dom:
                keep.append(a)
        return sorted(keep, key=lambda x: -out["books"][x][win]["cagr"])

    out["frontier"]["A"] = frontier("A", [n for n in names if n != "C4"])
    out["frontier"]["B"] = frontier("B", ["B0", "B1", "C0", "C0L"])
    out["frontier_C"]["all"] = frontier("C", names)

    HERE.joinpath("result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n",
                                            encoding="utf-8")
    print(json.dumps({"winA": {n: out["books"][n]["A"] for n in names}}, indent=1, ensure_ascii=False, default=float))
    print("frontier A", out["frontier"]["A"])
    print("frontier B", out["frontier"]["B"])
    print("frontier C", out["frontier_C"]["all"])
    print("ray", {k: (v["cagr"], v["mdd"]) for k, v in out["ray"].items()})
    return out


if __name__ == "__main__":
    run()
