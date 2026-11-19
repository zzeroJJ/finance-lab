"""q032 — C4 R0329 재검증.

사전등록: projects/quant/prereg.md §q032_r0329_c4_reverification.
실행: /home/rakazo/venv/bin/python run.py

책(규칙 동결, 0001_quant watch_c4.py)
- C4 = (1-w) C0 + w R0273-ETF, w = 0.30 if (S&P 종가 < 12개월 평균) 또는 C0 branch == INFL else 0.10
- 슬리브: IEF·BWX·DBC·GLD·USO, 각 3개월 초과수익 > 0이면 1/5, 아니면 현금
- C0 카드만 오프셋 k=-5..+5, 판정은 11 오프셋 평균 · 5bp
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
LO, HI = "2008-01", "2026-10"
HALVES = (("2008-01", "2016-12"), ("2017-01", "2026-10"))
EPI = (("2008-01", "2009-02"), ("2020-02", "2020-04"), ("2022-01", "2022-10"))
SEED = 20261119
ASSETS = Q6B.ASSETS
DATA_END = A.END


def run() -> dict:
    tb = S.tb_month()
    S_cards = {bp: S.etf_card(tb, float(bp)) for bp in BPS}
    out = {"exp": "q032_r0329_c4_reverification", "prereg": "7844df1",
           "window": [LO, HI], "data_end": DATA_END, "ks": list(KS), "bps": list(BPS),
           "params": {"w_high": 0.30, "w_low": 0.10, "look": 3, "seed": SEED},
           "books": {}, "kickoff": {}, "diag": {}, "halves": {}, "episodes": {}, "w_fixed": {}}

    per = {bp: {} for bp in BPS}
    for bp in BPS:
        A.COST_BPS = float(bp)
        s_card = S_cards[bp][0]
        for k in KS:
            b = Q6B.monthly_books(k)
            D = pd.DatetimeIndex(b["m"]["D"])
            c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
            T = b["T"]
            lab = pd.PeriodIndex(T.index, freq="M")
            spx_all = pd.Series(b["m"]["spx_price"].to_numpy(float), index=pd.PeriodIndex(b["m"].index, freq="M"))
            spx = spx_all.reindex(lab)
            sma = spx_all.rolling(12, min_periods=12).mean().reindex(lab)
            down = (spx < sma).to_numpy()
            infl = (T["branch"].astype(str).to_numpy() == "INFL")
            w = pd.Series(np.where(down | infl, 0.30, 0.10), index=lab)
            idx = c0.index.intersection(s_card.index).intersection(w.index)
            c0i, si, wi = c0.reindex(idx), s_card.reindex(idx), w.reindex(idx)
            blend = (1.0 - wi) * c0i + wi * si
            drift = (wi * (1.0 + si) / (1.0 + blend) - wi).abs()
            c4 = blend - (wi.diff().abs().fillna(wi.iloc[0]) + drift) * bp / 1e4
            per[bp].setdefault("C4", {})[k] = c4
            per[bp].setdefault("C0", {})[k] = c0i
            per[bp].setdefault("S", {})[k] = si
            if bp == 5:
                per[bp].setdefault("C4_w30", {})[k] = (1 - 0.30) * c0i + 0.30 * si
                per[bp].setdefault("C4_w10", {})[k] = (1 - 0.10) * c0i + 0.10 * si
                g = S_cards[bp][1].reindex(idx).fillna(0.0)
                out["diag"].setdefault("w30_share", []).append(round(float((wi >= 0.299).mean()), 3))
                out["diag"].setdefault("gross_mean", []).append(round(float(g.mean()), 3))
        # B0 / B1
        b = Q6B.monthly_books(0)
        D = pd.DatetimeIndex(b["m"]["D"])
        for nm, ww in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
            per[bp].setdefault(nm, {})[0] = S.mret_daily(A.simulate(ASSETS[list(ww)], pd.DataFrame([ww] * len(D), index=D), fin_mode="tb")["r"])
    A.COST_BPS = 5.0

    for nm in ("B0", "B1", "C0", "S", "C4", "C4_w30", "C4_w10"):
        if nm not in per[5]:
            continue
        out["books"][nm] = {f"{bp}bp": S.metrics_m(S.avg_over_k(per[bp][nm]), tb, LO, HI) for bp in BPS if nm in per[bp]}
        if nm in ("C4", "C0"):
            out["books"][nm]["k0_5bp"] = S.metrics_m(per[5][nm][0], tb, LO, HI)

    c4 = S.avg_over_k(per[5]["C4"]); c0 = S.avg_over_k(per[5]["C0"])
    m4, m0 = S.metrics_m(c4, tb, LO, HI), S.metrics_m(c0, tb, LO, HI)
    out["kickoff"] = {"C4_5bp": m4, "C0_5bp": m0,
                      "d_cagr": round(m4["cagr"] - m0["cagr"], 2),
                      "d_mdd": round(m4["mdd"] - m0["mdd"], 2),
                      "d_sharpe": round(m4["sharpe"] - m0["sharpe"], 3),
                      "repro": {"cagr_band": [10.26, 14.26], "mdd_band": [-25.5, -15.5]}}

    a = c4[(c4.index >= pd.Period(LO, "M")) & (c4.index <= pd.Period(HI, "M"))]
    bb = c0[(c0.index >= pd.Period(LO, "M")) & (c0.index <= pd.Period(HI, "M"))]
    j = pd.concat([a, bb], axis=1).dropna()
    rf = tb.reindex(j.index).fillna(0.0)
    boot = Q.mbb_pair(j.iloc[:, 0], rf, j.iloc[:, 1], rf, block=24, boots=2000, seed=SEED)
    out["boot"] = boot
    out["mde_sharpe"] = round(2.8 * float(boot["sd_sharpe"]), 3)

    for i, (lo, hi) in enumerate(HALVES):
        me, m0_ = S.metrics_m(c4, tb, lo, hi), S.metrics_m(c0, tb, lo, hi)
        out["halves"][f"h{i+1}_{lo}_{hi}"] = {"C4": me, "C0": m0_,
                                              "d_sharpe": round(me["sharpe"] - m0_["sharpe"], 3),
                                              "d_cagr": round(me["cagr"] - m0_["cagr"], 2),
                                              "d_mdd": round(me["mdd"] - m0_["mdd"], 2)}

    per_k, win = {}, 0
    for k in KS:
        me, m0_ = S.metrics_m(per[5]["C4"][k], tb, LO, HI), S.metrics_m(per[5]["C0"][k], tb, LO, HI)
        d = round(me["sharpe"] - m0_["sharpe"], 3)
        per_k[k] = d
        win += int(d > 0)
    out["per_k_d_sharpe"] = per_k
    out["k_wins"] = win

    for lo, hi in EPI:
        out["episodes"][f"{lo}~{hi}"] = {nm: S.metrics_m(S.avg_over_k(per[5][nm]), tb, lo, hi, min_months=3)
                                         for nm in ("C0", "C4", "S")}

    crit = {
        "R1_cagr": bool(10.26 <= m4["cagr"] <= 14.26),
        "R1_mdd": bool(-25.5 <= m4["mdd"] <= -15.5),
        "R2_dsharpe": bool(m4["sharpe"] - m0["sharpe"] >= 0.050),
        "R2_dmdd": bool(m4["mdd"] - m0["mdd"] > 0),
        "R2_dcagr": bool(m4["cagr"] - m0["cagr"] >= 0),
        "R2_p": bool(boot["p_sharpe_le0"] < 0.10),
        "R2_halves": all(v["d_sharpe"] > 0 for v in out["halves"].values()),
    }
    out["criteria"] = crit
    out["repro"] = "재현" if (crit["R1_cagr"] and crit["R1_mdd"]) else "재현 실패"
    out["edge"] = "우위" if all(crit[k2] for k2 in crit if k2.startswith("R2")) else "우위 미달"
    out["verdict"] = f"{out['repro']}·{out['edge']}"
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print(json.dumps({"verdict": out["verdict"], "C4": m4, "C0": m0,
                      "d": [out["kickoff"]["d_cagr"], out["kickoff"]["d_mdd"], out["kickoff"]["d_sharpe"]],
                      "boot": boot, "criteria": crit, "kwins": win, "halves": out["halves"]},
                     indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    run()
