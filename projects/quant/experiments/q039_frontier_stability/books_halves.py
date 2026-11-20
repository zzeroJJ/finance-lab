"""q039 — q037 책 8종의 두 반쪽 계산(H1·H2·전 구간).

사전등록: projects/quant/prereg.md §q039_frontier_stability (daa7dfb).

계열 구성은 q037 run.py와 같은 코드·같은 인자다(비용 5bp, 조달 rf+0.4%/12).
C0L의 고정 배율은 q037 result.json의 c0l_L(2.086)을 그대로 쓴다. 반쪽마다 다시 재면
반쪽 사이에 다른 책이 되기 때문이다.
"""
from __future__ import annotations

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

BP = 5.0
TB_FIN = 0.004
KS = A.KS
ASSETS = Q6B.ASSETS
WINS = {"H1": ("2004-01", "2015-04"), "H2": ("2015-05", "2026-08"), "FULL": ("2004-01", "2026-08")}


def fixed_lev(r: pd.Series, tb: pd.Series, L: float) -> pd.Series:
    t = tb.reindex(r.index).fillna(0.0)
    return L * r - (L - 1.0) * (t + TB_FIN / 12.0)


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    G = S.gold_card(tb, BP)
    T = S.tsmom_card(tb, BP)
    S_etf = S.etf_card(tb, BP)

    per: dict[str, dict[int, pd.Series]] = {}

    b0 = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b0["m"]["D"])
    for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
        per[nm] = {0: S.mret_daily(A.simulate(ASSETS[list(w)], pd.DataFrame([w] * len(D0), index=D0),
                                              fin_mode="tb")["r"])}

    for k in KS:
        b = Q6B.monthly_books(k)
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

        Tb = b["T"]
        lab = pd.PeriodIndex(Tb.index, freq="M")
        spx_all = pd.Series(b["m"]["spx_price"].to_numpy(float),
                            index=pd.PeriodIndex(b["m"].index, freq="M"))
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

    q37 = json.loads((EXP / "q037_pareto_frontier" / "result.json").read_text())
    L = float(q37["diag"]["c0l_L"])
    per["C0L"] = {k: fixed_lev(per["C0"][k], tb, L) for k in KS}

    out = {"exp": "q039_frontier_stability", "prereg": "daa7dfb", "bp": BP, "c0l_L": L,
           "windows": WINS, "books": {}}
    for nm in ("B0", "B1", "C0", "C0L", "R0430", "EQ3T", "LB1", "C4"):
        r = S.avg_over_k(per[nm])
        out["books"][nm] = {w: S.metrics_m(r, tb, lo, hi) for w, (lo, hi) in WINS.items()}

    HERE.joinpath("books.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n",
                                           encoding="utf-8")
    for nm, v in out["books"].items():
        print(nm, {w: (v[w]["cagr"], v[w]["mdd"], v[w]["months"]) for w in WINS}, flush=True)
    return out


if __name__ == "__main__":
    main()
