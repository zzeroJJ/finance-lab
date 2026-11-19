"""q033 — EQ3T 장기 창(금 1990~ 스플라이스) 재검증.

사전등록: projects/quant/prereg.md §q033_r0496_eq3t_longwindow (df91388).
실행: /home/rakazo/venv/bin/python run.py

책(규칙 동결, q031과 같다)
- B = (1/3)C0 + (1/3)G + (1/3)T, G=금 추세 카드, T=TSMOM 5자산 카드
- L = min(0.13/σ36(B), 2/Σ w_i g_i)
- 금 입력만 바뀐다: 2000-08-30 이전은 World Bank 월평균, 이후는 GC=F 종가
- M1: 같은 2004-01~2024-12 창에서 금 두 판의 차이를 잰다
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
LO, HI = "1990-01", "2026-08"
M1_LO, M1_HI = "2004-01", "2024-12"
CUT = pd.Timestamp("2000-08-30")
HALVES = (("1992-01", "2008-06"), ("2008-07", "2026-08"))
EPI = (("2008-01", "2009-02"), ("2020-02", "2020-04"), ("2022-01", "2022-10"))
SEED = 20261120
ASSETS = Q6B.ASSETS


def gcf_daily() -> pd.Series:
    new = S.price("gold_gcf_yahoo_1d.csv")
    old = S.price("gold_gcf_yahoo_1d_20261027.csv")
    old = old[old.index < new.index.min()]
    return pd.concat([old, new]).sort_index()


def gold_ext() -> tuple[pd.Series, pd.Series, dict]:
    """(스플라이스 계열, WB 계열, 진단)"""
    wb = S.price("gold_wb_monthly.csv")
    gcf = gcf_daily()
    pre = wb[wb.index < CUT]
    post = gcf[gcf.index >= CUT]
    ext = pd.concat([pre, post]).sort_index()
    return ext, wb, {"wb_start": str(wb.index.min().date()), "wb_end": str(wb.index.max().date()),
                     "gcf_start": str(gcf.index.min().date()), "gcf_end": str(gcf.index.max().date()),
                     "pre_last": str(pre.index.max().date()), "post_first": str(post.index.min().date())}


def splice_diag(wb: pd.Series, gcf: pd.Series) -> dict:
    """겹치는 구간에서 두 계열의 월별 차이."""
    w = wb.copy()
    g = gcf.groupby([gcf.index.year, gcf.index.month]).last()
    g.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in g.index]) + pd.offsets.MonthEnd(0)
    ov = pd.concat([g.rename("gcf"), w.rename("wb")], axis=1).dropna()
    r = ov.pct_change().dropna()
    tr = (ov / ov.shift(12) - 1.0).dropna()
    same = (np.sign(tr.gcf) == np.sign(tr.wb))
    return {"overlap_months": int(len(ov)), "ret_corr": round(float(r.gcf.corr(r.wb)), 4),
            "mean_abs_diff_pct": round(float((r.gcf - r.wb).abs().mean() * 100), 3),
            "level_ratio_median": round(float((ov.wb / ov.gcf).median()), 4),
            "trend_sign_months": int(len(tr)), "trend_sign_agree": round(float(same.mean()), 4),
            "disagree_months": [str(d) for d in tr.index[(~same).to_numpy()][:40]]}


def month_c0(k: int, bp: float) -> pd.Series:
    A.COST_BPS = float(bp)
    b = Q6B.monthly_books(k)
    s = A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
    return S.mret_daily(s["r"])


def run() -> dict:
    tb = S.tb_month()
    ext, wb, gdiag = gold_ext()
    sd = splice_diag(wb, gcf_daily())

    G = {v: S.gold_card(tb, 5.0, gold=(ext if v == "ext" else wb)) for v in ("ext", "wb")}
    G_gcf = S.gold_card(tb, 5.0)
    T = {v: S.tsmom_card(tb, 5.0, gold=(ext if v == "ext" else wb)) for v in ("ext", "wb")}
    T_gcf = S.tsmom_card(tb, 5.0)

    books = {bp: {} for bp in BPS}
    diag = {"L": {}, "gold_diag": gdiag, "splice": sd}

    for bp in BPS:
        c0 = {k: month_c0(k, bp) for k in KS}
        if bp == 5:
            idx = sorted(set().union(*[set(v.index) for v in c0.values()]))
            gx = G["ext"][0].reindex(pd.PeriodIndex(idx, freq="M"))
            gg = G_gcf[0].reindex(gx.index)
            diag["gold_card_diff"] = {
                "months": int(gx.notna().sum()),
                "sign_flip": int((np.sign(gx.fillna(0)) != np.sign(gg.fillna(0))).sum())}

        for bp2, goldsel in ((bp, "ext"),):
            g = G[goldsel][0]
            t = T[goldsel][0]
            g_gross = G[goldsel][1].reindex(g.index).fillna(0.0)
            t_gross = T[goldsel][1].reindex(t.index).fillna(0.0)
            for k in KS:
                idx = c0[k].index
                gi = g.reindex(idx)
                cards = {"C0": c0[k], "G": gi, "T": t.reindex(idx)}
                gross = {"G": g_gross.reindex(idx), "T": t_gross.reindex(idx)}
                ok = cards["G"].notna() & cards["T"].notna()
                if not ok.any():
                    continue
                first = cards["G"].first_valid_index()
                lo = max(first, cards["T"].first_valid_index())
                sl = slice(lo, None)
                cards = {kk: vv.loc[sl] for kk, vv in cards.items()}
                gross = {kk: vv.loc[sl] for kk, vv in gross.items()}
                r_eq, L_eq = S.mixn(cards, {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, gross, tb, bp=bp)
                r_43, L_43 = S.mixn({"C0": cards["C0"], "G": cards["G"]}, {"C0": 0.5, "G": 0.5}, gross, tb, bp=bp)
                books[bp].setdefault("EQ3T", {})[k] = r_eq
                books[bp].setdefault("R0430", {})[k] = r_43
                books[bp].setdefault("C0", {})[k] = cards["C0"]
                books[bp].setdefault("G", {})[k] = cards["G"]
                books[bp].setdefault("T", {})[k] = cards["T"]
                if k == 0:
                    diag["L"][f"EQ3T_{bp}"] = {
                        "mean": round(float(L_eq.mean()), 3), "max": round(float(L_eq.max()), 3),
                        "share_cap2": round(float((L_eq >= 2.0 - 1e-9).mean()), 3),
                        "share_below1": round(float((L_eq < 1.0).mean()), 3),
                        "first": str(r_eq.index[0])}
                    diag["L"][f"R0430_{bp}"] = {"mean": round(float(L_43.mean()), 3), "max": round(float(L_43.max()), 3)}
                    diag["first_month"] = str(r_eq.index[0])

        # B0 / B1
        b = Q6B.monthly_books(0)
        D = pd.DatetimeIndex(b["m"]["D"])
        A.COST_BPS = 5.0
        for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
            ww = pd.DataFrame([w] * len(D), index=D)
            books[bp].setdefault(nm, {})[0] = S.mret_daily(A.simulate(ASSETS[list(w)], ww, fin_mode="tb")["r"])

    out = {"exp": "q033_eq3t_longwindow", "prereg": "df91388",
           "window": [LO, HI], "m1_window": [M1_LO, M1_HI], "ks": list(KS), "bps": list(BPS),
           "params": {"tv": A.TV, "cap": A.MAX_GROSS, "tb_spread": 0.004, "vol_win": 36, "seed": SEED},
           "books": {}, "m1": {}, "m2": {}, "m3": {}, "diag": diag, "halves": {}, "episodes": {}}

    for nm in ("B0", "B1", "C0", "G", "T", "R0430", "EQ3T"):
        per = {bp: S.avg_over_k(books[bp][nm]) for bp in BPS if nm in books[bp]}
        out["books"][nm] = {f"{bp}bp": S.metrics_m(per[bp], tb, LO, HI) for bp in BPS if nm in books[bp]}
        if nm in ("EQ3T", "R0430", "C0"):
            out["books"][nm]["k0_5bp"] = S.metrics_m(books[5][nm][0], tb, LO, HI)
        # 구간별
        out.setdefault("segments", {})[nm] = {
            "1990~2003": S.metrics_m(per[5], tb, "1990-01", "2003-12"),
            "2004~2026": S.metrics_m(per[5], tb, "2004-01", HI)}

    # ---------------- M1: 스플라이스 오차 ----------------
    m1 = {}
    # WB 판과 GC=F 판을 같은 창에서 따로 계산한다
    tb5 = tb
    eq_ext = S.avg_over_k(books[5]["EQ3T"])
    c0 = {k: books[5]["C0"][k] for k in KS}
    variants = {"ext": (G["ext"], T["ext"]), "wb": (G["wb"], T["wb"]), "gcf": (G_gcf, T_gcf)}
    for v, (gv, tv) in variants.items():
        rs = {}
        for k in KS:
            idx = c0[k].index
            gi = gv[0].reindex(idx)
            cards = {"C0": c0[k], "G": gi, "T": tv[0].reindex(idx)}
            ok = cards["G"].notna() & cards["T"].notna()
            first = max(cards["G"].first_valid_index(), cards["T"].first_valid_index())
            cards = {kk: vv.loc[first:] for kk, vv in cards.items()}
            gross = {"G": gv[1].reindex(cards["C0"].index).fillna(0.0),
                     "T": tv[1].reindex(cards["C0"].index).fillna(0.0)}
            rs[k] = S.mixn(cards, {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, gross, tb5, bp=5.0)[0]
        per = S.avg_over_k(rs)
        m1[v] = S.metrics_m(per, tb5, M1_LO, M1_HI)
        out.setdefault("m1_series", {})[v] = {str(k): round(float(x), 6) for k, x in
                                              per[(per.index >= pd.Period(M1_LO, "M")) & (per.index <= pd.Period(M1_HI, "M"))].items()}
    d_wb = m1["wb"]["cagr"] - m1["gcf"]["cagr"]
    d_sh = m1["wb"]["sharpe"] - m1["gcf"]["sharpe"]
    m1_crit = {"d_cagr_abs": round(abs(d_wb), 3), "d_sharpe_abs": round(abs(d_sh), 4),
               "sign_agree": sd["trend_sign_agree"],
               "ok_d_cagr": bool(abs(d_wb) <= 0.40), "ok_d_sharpe": bool(abs(d_sh) <= 0.040),
               "ok_sign": bool(sd["trend_sign_agree"] >= 0.90)}
    m1_crit["pass"] = all(m1_crit[k] for k in ("ok_d_cagr", "ok_d_sharpe", "ok_sign"))
    out["m1"] = {"books": m1, "criteria": m1_crit}

    # ---------------- M2: 이관 재현 ----------------
    m_eq = S.metrics_m(eq_ext, tb, LO, HI)
    out["m2"] = {"EQ3T_5bp": m_eq,
                 "cagr_band": [12.14, 16.14], "mdd_band": [-28.7, -18.7],
                 "ok_cagr": bool(12.14 <= m_eq.get("cagr", 0) <= 16.14),
                 "ok_mdd": bool(-28.7 <= m_eq.get("mdd", 0) <= -18.7),
                 "first_month": diag.get("first_month"),
                 "ok_first": bool("1990-01" <= str(diag.get("first_month")) <= "1993-12")}

    # ---------------- M3: 우위 ----------------
    eq, r43 = eq_ext, S.avg_over_k(books[5]["R0430"])
    m43 = S.metrics_m(r43, tb, LO, HI)
    a = eq[(eq.index >= pd.Period(LO, "M")) & (eq.index <= pd.Period(HI, "M"))]
    b_ = r43[(r43.index >= pd.Period(LO, "M")) & (r43.index <= pd.Period(HI, "M"))]
    j = pd.concat([a, b_], axis=1).dropna()
    rf = tb.reindex(j.index).fillna(0.0)
    boot = Q.mbb_pair(j.iloc[:, 0], rf, j.iloc[:, 1], rf, block=24, boots=2000, seed=SEED)
    out["boot"] = boot
    out["mde_cagr"] = round(2.8 * float(boot["sd_cagr"]), 3)

    for i, (lo, hi) in enumerate(HALVES):
        me = S.metrics_m(eq, tb, lo, hi)
        m4 = S.metrics_m(r43, tb, lo, hi)
        out["halves"][f"h{i+1}_{lo}_{hi}"] = {"EQ3T": me, "R0430": m4,
                                              "d_sharpe": round(me["sharpe"] - m4["sharpe"], 3),
                                              "d_cagr": round(me["cagr"] - m4["cagr"], 2),
                                              "d_mdd": round(me["mdd"] - m4["mdd"], 2)}

    win, per_k = 0, {}
    for k in KS:
        me = S.metrics_m(books[5]["EQ3T"][k], tb, LO, HI)
        m4 = S.metrics_m(books[5]["R0430"][k], tb, LO, HI)
        d = round(me["cagr"] - m4["cagr"], 2)
        per_k[k] = d
        win += int(d > 0)
    out["per_k_d_cagr"] = per_k
    out["k_wins"] = win

    for lo, hi in EPI:
        out["episodes"][f"{lo}~{hi}"] = {nm: S.metrics_m(S.avg_over_k(books[5][nm]), tb, lo, hi, min_months=3)
                                         for nm in ("C0", "R0430", "EQ3T")}

    m3 = {"d_cagr_all_bp": all(out["books"]["EQ3T"][f"{bp}bp"]["cagr"] > out["books"]["R0430"][f"{bp}bp"]["cagr"]
                               for bp in BPS),
          "d_cagr": round(m_eq["cagr"] - m43["cagr"], 2),
          "d_mdd": round(m_eq["mdd"] - m43["mdd"], 2),
          "d_sharpe": round(m_eq["sharpe"] - m43["sharpe"], 3),
          "ok_dcagr": bool(m_eq["cagr"] - m43["cagr"] > 0),
          "ok_dmdd": bool(m_eq["mdd"] - m43["mdd"] > 0),
          "ok_dsharpe": bool(m_eq["sharpe"] - m43["sharpe"] >= 0.030),
          "ok_p": bool(boot["p_cagr_le0"] < 0.10),
          "ok_halves": all(v["d_sharpe"] > 0 for v in out["halves"].values()),
          "ok_kwins": bool(win >= 8)}
    m3["pass"] = all(m3[k] for k in ("ok_dcagr", "ok_dmdd", "ok_dsharpe", "ok_p", "ok_halves", "ok_kwins"))
    out["m3"] = m3

    if not m1_crit["pass"]:
        out["verdict"] = "판정 불가(스플라이스 오차)"
    elif not (out["m2"]["ok_cagr"] and out["m2"]["ok_mdd"] and out["m2"]["ok_first"]):
        out["verdict"] = "재현 실패"
    elif m3["pass"] and out["mde_cagr"] <= 0.70:
        out["verdict"] = "재현·우위(장기 창)"
    elif m3["pass"]:
        out["verdict"] = "재현·우위 · 미확정(검정력 부족)"
    else:
        out["verdict"] = "재현만·우위 미달"
    out["grade_note"] = ("MDE %.3f%%p 대 δ* 0.70%%p" % out["mde_cagr"])

    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False, default=float) + "\n",
                                      encoding="utf-8")
    print(json.dumps({"verdict": out["verdict"], "m1": m1_crit, "m2": {k: out["m2"][k] for k in
                      ("EQ3T_5bp", "ok_cagr", "ok_mdd", "first_month", "ok_first")},
                      "m3": m3, "boot": boot, "mde": out["mde_cagr"],
                      "EQ3T_5bp": m_eq, "R0430_5bp": m43,
                      "halves": out["halves"], "segments": out.get("segments", {}).get("EQ3T"),
                      "kwins": win}, indent=1, ensure_ascii=False, default=float))
    return out


if __name__ == "__main__":
    run()
