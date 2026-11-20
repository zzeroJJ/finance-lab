"""q042 — 슬리브 중복: 금(G)과 TSMOM(T)을 둘 다 두는 값이 있는가.

사전등록: projects/quant/prereg.md §q042_sleeve_redundancy (dac9470).

책 세 개(월별 리밸런스, 레버리지·변동성 목표 없음)
- A3 = 1/3 C0 + 1/3 G + 1/3 T
- AG = 1/3 C0 + 2/3 G
- AT = 1/3 C0 + 2/3 T

f = min[ΔCAGR(A3-AG), ΔMDD(A3-AG), ΔCAGR(A3-AT), ΔMDD(A3-AT)]
f >= 0.05 이면 A3가 둘 다를 두 축에서 이긴다(중복에 값이 있다).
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

BP = 5.0
LO, HI = "2004-01", "2026-08"
H1 = ("2004-01", "2015-04")
H2 = ("2015-05", "2026-08")
TOL = 0.05
ASSETS = Q6B.ASSETS
CREDIT = "data/raw/baa10y_fred.csv"


def sleeves() -> dict[str, pd.Series]:
    A.COST_BPS = BP
    tb = S.tb_month()
    G = S.gold_card(tb, BP)
    T = S.tsmom_card(tb, BP)
    b = Q6B.monthly_books(0)
    D = pd.DatetimeIndex(b["m"]["D"])
    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    idx = c0.index
    out = {"C0": c0, "G": G[0].reindex(idx), "T": T[0].reindex(idx)}
    rf = tb.reindex(idx)
    return {k: (v - rf).dropna() for k, v in out.items()}


def blend(weights: dict[str, float], sl: dict[str, pd.Series], tb: pd.Series) -> pd.Series:
    idx = None
    for k in weights:
        idx = sl[k].index if idx is None else idx.intersection(sl[k].index)
    R = pd.DataFrame({k: sl[k].reindex(idx) for k in weights})
    w = pd.Series(weights)
    gross = R.dot(w)                                  # 월별 리밸런스 혼합
    # 리밸런스 회전: 다음 달로 넘어가며 생긴 비중 이탈
    held = (1.0 + R).mul(w, axis=1)
    drift = (held.div(1.0 + gross, axis=0) - w).abs().sum(axis=1)
    turn = drift.shift(1).fillna(0.0)
    return (gross - turn * BP / 1e4).dropna(), tb.reindex(idx)


def metrics(r: pd.Series, tb: pd.Series, lo: str, hi: str) -> dict:
    lo_p, hi_p = pd.Period(lo, "M"), pd.Period(hi, "M")
    j = r.index[(r.index >= lo_p) & (r.index <= hi_p)]
    x = r.reindex(j)
    eq = (1.0 + x).cumprod()
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
    n = len(x)
    cagr = float(eq.iloc[-1] ** (12.0 / n) - 1.0) * 100.0
    ex = x - tb.reindex(j).fillna(0.0)
    sd = float(ex.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "sharpe": round(float(ex.mean() / sd * np.sqrt(12)), 3) if sd > 0 else None,
            "vol": round(float(x.std(ddof=1) * np.sqrt(12)) * 100, 2),
            "months": int(n), "start": str(j.min()), "end": str(j.max())}


def credit_axis(tb: pd.Series, sl: dict[str, pd.Series]) -> dict:
    p = REPO / CREDIT
    d = pd.read_csv(p)
    col = [c for c in d.columns if c.upper() in ("BAA10Y", "VALUE")]
    d["date"] = pd.to_datetime(d[d.columns[0]].astype(str), errors="coerce")
    d = d.dropna(subset=["date"]).set_index("date").sort_index()
    s = pd.to_numeric(d[col[0]], errors="coerce").dropna()
    m = s.resample("MS").last()
    m.index = m.index.to_period("M")
    chg = m.diff()
    out = {"file": str(p), "raw_n": int(len(s)),
           "start": str(s.index.min().date()), "end": str(s.index.max().date()),
           "unit_note": "BAA10Y = 무디스 Baa 수익률 - 10년물. 단위 %p", "corr_chg": {},
           "corr_level": {}}
    for k, v in sl.items():
        j = chg.index.intersection(v.index)
        j = j[(j >= pd.Period(LO, "M")) & (j <= pd.Period(HI, "M"))]
        out["corr_chg"][k] = round(float(np.corrcoef(chg.reindex(j), v.reindex(j))[0, 1]), 3)
        out["corr_level"][k] = round(float(np.corrcoef(m.reindex(j), v.reindex(j))[0, 1]), 3)
    jj = v.index[(v.index >= pd.Period(LO, "M")) & (v.index <= pd.Period(HI, "M"))]
    down = jj[sl["C0"].reindex(jj) < 0]
    out["corr_chg_down_C0"] = round(float(np.corrcoef(chg.reindex(down), sl["C0"].reindex(down))[0, 1]), 3)
    out["down_months"] = int(len(down))
    return out


def run() -> dict:
    sl = sleeves()
    tb = S.tb_month()
    books, series = {}, {}
    for name, w in {"A3": {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3},
                    "AG": {"C0": 1 / 3, "G": 2 / 3},
                    "AT": {"C0": 1 / 3, "T": 2 / 3}}.items():
        r, _ = blend(w, sl, tb)
        series[name] = r
        books[name] = {"weights": w, "full": metrics(r, tb, LO, HI),
                       "H1": metrics(r, tb, *H1), "H2": metrics(r, tb, *H2)}
        print(name, books[name]["full"], flush=True)

    b = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b["m"]["D"])
    for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
        r = S.mret_daily(A.simulate(ASSETS[list(w)],
                                    pd.DataFrame([w] * len(D0), index=D0), fin_mode="tb")["r"])
        books[nm] = {"weights": w, "full": metrics(r, tb, LO, HI),
                     "H1": metrics(r, tb, *H1), "H2": metrics(r, tb, *H2)}
        print(nm, books[nm]["full"], flush=True)
    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    books["C0"] = {"weights": None, "full": metrics(c0, tb, LO, HI),
                   "H1": metrics(c0, tb, *H1), "H2": metrics(c0, tb, *H2)}
    print("C0", books["C0"]["full"], flush=True)

    def dominance(win: str) -> dict:
        base = books["A3"][win]
        res = {}
        for x in ("AG", "AT"):
            c = books[x][win]
            res[x] = {"d_cagr": round(base["cagr"] - c["cagr"], 2),
                      "d_mdd": round(base["mdd"] - c["mdd"], 2)}
        return res

    full = dominance("full")
    f = min([full["AG"]["d_cagr"], full["AG"]["d_mdd"],
             full["AT"]["d_cagr"], full["AT"]["d_mdd"]])
    out = {"exp": "q042_sleeve_redundancy", "prereg": "dac9470", "bp": BP, "tol": TOL,
           "window": [LO, HI], "books": books, "dominance_full": full,
           "f": round(float(f), 3),
           "dominance_H1": dominance("H1"), "dominance_H2": dominance("H2"),
           "corr_books": {a: {c: round(float(series[a].corr(series[c])), 3) for c in series}
                          for a in series},
           "credit": credit_axis(tb, sl)}
    out["verdict"] = ("기각: A3가 AG·AT를 두 축 모두에서 이긴다(중복에 값이 있다)" if f >= TOL
                      else "채택: A3가 둘 다 이기지 못한다(중복이라 값이 없다)")
    (HERE / "result.json").write_text(
        json.dumps(out, indent=1, ensure_ascii=False, default=float) + "\n", encoding="utf-8")
    print("dominance full", full, "f", out["f"])
    print("H1", out["dominance_H1"], "H2", out["dominance_H2"])
    print("credit", out["credit"]["corr_chg"])
    print(out["verdict"])
    return out


if __name__ == "__main__":
    run()
