"""q035 — LB1(R0362) 재검증: C0 50% + TSMOM5-VS 50% + 변동성 목표 레버리지(3배 상한).

사전등록: projects/quant/prereg.md §q035_lb1_r0362_reverify (cf4dc0f).
실행: /home/rakazo/venv/bin/python run.py

책(규칙 동결, 0001_quant docs/models/LB1-C0T1-LEV.md)
- B = 0.5·C0 + 0.5·T
- L_t = min(3.0, 0.13/σ36(B_t)), t월 말 결정 t+1월 적용
- L>1 초과분은 rf+0.4%/12 조달, L<1 잔여는 rf 예치
- 비용 |ΔL| × bp
- 판정 상대: C0L(k = LB1 평균 L)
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
SLO, SHI = "1990-01", "2026-08"
HALVES = (("2004-01", "2015-12"), ("2016-01", "2026-08"))
EPI = (("2008-01", "2009-02"), ("2020-02", "2020-04"), ("2022-01", "2022-10"))
SEED = 20261122
CAP = 3.0
TV = 0.13
TB_FIN = 0.004
ASSETS = Q6B.ASSETS


def month_c0(k: int, bp: float) -> pd.Series:
    A.COST_BPS = float(bp)
    b = Q6B.monthly_books(k)
    s = A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
    return S.mret_daily(s["r"])


def lb1(r_c0: pd.Series, r_t: pd.Series, tb: pd.Series, bp: float, cap: float = CAP,
        tv: float = TV) -> tuple[pd.Series, pd.Series]:
    """B = 0.5C0 + 0.5T, L = min(cap, tv/σ36(B)) 적용, 조달·비용 반영."""
    j = pd.concat([r_c0.rename("c0"), r_t.rename("t")], axis=1).dropna()
    B = 0.5 * j["c0"] + 0.5 * j["t"]
    sg = B.rolling(36, min_periods=12).std() * np.sqrt(12.0)
    L = (tv / sg).clip(upper=cap).shift(1).dropna()
    Bb = B.reindex(L.index)
    rf = tb.reindex(L.index).fillna(0.0)
    e = (L - 1.0).clip(lower=0.0)
    r = np.where(L >= 1.0, L * Bb - e * (rf + TB_FIN / 12.0), L * Bb + (1.0 - L) * rf)
    r = pd.Series(r, index=L.index)
    cost = L.diff().abs().fillna(L.iloc[0] - 1.0).clip(lower=0.0) * bp / 1e4
    return (r - cost).dropna(), L


def c0l(r_c0: pd.Series, L: pd.Series, tb: pd.Series, lo: str, hi: str) -> tuple[pd.Series, float]:
    idx = L.index
    k = float(L[(L.index >= pd.Period(lo, "M")) & (L.index <= pd.Period(hi, "M"))].mean())
    x = r_c0.reindex(idx)
    rf = tb.reindex(idx).fillna(0.0)
    fund = rf + TB_FIN / 12.0
    r = x + (k - 1.0) * (x - fund)
    return pd.Series(r, index=idx).dropna(), k


def run() -> dict:
    tb = S.tb_month()
    T = {bp: S.tsmom_card(tb, float(bp)) for bp in BPS}
    Tlb = {bp: S.tsmom_card(tb, float(bp), gold=S.price("lbma_gold_pm_1d.csv")) for bp in BPS}
    books = {bp: {} for bp in BPS}
    diag = {"L": {}}

    for bp in BPS:
        c0 = {k: month_c0(k, bp) for k in KS}
        t = T[bp][0]
        for k in KS:
            r_lb, L = lb1(c0[k], t, tb, float(bp))
            kk = float(L.mean())
            r_cl, k_used = c0l(c0[k], L, tb, LO, HI)
            books[bp].setdefault("LB1", {})[k] = r_lb
            books[bp].setdefault("C0L", {})[k] = r_cl
            books[bp].setdefault("C0", {})[k] = c0[k]
            books[bp].setdefault("T", {})[k] = t.reindex(r_lb.index)
            if k == 0:
                diag["L"][f"LB1_{bp}"] = {
                    "mean": round(float(L.mean()), 3), "max": round(float(L.max()), 3),
                    "share_cap3": round(float((L >= CAP - 1e-9).mean()), 3),
                    "share_below1": round(float((L < 1.0).mean()), 3),
                    "k_c0l": round(k_used, 4), "first": str(r_lb.index[0]),
                    "median": round(float(L.median()), 3)}
        b = Q6B.monthly_books(0)
        D = pd.DatetimeIndex(b["m"]["D"])
        A.COST_BPS = 5.0
        for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
            ww = pd.DataFrame([w] * len(D), index=D)
            books[bp].setdefault(nm, {})[0] = S.mret_daily(A.simulate(ASSETS[list(w)], ww, fin_mode="tb")["r"])

    out = {"exp": "q035_lb1_r0362", "prereg": "cf4dc0f", "window": [LO, HI], "sens_window": [SLO, SHI],
           "ks": list(KS), "bps": list(BPS),
           "params": {"tv": TV, "cap": CAP, "tb_fin": TB_FIN, "vol_win": 36, "seed": SEED},
           "books": {}, "m1": {}, "m2": {}, "diag": diag, "halves": {}, "episodes": {}, "sens": {}}

    for nm in ("B0", "B1", "C0", "C0L", "T", "LB1"):
        per = {bp: S.avg_over_k(books[bp][nm]) for bp in BPS if nm in books[bp]}
        out["books"][nm] = {f"{bp}bp": S.metrics_m(per[bp], tb, LO, HI) for bp in BPS if nm in books[bp]}
        out["books"][nm]["k0_5bp"] = S.metrics_m(books[5][nm][0], tb, LO, HI)

    lb = S.avg_over_k(books[5]["LB1"])
    cl = S.avg_over_k(books[5]["C0L"])
    m_lb = S.metrics_m(lb, tb, LO, HI)
    m_cl = S.metrics_m(cl, tb, LO, HI)

    out["m1"] = {"legacy": {"cagr": 17.19, "mdd": -19.3, "sharpe": 1.034, "window": "1990-01~2026-09"},
                 "LB1_2004": m_lb, "note": "창이 달라 판정 조건이 아니다"}

    a = lb[(lb.index >= pd.Period(LO, "M")) & (lb.index <= pd.Period(HI, "M"))]
    b_ = cl[(cl.index >= pd.Period(LO, "M")) & (cl.index <= pd.Period(HI, "M"))]
    j = pd.concat([a, b_], axis=1).dropna()
    rf = tb.reindex(j.index).fillna(0.0)
    boot = Q.mbb_pair(j.iloc[:, 0], rf, j.iloc[:, 1], rf, block=24, boots=2000, seed=SEED)
    out["boot"] = boot
    out["mde_sharpe"] = round(2.8 * float(boot["sd_sharpe"]), 4)

    for i, (lo, hi) in enumerate(HALVES):
        me = S.metrics_m(lb, tb, lo, hi)
        mc = S.metrics_m(cl, tb, lo, hi)
        out["halves"][f"h{i+1}_{lo}_{hi}"] = {"LB1": me, "C0L": mc,
                                              "d_sharpe": round(me["sharpe"] - mc["sharpe"], 3),
                                              "d_cagr": round(me["cagr"] - mc["cagr"], 2),
                                              "d_mdd": round(me["mdd"] - mc["mdd"], 2)}

    win, per_k = 0, {}
    for k in KS:
        me = S.metrics_m(books[5]["LB1"][k], tb, LO, HI)
        mc = S.metrics_m(books[5]["C0L"][k], tb, LO, HI)
        d = round(me["sharpe"] - mc["sharpe"], 3)
        per_k[k] = d
        win += int(d > 0)
    out["per_k_d_sharpe"] = per_k
    out["k_wins"] = win

    for lo, hi in EPI:
        out["episodes"][f"{lo}~{hi}"] = {nm: S.metrics_m(S.avg_over_k(books[5][nm]), tb, lo, hi, min_months=3)
                                         for nm in ("C0", "C0L", "LB1")}

    m2 = {"d_sharpe": round(m_lb["sharpe"] - m_cl["sharpe"], 3),
          "d_mdd": round(m_lb["mdd"] - m_cl["mdd"], 2),
          "d_cagr": round(m_lb["cagr"] - m_cl["cagr"], 2),
          "ok_dsharpe": bool(m_lb["sharpe"] - m_cl["sharpe"] >= 0.050),
          "ok_dmdd": bool(m_lb["mdd"] - m_cl["mdd"] > 0),
          "ok_dcagr": bool(m_lb["cagr"] - m_cl["cagr"] >= 0),
          "ok_p": bool(boot["p_sharpe_le0"] < 0.10),
          "ok_halves": all(v["d_sharpe"] > 0 for v in out["halves"].values()),
          "ok_kwins": bool(win >= 8)}
    m2["pass"] = all(m2[k] for k in ("ok_dsharpe", "ok_dmdd", "ok_dcagr", "ok_p", "ok_halves", "ok_kwins"))
    out["m2"] = m2

    if m2["pass"] and out["mde_sharpe"] <= 0.050:
        out["verdict"] = "우위"
    elif m2["pass"]:
        out["verdict"] = "우위 · 미확정(검정력 부족)"
    else:
        out["verdict"] = "미입증"

    # 민감도: 1990~2026 (금은 LBMA 현물), 판정에 쓰지 않음
    for bp in (5,):
        c0s = {k: month_c0(k, bp) for k in (0,)} if False else {k: books[bp]["C0"][k] for k in KS}
        tls = Tlb[bp][0]
        rs = {}
        for k in KS:
            r_lb, L = lb1(c0s[k], tls, tb, float(bp))
            rs[k] = r_lb
        per = S.avg_over_k(rs)
        out["sens"]["LB1_1990_LBMA_5bp"] = S.metrics_m(per, tb, SLO, SHI)
        out["sens"]["LB1_1990_LBMA_seg"] = {
            "1990~2003": S.metrics_m(per, tb, "1990-01", "2003-12"),
            "2004~2026": S.metrics_m(per, tb, "2004-01", HI)}

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=float) + "\n",
                                      encoding="utf-8")
    print(json.dumps({"verdict": out["verdict"], "LB1": m_lb, "C0L": m_cl, "m2": m2, "boot": boot,
                      "mde_sharpe": out["mde_sharpe"], "halves": out["halves"], "kwins": win,
                      "L": diag["L"], "sens": out["sens"]}, indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    run()
