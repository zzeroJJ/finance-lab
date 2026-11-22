"""q053 [사후 기록] — 규약 정정 후 q050 재계산.

사전등록: projects/quant/prereg.md §q053_recount_q050 (eed0cdd).

q050과 같은 조건·배율·노출 맞춤. 다른 점 하나: 혼합은 카드 총수익만 1/3씩 가중하고
T-bill을 다시 더하지 않는다(규약 B, q052 5f7cadc 정정).
판정은 바꾸지 않는다. p를 다시 낸다.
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
sys.path.insert(0, str(REPO / "projects/quant/experiments/q050_conditional_leverage"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q052_drawdown_brake"))

import c0_books as Q6B  # noqa: E402

A = __import__("c0_lib")
A.COST_BPS = 0.0
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402
import q050_mod as Q50  # noqa: E402  (lev_path·lev_ret·stats·get·boot_pair)
import q052_mod as Q52  # noqa: E402  (block_boot: ΔMDD)

A.COST_BPS = 0.0

BP = 0.0
LO, HI = "2004-01", "2026-08"
H1 = ("2004-01", "2015-04")
H2 = ("2015-05", "2026-08")
BASE = 2.086
THR = 0.05


def month_idx(r: pd.Series) -> pd.Series:
    r = r.copy()
    r.index = pd.PeriodIndex(r.index, freq="M")
    return r.groupby(level=0).last()


def mix_eq3t_b(tb: pd.Series) -> pd.Series:
    """규약 B: 카드 총수익만 가중. T-bill 이중 가산 없음."""
    b = Q6B.monthly_books(0)
    c0 = month_idx(S.mret_daily(A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"],
                                          fin_mode="tb")["r"]))
    g = month_idx(S.gold_card(tb, BP)[0])
    t = month_idx(S.tsmom_card(tb, BP)[0])
    D = pd.DataFrame({"C0": c0, "G": g, "T": t}).dropna()
    return (D * (1.0 / 3.0)).sum(axis=1)


def main() -> dict:
    tb = S.tb_month()
    M = mix_eq3t_b(tb)
    spx_m = S.mret_daily(A.R_SPX).add(1.0).cumprod()
    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
    M = M[(M.index >= lo) & (M.index <= hi)]

    base_r = Q50.lev_ret(M, pd.Series(BASE, index=M.index), tb)
    out = {"baseline": {"full": Q50.stats(base_r, tb),
                        "H1": Q50.stats(Q50.get(base_r, H1), tb),
                        "H2": Q50.stats(Q50.get(base_r, H2), tb)},
           "variants": {}, "window": [LO, HI], "note": "사후 재계산, 판정 불변"}

    for mode in ("trend", "vol", "and", "or"):
        L = Q50.lev_path(M, spx_m, mode).reindex(M.index).bfill().fillna(Q50.LEV_LO)
        meanL = float(L.mean())
        k = BASE / meanL
        Lk = (L * k).clip(lower=0.0)
        r = Q50.lev_ret(M, Lk, tb)
        full, h1, h2 = (Q50.stats(r, tb), Q50.stats(Q50.get(r, H1), tb),
                        Q50.stats(Q50.get(r, H2), tb))
        b = out["baseline"]
        d_cagr = round(full["cagr"] - b["full"]["cagr"], 2)
        d_mdd = round(full["mdd"] - b["full"]["mdd"], 2)
        sign_ok = all((v["cagr"] - bv["cagr"]) * (v["mdd"] - bv["mdd"]) > 0
                      for v, bv in ((h1, b["H1"]), (h2, b["H2"])))
        p_cagr = Q50.boot_pair(r, base_r)
        p_mdd, med_mdd = Q52.block_boot(pd.concat([r, base_r], axis=1), seed=11)
        out["variants"][mode] = {
            "full": full,
            "H1": {**h1, "d_cagr": round(h1["cagr"] - b["H1"]["cagr"], 2),
                   "d_mdd": round(h1["mdd"] - b["H1"]["mdd"], 2)},
            "H2": {**h2, "d_cagr": round(h2["cagr"] - b["H2"]["cagr"], 2),
                   "d_mdd": round(h2["mdd"] - b["H2"]["mdd"], 2)},
            "mean_L": round(meanL, 3), "k": round(k, 3),
            "share_high": round(float((L >= Q50.LEV_HI * 0.99).mean()), 3),
            "d_cagr": d_cagr, "d_mdd": d_mdd, "sign_ok": bool(sign_ok),
            "p_dcagr_le0": round(p_cagr, 4), "p_dmdd_le0": round(p_mdd, 4),
            "boot_median_dmdd": round(med_mdd, 2),
        }
        print(mode, json.dumps(out["variants"][mode], ensure_ascii=False), flush=True)

    out["verdict"] = "사후 재계산. q050의 기각 유지. 새 판정 없음."
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1),
                                      encoding="utf-8")
    print("baseline", out["baseline"]["full"])
    return out


if __name__ == "__main__":
    main()
