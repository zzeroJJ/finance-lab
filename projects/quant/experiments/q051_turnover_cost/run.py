"""q051 — 실제 회전율은 얼마이고 20bp에서도 버티는가.

사전등록: projects/quant/prereg.md §q051_turnover_cost (581a927).

모든 수익을 무비용(bp=0)으로 뽑고, 목표 비중 변화로 회전을 재서 비용을 따로 뗀다.
TO_t = L * Σ_all |Δw| + |ΔL| * gross   (양방향 합계, 보수적)
r_net = L*M - (L-1)*fin - TO_t * bp/1e4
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

A = __import__("c0_lib")
A.COST_BPS = 0.0
import c0_lib as A  # noqa: E402,E402
import sleeves as S  # noqa: E402

A.COST_BPS = 0.0

BP = 0.0
LO, HI = "2004-01", "2026-08"
H1 = ("2004-01", "2015-04")
H2 = ("2015-05", "2026-08")
LEV = 2.086
SPREAD = 0.020
LEVELS = (5.0, 10.0, 20.0, 30.0, 50.0)
JUDGE = 20.0


def month_idx(r: pd.Series) -> pd.Series:
    r = r.copy()
    r.index = pd.PeriodIndex(r.index, freq="M")
    return r.groupby(level=0).last()


def total_with_cash(card, tb: pd.Series) -> pd.Series:
    ret, wts = card
    gross = wts.abs() if isinstance(wts, pd.Series) else wts.abs().sum(axis=1)
    cash = (1.0 - gross).clip(lower=0.0) * tb.reindex(ret.index).fillna(0.0)
    return ret + cash


def tsmom_weights(tb: pd.Series) -> tuple[pd.DataFrame, pd.Series, pd.Series]:
    """tsmom_card의 W를 재구성하고 gross가 카드와 맞는지 확인한다."""
    cols = {
        "SPX": S.mret_daily(A.R_SPX),
        "BOND": S.mret_daily(A.R_B10),
        "GOLD": S.month_ret(A.gold_d),
        "COM": S.month_ret(S.price("spgsci_yahoo_1d.csv")),
        "USD": S.month_ret(S.price("dxy_yahoo_1d.csv")),
    }
    EX = pd.DataFrame({k: v.reindex(S.PIDX) for k, v in cols.items()})
    for k in ("SPX", "BOND", "GOLD"):
        EX[k] = EX[k] - tb.reindex(S.PIDX)
    EX = EX.dropna()
    f = pd.DataFrame(0.0, index=EX.index, columns=EX.columns)
    for L in (1, 3, 12):
        f += ((1.0 + EX).rolling(L, min_periods=L).apply(np.prod, raw=True) - 1.0 > 0).astype(float) / 3.0
    good = ((1.0 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True)).notna().all(axis=1)
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    W = (f * iv.div(iv.sum(axis=1), axis=0))[good]
    r_card, g_card = S.tsmom_card(tb, 0.0)
    g_re = W.abs().sum(axis=1).shift(1)
    chk = pd.concat([g_card, g_re], axis=1, join="inner").dropna()
    diff = float((chk.iloc[:, 0] - chk.iloc[:, 1]).abs().max()) if len(chk) else float("nan")
    return W, g_card, pd.Series({"n": len(chk), "max_gross_diff": diff})


def weights_table(tb: pd.Series) -> tuple[pd.DataFrame, dict]:
    b = Q6B.monthly_books(0)
    c0w = b["C0"].copy()
    c0w.index = pd.PeriodIndex(c0w.index, freq="M")
    c0w = c0w.groupby(level=0).last()
    tot = c0w.sum(axis=1)
    Wc = pd.DataFrame({"SPX_c0": c0w.iloc[:, 0], "B10_c0": c0w.iloc[:, 1],
                       "CASH_c0": (1.0 - tot)})
    g_r, g_w = S.gold_card(tb, 0.0)
    Wg = pd.DataFrame({"GOLD_g": g_w})
    Tw, _, chk = tsmom_weights(tb)
    Wt = Tw.add_prefix("T_")
    return (Wc, Wg, Wt, chk)


def build(tb: pd.Series):
    Wc, Wg, Wt, chk = weights_table(tb)
    idx = Wc.index.union(Wg.index).union(Wt.index).sort_values()
    Wc = Wc.reindex(idx).fillna(0.0)
    Wg = Wg.reindex(idx).fillna(0.0)
    Wt = Wt.reindex(idx).fillna(0.0)

    b = Q6B.monthly_books(0)
    c0r = month_idx(S.mret_daily(A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]))
    gr = month_idx(total_with_cash(S.gold_card(tb, 0.0), tb))
    tr = month_idx(total_with_cash(S.tsmom_card(tb, 0.0), tb))
    R = pd.DataFrame({"C0": c0r, "G": gr, "T": tr}).reindex(idx)
    return Wc, Wg, Wt, R, chk


def leg_turnover(W: pd.DataFrame) -> pd.Series:
    return W.diff().abs().sum(axis=1).fillna(0.0)


def stats(r: pd.Series, tb: pd.Series) -> dict:
    r = r.dropna()
    if len(r) < 24:
        return {}
    eq = (1.0 + r).cumprod()
    yrs = len(r) / 12.0
    cagr = float(eq.iloc[-1] ** (1.0 / yrs) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    ex = r - tbm.reindex(r.index).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / sd * np.sqrt(12.0)), 3) if sd else None,
            "vol": round(float(sd * np.sqrt(12.0)) * 100, 2), "months": int(len(r)),
            "start": str(r.index[0]), "end": str(r.index[-1])}


def main() -> dict:
    tb = S.tb_month()
    Wc, Wg, Wt, R, chk = build(tb)
    lo, hi = pd.Period(LO, "M"), pd.Period(HI, "M")
    m = (Wc.index >= lo) & (Wc.index <= hi)
    Wc, Wg, Wt, R = Wc[m], Wg[m], Wt[m], R[m]

    # 다리별 회전(양방향 합계, 자본 1 기준)
    to_c = leg_turnover(Wc)
    to_g = leg_turnover(Wg)
    to_t = leg_turnover(Wt)
    mix = {"EQ3T": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
           "LB1": {"C0": 0.5, "G": 0.0, "T": 0.5}}
    out = {"diag": {"tsmom_check": chk.to_dict(), "window": [LO, HI],
                    "note": "TO는 목표 비중 변화의 양방향 합계. 비용 = TO x bp (보수적, 실제 거래량의 약 2배에 부과)"},
           "turnover": {"C0": round(float(to_c.mean() * 12), 3),
                        "GOLD": round(float(to_g.mean() * 12), 3),
                        "TSMOM": round(float(to_t.mean() * 12), 3)},
           "books": {}, "c0_base": {}}

    fin = tb.reindex(R.index).fillna(0.0) + SPREAD / 12.0
    for nm, w in mix.items():
        Mc = (w["C0"] * R["C0"].fillna(0.0) + w["G"] * R["G"].fillna(0.0)
              + w["T"] * R["T"].fillna(0.0))
        Mret = Mc.dropna()
        To = (w["C0"] * to_c + w["G"] * to_g + w["T"] * to_t).reindex(Mret.index).fillna(0.0)
        gross_w = (w["C0"] * Wc.sum(axis=1) + w["G"] * Wg.sum(axis=1)
                   + w["T"] * Wt.sum(axis=1)).reindex(Mret.index).fillna(0.0)
        TO = LEV * To  # 고정 배율: 거래 명목도 배율만큼
        br = {}
        for bp in LEVELS:
            r = (LEV * Mret - (LEV - 1.0) * fin.reindex(Mret.index)) - TO * bp / 1e4
            br[f"{bp:.0f}bp"] = {"full": stats(r, tb),
                                 "H1": stats(r[(r.index >= H1[0]) & (r.index <= H1[1])], tb),
                                 "H2": stats(r[(r.index >= H2[0]) & (r.index <= H2[1])], tb)}
            if bp == JUDGE:
                out["books"].setdefault(nm, {})["judge_r"] = r
        out["books"].setdefault(nm, {})["levels"] = br
        out["books"][nm]["to_yr_mean"] = round(float(To.mean() * 12), 3)
        out["books"][nm]["to_yr_median"] = round(float(To.median() * 12), 3)
        out["books"][nm]["to_yr_max"] = round(float(To.max() * 12), 3)
        out["books"][nm]["to_yr_onway"] = round(float(To.mean() * 12 / 2.0), 3)
        out["books"][nm]["l_share"] = round(float(gross_w.mean()), 3)

    # C0 1배 기준선도 같은 방식으로 5bp
    c0r = R["C0"].dropna()
    to0 = to_c.reindex(c0r.index).fillna(0.0)
    r0 = c0r - to0 * 5.0 / 1e4
    out["c0_base"] = {"full": stats(r0, tb),
                      "H1": stats(r0[(r0.index >= H1[0]) & (r0.index <= H1[1])], tb),
                      "H2": stats(r0[(r0.index >= H2[0]) & (r0.index <= H2[1])], tb),
                      "to_yr_mean": round(float(to0.mean() * 12), 3)}
    out["_r0"] = r0

    # 판정
    base = out["c0_base"]["full"]
    verd = {}
    for nm in mix:
        lv = out["books"][nm]["levels"][f"{JUDGE:.0f}bp"]["full"]
        f = round(lv["cagr"] - base["cagr"], 2)
        d_mdd = round(lv["mdd"] - base["mdd"], 2)
        h1 = out["books"][nm]["levels"][f"{JUDGE:.0f}bp"]["H1"]
        h2 = out["books"][nm]["levels"][f"{JUDGE:.0f}bp"]["H2"]
        ok = f >= 0 and lv["mdd"] > -50.0
        verd[nm] = {"f": f, "d_mdd": d_mdd, "mdd_ok": lv["mdd"] > -50.0,
                    "h1_dcagr": round(h1["cagr"] - out["c0_base"]["H1"]["cagr"], 2),
                    "h2_dcagr": round(h2["cagr"] - out["c0_base"]["H2"]["cagr"], 2),
                    "pass": bool(ok)}
    out["verdicts"] = verd
    npass = sum(1 for v in verd.values() if v["pass"])
    out["verdict"] = ("사양 유지: 두 책 다 20bp에서 C0를 앞선다" if npass == 2 else
                      ("부분: 1책만 유지" if npass == 1 else "사양 수정: 20bp에서 C0를 못 앞선다"))

    del out["_r0"]
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("turnover", out["turnover"])
    for nm in mix:
        print(nm, "TO/yr", out["books"][nm]["to_yr_mean"], verd[nm])
    print("C0", out["c0_base"]["full"])
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
