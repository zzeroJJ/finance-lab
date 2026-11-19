"""q031 — R0496 EQ3T 재검증.

사전등록: projects/quant/prereg.md §q031_r0496_eq3t_reverification.
실행: /home/rakazo/venv/bin/python run.py

책(규칙 동결, 0001_quant watch_eq3t.py)
- B = (1/3)C0 + (1/3)G + (1/3)T, G=금 추세 카드, T=TSMOM 5자산 카드
- L = min(0.13/σ36(B), 2/Σ w_i g_i), t월 말 결정 t+1월 적용, 1 초과분 rf+0.4%/12 조달
- C0 카드만 오프셋 k=−5..+5로 다시 만들고, G·T는 월말 카드 하나(r494_lib와 같다)
- 비용 5·10·20bp, 판정은 11 오프셋 평균 · 5bp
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
import qcore as Q  # noqa: E402
import sleeves as S  # noqa: E402

KS = A.KS
BPS = (5, 10, 20)
LO, HI = "2004-01", "2026-08"
HALVES = (("2004-01", "2015-12"), ("2016-01", "2026-08"))
EPI = (("2008-01", "2009-02"), ("2020-02", "2020-04"), ("2022-01", "2022-10"))
SEED = 20261119
ASSETS = Q6B.ASSETS


def month_c0(k: int, bp: float) -> pd.Series:
    A.COST_BPS = float(bp)
    b = Q6B.monthly_books(k)
    s = A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
    return S.mret_daily(s["r"]), b


def run() -> dict:
    tb = S.tb_month()
    G = {bp: S.gold_card(tb, float(bp)) for bp in BPS}
    T = {bp: S.tsmom_card(tb, float(bp)) for bp in BPS}
    books = {bp: {} for bp in BPS}
    diag = {"L": {}, "gross": {}, "c0_branch": None}

    for bp in BPS:
        c0 = {}
        for k in KS:
            r, b = month_c0(k, bp)
            c0[k] = r
            if k == 0:
                diag["c0_branch"] = {str(k_): int(v) for k_, v in b["T"]["branch"].value_counts().items()}
        g = G[bp][0].reindex(pd.PeriodIndex(sorted(set().union(*[set(c.index) for c in c0.values()])), freq="M"))
        t = T[bp][0].reindex(g.index)
        g_gross = G[bp][1].reindex(g.index).fillna(0.0)
        t_gross = T[bp][1].reindex(g.index).fillna(0.0)

        for k in KS:
            idx = c0[k].index
            cards = {"C0": c0[k], "G": g.reindex(idx), "T": t.reindex(idx)}
            gross = {"G": g_gross.reindex(idx), "T": t_gross.reindex(idx)}
            r_eq, L_eq = S.mixn(cards, {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, gross, tb, bp=bp)
            r_43, L_43 = S.mixn({"C0": c0[k], "G": g.reindex(idx)}, {"C0": 0.5, "G": 0.5}, gross, tb, bp=bp)
            books[bp].setdefault("EQ3T", {})[k] = r_eq
            books[bp].setdefault("R0430", {})[k] = r_43
            books[bp].setdefault("C0", {})[k] = c0[k]
            books[bp].setdefault("G", {})[k] = g.reindex(idx).dropna()
            books[bp].setdefault("T", {})[k] = t.reindex(idx).dropna()
            if k == 0:
                diag["L"][f"EQ3T_{bp}"] = {"mean": round(float(L_eq.mean()), 3), "max": round(float(L_eq.max()), 3),
                                           "share_cap2": round(float((L_eq >= 2.0 - 1e-9).mean()), 3),
                                           "share_below1": round(float((L_eq < 1.0).mean()), 3)}
                diag["L"][f"R0430_{bp}"] = {"mean": round(float(L_43.mean()), 3), "max": round(float(L_43.max()), 3)}

        # B0 / B1 (월별)
        b = Q6B.monthly_books(0)
        D = pd.DatetimeIndex(b["m"]["D"])
        A.COST_BPS = 5.0
        for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
            ww = pd.DataFrame([w] * len(D), index=D)
            books[bp].setdefault(nm, {})[0] = S.mret_daily(A.simulate(ASSETS[list(w)], ww, fin_mode="tb")["r"])
        if bp == 5:
            A.COST_BPS = 5.0

    out = {"exp": "q031_r0496_eq3t_reverification",
           "prereg": "7844df1", "window": [LO, HI], "ks": list(KS), "bps": list(BPS),
           "params": {"tv": A.TV, "cap": A.MAX_GROSS, "tb_spread": 0.004, "vol_win": 36, "seed": SEED},
           "books": {}, "kickoff": {}, "diag": diag, "halves": {}, "episodes": {}}

    for nm in ("B0", "B1", "C0", "G", "T", "R0430", "EQ3T"):
        per = {bp: S.avg_over_k(books[bp][nm]) for bp in BPS if nm in books[bp]}
        out["books"][nm] = {f"{bp}bp": S.metrics_m(per[bp], tb, LO, HI) for bp in BPS if nm in books[bp]}
        if nm in ("EQ3T", "R0430", "C0"):
            out["books"][nm]["k0_5bp"] = S.metrics_m(books[5][nm][0], tb, LO, HI)

    # 판정: R1 재현, R2 우위 (vs R0430, 5bp)
    eq = S.avg_over_k(books[5]["EQ3T"]); r43 = S.avg_over_k(books[5]["R0430"])
    m_eq = S.metrics_m(eq, tb, LO, HI); m_43 = S.metrics_m(r43, tb, LO, HI)
    out["kickoff"] = {"EQ3T_5bp": m_eq, "R0430_5bp": m_43,
                      "d_cagr": round(m_eq["cagr"] - m_43["cagr"], 2),
                      "d_mdd": round(m_eq["mdd"] - m_43["mdd"], 2),
                      "d_sharpe": round(m_eq["sharpe"] - m_43["sharpe"], 3),
                      "repro": {"cagr_band": [round(14.14 - 2.0, 2), round(14.14 + 2.0, 2)],
                                "mdd_band": [round(-23.7 - 5.0, 2), round(-23.7 + 5.0, 2)]}}

    # 부트스트랩 (5bp, 11 오프셋 평균)
    a = eq[(eq.index >= pd.Period(LO, "M")) & (eq.index <= pd.Period(HI, "M"))]
    b_ = r43[(r43.index >= pd.Period(LO, "M")) & (r43.index <= pd.Period(HI, "M"))]
    j = pd.concat([a, b_], axis=1).dropna()
    rf = tb.reindex(j.index).fillna(0.0)
    boot = Q.mbb_pair(j.iloc[:, 0], rf, j.iloc[:, 1], rf, block=24, boots=2000, seed=SEED)
    out["boot"] = boot
    out["mde_cagr"] = round(2.8 * float(boot["sd_cagr"]), 3)
    out["mde_note"] = "sd_cagr는 부트스트랩 ΔCAGR 표준편차(%p). MDE = 2.8·SE = 2.8·sd."

    # 반쪽 분할 (ΔSharpe, 5bp)
    for i, (lo, hi) in enumerate(HALVES):
        me = S.metrics_m(eq, tb, lo, hi); m4 = S.metrics_m(r43, tb, lo, hi)
        out["halves"][f"h{i+1}_{lo}_{hi}"] = {"EQ3T": me, "R0430": m4,
                                              "d_sharpe": round(me["sharpe"] - m4["sharpe"], 3),
                                              "d_cagr": round(me["cagr"] - m4["cagr"], 2),
                                              "d_mdd": round(me["mdd"] - m4["mdd"], 2)}

    # 오프셋 승수 (5bp ΔCAGR)
    win = 0
    per_k = {}
    for k in KS:
        me = S.metrics_m(books[5]["EQ3T"][k], tb, LO, HI); m4 = S.metrics_m(books[5]["R0430"][k], tb, LO, HI)
        d = round(me["cagr"] - m4["cagr"], 2)
        per_k[k] = d
        win += int(d > 0)
    out["per_k_d_cagr"] = per_k
    out["k_wins"] = win

    # 에피소드 (5bp, 오프셋 평균)
    for lo, hi in EPI:
        out["episodes"][f"{lo}~{hi}"] = {nm: S.metrics_m(S.avg_over_k(books[5][nm]), tb, lo, hi, min_months=3)
                                         for nm in ("C0", "R0430", "EQ3T")}

    crit = {
        "R1_cagr": bool(12.14 <= m_eq["cagr"] <= 16.14),
        "R1_mdd": bool(-28.7 <= m_eq["mdd"] <= -18.7),
        "R2_dcagr_all_bp": all(out["books"]["EQ3T"][f"{bp}bp"]["cagr"] > out["books"]["R0430"][f"{bp}bp"]["cagr"] for bp in BPS),
        "R2_dmdd": bool(m_eq["mdd"] - m_43["mdd"] > 0),
        "R2_dsharpe": bool(m_eq["sharpe"] - m_43["sharpe"] >= 0.030),
        "R2_p": bool(boot["p_cagr_le0"] < 0.10),
        "R2_halves": all(v["d_sharpe"] > 0 for v in out["halves"].values()),
        "R2_kwins": bool(win >= 8),
    }
    out["criteria"] = crit
    out["repro"] = "재현" if (crit["R1_cagr"] and crit["R1_mdd"]) else "재현 실패"
    out["edge"] = "우위" if all(crit[k] for k in crit if k.startswith("R2")) else "우위 미달"
    out["verdict"] = f"{out['repro']}·{out['edge']}"
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")

    print(json.dumps({"verdict": out["verdict"], "repro": out["repro"], "edge": out["edge"],
                      "EQ3T_5bp": m_eq, "R0430_5bp": m_43,
                      "d": [out["kickoff"]["d_cagr"], out["kickoff"]["d_mdd"], out["kickoff"]["d_sharpe"]],
                      "boot": boot, "criteria": crit, "kwins": win, "halves": out["halves"]},
                     indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    run()
