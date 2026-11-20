"""q043 — 신용(IG) 슬리브가 새 다리인가: A4 대 A3.

사전등록: projects/quant/prereg.md §q043_credit_sleeve (1ba4b42).

IG 총수익 근사: r_t = y_{t-1}/1200 - 7.0*dy + 30*dy^2   (dy = 소수 변화)
발동: 12개월 초과수익 > 0 이면 보유, 아니면 현금. 10% 변동성 목표(상한 2배).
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
DUR, CONV = 7.0, 60.0
VOL_TGT, LEV_CAP = 0.10, 2.0
ASSETS = Q6B.ASSETS


def baa_month() -> pd.Series:
    df = pd.read_csv(REPO / "data/raw/baa_fred.csv")
    col = df.columns[0] if "date" not in df.columns else "date"
    df[col] = pd.to_datetime(df[col])
    df = df.set_index(col).sort_index()
    s = pd.to_numeric(df.iloc[:, 0], errors="coerce").dropna()
    s.index = s.index.to_period("M")
    return s.groupby(level=0).last()


def credit_sleeve(tb: pd.Series, baa: pd.Series) -> pd.Series:
    """IG 신용 슬리브 월별 수익(초과, 5bp)."""
    y = baa.copy()
    dy = y.diff() / 100.0
    carry = y.shift(1) / 1200.0
    r = carry - DUR * dy + (CONV / 2.0) * dy ** 2
    r = r.dropna()
    r.index = pd.PeriodIndex(r.index, freq="M")
    # 총수익 지수
    tr = (1.0 + r).cumprod()
    # 12개월 초과수익
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    ex = tr / tr.shift(12) - 1.0 - (tbm / tbm.shift(12) - 1.0).reindex(tr.index)
    vol = r.rolling(36, min_periods=24).std() * np.sqrt(12)
    scale = (VOL_TGT / vol).clip(upper=LEV_CAP)
    w = scale.where(ex > 0, 0.0).fillna(0.0)
    cash = (1.0 - w).clip(lower=0.0) * tb.reindex(r.index).fillna(0.0)
    raw = w * r + cash                      # 총수익: 미보유분은 t-bill
    turn = w.diff().abs().fillna(w.abs())
    return (raw - turn * BP / 1e4).dropna()


def metrics(r: pd.Series, tb: pd.Series, lo: str, hi: str) -> dict:
    m = r.copy()
    m.index = pd.PeriodIndex(m.index, freq="M")
    tbm = tb.copy()
    tbm.index = pd.PeriodIndex(tbm.index, freq="M")
    j = m.loc[lo:hi].index.intersection(tbm.loc[lo:hi].index)
    x = m.loc[j]
    f = tbm.loc[j]
    eq = (1.0 + x).cumprod()
    n = len(x)
    cagr = float(eq.iloc[-1] ** (12.0 / n) - 1.0) * 100
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100
    ex = x - f
    sharpe = float(ex.mean() / ex.std(ddof=1) * np.sqrt(12))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "sharpe": round(sharpe, 3),
            "vol": round(float(x.std(ddof=1) * np.sqrt(12)) * 100, 2),
            "months": n, "start": str(j[0]), "end": str(j[-1])}


def blend(parts: dict[str, pd.Series], w: dict[str, float], tb: pd.Series) -> pd.Series:
    idx = None
    for k in w:
        idx = parts[k].index if idx is None else idx.intersection(parts[k].index)
    M = pd.DataFrame({k: parts[k].reindex(idx) for k in w})
    wv = pd.Series(w)
    gross = M.dot(wv)
    held = (1.0 + M).mul(wv, axis=1)
    drift = (held.div(1.0 + gross, axis=0) - wv).abs().sum(axis=1)
    turn = drift.shift(1).fillna(0.0)
    return (gross - turn * BP / 1e4).dropna()


def main() -> dict:
    A.COST_BPS = BP
    tb = S.tb_month()
    def total_with_cash(card) -> pd.Series:
        """(ret, weights) 카드에 미보유분 t-bill 수익을 더해 총수익으로 만든다."""
        ret, wts = card
        if isinstance(wts, pd.Series):
            gross = wts.abs()
        else:
            gross = wts.abs().sum(axis=1)
        gross = gross.reindex(ret.index).fillna(0.0)
        cash = (1.0 - gross).clip(lower=0.0) * tb.reindex(ret.index).fillna(0.0)
        return ret + cash

    G = total_with_cash(S.gold_card(tb, BP))
    T = total_with_cash(S.tsmom_card(tb, BP))
    b = Q6B.monthly_books(0)
    D0 = pd.DatetimeIndex(b["m"]["D"])
    c0 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"])
    b0 = S.mret_daily(A.simulate(ASSETS[["SPX"]], pd.DataFrame({"SPX": 1.0}, index=D0),
                                 fin_mode="tb")["r"])
    b1 = S.mret_daily(A.simulate(ASSETS[["SPX", "B10"]],
                                 pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=D0),
                                 fin_mode="tb")["r"])
    C = credit_sleeve(tb, baa_month())

    parts = {"C0": c0, "G": G, "T": T, "C": C}
    A3 = blend(parts, {"C0": 1 / 3, "G": 1 / 3, "T": 1 / 3}, tb)
    A4 = blend(parts, {"C0": 0.25, "G": 0.25, "T": 0.25, "C": 0.25}, tb)

    books = {}
    for nm, r in (("B0", b0), ("B1", b1), ("C0", c0), ("G", G), ("T", T), ("C", C),
                  ("A3", A3), ("A4", A4)):
        books[nm] = {"full": metrics(r, tb, LO, HI), "H1": metrics(r, tb, *H1),
                     "H2": metrics(r, tb, *H2)}
        print(nm, books[nm]["full"], flush=True)

    def dom(ra: pd.Series, rb: pd.Series) -> dict:
        a = metrics(ra, tb, LO, HI)
        b_ = metrics(rb, tb, LO, HI)
        return {"d_cagr": round(a["cagr"] - b_["cagr"], 2), "d_mdd": round(a["mdd"] - b_["mdd"], 2)}

    full = dom(A4, A3)
    h1 = dom(A4.loc[H1[0]:H1[1]], A3.loc[H1[0]:H1[1]])
    h2 = dom(A4.loc[H2[0]:H2[1]], A3.loc[H2[0]:H2[1]])
    f = min(full["d_cagr"], full["d_mdd"])
    sign_ok = (np.sign(h1["d_cagr"]) == np.sign(full["d_cagr"])
               and np.sign(h2["d_cagr"]) == np.sign(full["d_cagr"])
               and np.sign(h1["d_mdd"]) == np.sign(full["d_mdd"])
               and np.sign(h2["d_mdd"]) == np.sign(full["d_mdd"]))
    adopt = bool(f >= 0.05 and sign_ok and full["d_cagr"] > 0 and full["d_mdd"] > 0)

    idx = None
    for k in parts:
        idx = parts[k].index if idx is None else idx.intersection(parts[k].index)
    M = pd.DataFrame({k: parts[k].reindex(idx) for k in parts}).dropna()
    corr = M.corr().round(3)

    out = {"exp": "q043_credit_sleeve", "prereg": "1ba4b42", "window": [LO, HI], "bp": BP,
           "params": {"dur": DUR, "conv": CONV, "vol_target": VOL_TGT, "cap": LEV_CAP},
           "credit_series": {"start": str(C.index[0])[:10], "end": str(C.index[-1])[:10],
                             "months": int(len(C)), "mean_ann_pct": round(float(C.mean()) * 1200, 2)},
           "books": books, "dominance_full": full, "dominance_H1": h1, "dominance_H2": h2,
           "f": round(f, 3), "sign_ok": bool(sign_ok),
           "corr": {"window": [str(idx[0])[:10], str(idx[-1])[:10]], "months": int(len(M)),
                    "matrix": corr.to_dict()},
           "verdict": "채택: 신용이 새 다리" if adopt else "기각: 신용은 새 다리가 아니다"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=float) + "\n",
                                      encoding="utf-8")
    print("full", full, "H1", h1, "H2", h2, "f", f, "sign_ok", sign_ok)
    print("corr", corr.to_string())
    print(out["verdict"])
    return out


if __name__ == "__main__":
    main()
