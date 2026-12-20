#!/usr/bin/env python3
"""q209 — EQ3T의 C0 다리에 브레드스 필터를 넣은 EQ3T′가 EQ3T보다 나은가.

사전등록: projects/quant/prereg.md §q209_eq3t_breadth (커밋 c8619fd).
q203 A의 C0′(주식 wS×f, 10년물 1−wS×f)를 EQ3T의 C0 1/3 다리에 적용한다.
r_EQ3T′ = r_EQ3T + (1.761/3)·(r_C0′ − r_C0).

판정은 사전등록 문구대로 q203 A와 같은 정렬(결정일 값 ffill, 고정가중 차분)로 낸다.
같은 실행에서 정렬·드리프트를 엔진(c0_lib.simulate) 기준으로 맞춘 진단 판도 계산한다.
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
os.environ.setdefault("C0_EXE_LAG", "0")
import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
DMDD_THR, DCAGR_THR = 0.5, -0.20
COST_BP = 5.0
LEV_EQ3T = 1.761
BOARD = REPO / "projects/quant/knowledge/board"
SEC = REPO / "data/raw/sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def breadth(cal: pd.DatetimeIndex) -> pd.Series:
    """q203 A의 브레드스: 9개 SPDR 섹터 조정종가가 200일선 위인 비율."""
    out = []
    for c in SECTORS:
        px = pd.read_csv(SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = px.reindex(cal).ffill()
        ma = px.rolling(200, min_periods=200).mean()
        out.append((px > ma).astype(float).where(ma.notna()))
    return pd.concat(out, axis=1).mean(axis=1)


def halves(idx, r_new, r_base):
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    out = {}
    for nm, m in (("h1", i1), ("h2", i2)):
        a, b = metrics(r_new[m]), metrics(r_base[m])
        out[nm] = {"cagr": round(a[0], 2), "mdd": round(a[1], 2),
                   "dcagr": round(a[0] - b[0], 2), "dmdd": round(a[1] - b[1], 2)}
        out[nm]["ok"] = bool(out[nm]["dmdd"] >= 0 and out[nm]["dcagr"] >= DCAGR_THR)
    return out


def main() -> int:
    A.COST_BPS = 0.0
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    eqd = eqd.loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r = {c: eqd[c].pct_change().fillna(0.0).to_numpy(float) for c in eqd.columns}
    lb1a_board = metrics(r["LB1A"])

    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    rB = pd.Series(np.asarray(A.R_B10, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)

    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w.book == "C0"].copy()
    w["decision_date"] = pd.to_datetime(w["decision_date"])
    w = w.sort_values("decision_date").set_index("decision_date")
    wS = w["SPX"].reindex(idx, method="ffill").fillna(1.0).to_numpy(float)

    f_all = breadth(cal)
    f_dec = f_all.reindex(w.index)
    f = f_dec.reindex(idx, method="ffill").fillna(0.5).to_numpy(float)

    # ---- 1) 사전등록 문구대로: q203 A와 같은 정렬(결정일 값 ffill, 고정가중 차분) ----
    wd = wS * f
    r_c0a = wd * rS + (1.0 - wd) * rB
    r_cand = r["EQ3T"] + (LEV_EQ3T / 3.0) * (r_c0a - r["C0"])

    # 자기검정(사전등록): f≡1이면 EQ3T′가 EQ3T와 같아야 한다 → 고정가중 차분은 드리프트 때문에 어긋난다.
    r_c0_fit = wS * rS + (1.0 - wS) * rB
    chk_c0_fixed = float(np.max(np.abs(r_c0_fit - r["C0"])))
    ident = r["EQ3T"] + (LEV_EQ3T / 3.0) * (r_c0_fit - r["C0"])
    chk_ident_fixed = float(np.max(np.abs(ident - r["EQ3T"])))

    base = metrics(r["EQ3T"])
    cand = metrics(r_cand)
    hh = halves(idx, r_cand, r["EQ3T"])
    dmdd = round(cand[1] - base[1], 2)
    dcagr = round(cand[0] - base[0], 2)
    ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and hh["h1"]["ok"] and hh["h2"]["ok"])

    # 5bp 감독: 추가 회전분(결정일마다 |Δ(wS·f)| − |ΔwS|)
    pos = {d: k for k, d in enumerate(idx)}
    extra = 0.0
    base_turn = 0.0
    prev_a, prev_b = 0.0, 0.0
    for k, d in enumerate(w.index):
        if d not in pos:
            continue
        a_, b_ = float(w["SPX"].iloc[k] * f_dec.iloc[k]), float(w["SPX"].iloc[k])
        if k > 0:
            extra += abs(a_ - prev_a) - abs(b_ - prev_b)
            base_turn += abs(b_ - prev_b)
        prev_a, prev_b = a_, b_
    yrs = len(idx) / 252.0
    drag = COST_BP / 1e4 * (LEV_EQ3T / 3.0) * extra

    # ---- 2) 진단: 엔진 정렬(c0_lib.simulate, 결정일 종가 체결 → 다음날 수익부터) ----
    b0 = Q6B.monthly_books(0)
    c0_sim = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b0["C0"], fin_mode="tb")["r"]
    c0_sim.index = pd.DatetimeIndex(c0_sim.index)
    r_c0_sim = np.array(c0_sim.reindex(idx).to_numpy(float))
    r_c0_sim[0] = 0.0
    chk_c0_engine = float(np.max(np.abs(r_c0_sim - r["C0"])))

    tgt = pd.DataFrame({"SPX": w["SPX"] * f_dec, "B10": (1.0 - w["SPX"] * f_dec).clip(lower=0.0)},
                       index=w.index)
    c0p_sim = A.simulate(Q6B.ASSETS[["SPX", "B10"]], tgt, fin_mode="tb")["r"]
    c0p_sim.index = pd.DatetimeIndex(c0p_sim.index)
    r_c0p_sim = np.array(c0p_sim.reindex(idx).to_numpy(float))
    r_c0p_sim[0] = 0.0
    r_cand_e = r["EQ3T"] + (LEV_EQ3T / 3.0) * (r_c0p_sim - r["C0"])
    cand_e = metrics(r_cand_e)
    hh_e = halves(idx, r_cand_e, r["EQ3T"])

    # 보드 LB1A 정렬 점검: LB1 = LB1A − 0.5(r_C0′board − C0), 엔진 정렬 LB1A = LB1 + 0.5(C0′engine − C0)
    lb1_implied = r["LB1A"] - 0.5 * (r_c0a - r["C0"])
    lb1a_fix = lb1_implied + 0.5 * (r_c0p_sim - r["C0"])
    m_lb1 = metrics(lb1_implied)
    m_lb1a_fix = metrics(lb1a_fix)

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "f_mean": round(float(f.mean()), 3), "wS_mean": round(float(wS.mean()), 3),
        "checks": {"fixed_c0_recon_maxdiff": chk_c0_fixed,
                   "fixed_ident_eq3t_maxdiff": chk_ident_fixed,
                   "engine_c0_recon_maxdiff": chk_c0_engine},
        "books": {c: [round(metrics(r[c])[0], 2), round(metrics(r[c])[1], 2)]
                  for c in ("B0", "B1", "C0", "EQ3T", "LB1A")},
        "primary_prereg_q203_alignment": {
            "base_eq3t": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
            "cand_eq3t_breadth": {"cagr": round(cand[0], 2), "mdd": round(cand[1], 2), "calmar": round(cand[2], 3),
                                  "dcagr": dcagr, "dmdd": dmdd},
            "halves": hh,
            "vs_lb1a_dcagr": round(cand[0] - lb1a_board[0], 2),
            "vs_lb1a_dmdd": round(cand[1] - lb1a_board[1], 2),
            "pass": ok},
        "diagnostic_engine_alignment": {
            "cand": {"cagr": round(cand_e[0], 2), "mdd": round(cand_e[1], 2), "calmar": round(cand_e[2], 3),
                     "dcagr": round(cand_e[0] - base[0], 2), "dmdd": round(cand_e[1] - base[1], 2)},
            "halves": hh_e,
            "c0p_engine": [round(metrics(r_c0p_sim)[0], 2), round(metrics(r_c0p_sim)[1], 2)],
            "lb1_implied": [round(m_lb1[0], 2), round(m_lb1[1], 2)],
            "lb1a_engine_aligned": [round(m_lb1a_fix[0], 2), round(m_lb1a_fix[1], 2)],
        },
        "cost5bp_monitor": {"extra_turnover_yr": round(extra / yrs, 3),
                            "base_c0_turnover_yr": round(base_turn / yrs, 3),
                            "cagr_drag_pctp": round(-drag * 100.0, 3)},
        "verdict": "채택" if ok else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
