"""q041 부표 — 슬리브 단독 성과(B0·B1 포함), 창 끝 2026-08-31."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

BP = 5.0
LO, HI = "2004-01", "2026-08"
ASSETS = Q6B.ASSETS


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    G = S.gold_card(tb, BP)
    T = S.tsmom_card(tb, BP)
    E = S.etf_card(tb, BP)
    b = Q6B.monthly_books(0)
    D = pd.DatetimeIndex(b["m"]["D"])
    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    idx = c0.index
    b0 = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b0["m"]["D"])
    m0 = {}
    for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
        m0[nm] = S.mret_daily(A.simulate(ASSETS[list(w)],
                                         pd.DataFrame([w] * len(D0), index=D0), fin_mode="tb")["r"])
    series = {"B0": m0["B0"], "B1": m0["B1"], "C0": c0,
              "G": G[0].reindex(idx), "T": T[0].reindex(idx), "E": E[0].reindex(idx)}
    out = {}
    for nm, r in series.items():
        out[nm] = S.metrics_m(r, tb, LO, HI)
        print(nm, out[nm], flush=True)
    (HERE / "sleeve_stats.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    return out


if __name__ == "__main__":
    main()
