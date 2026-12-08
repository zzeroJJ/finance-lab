#!/usr/bin/env python3
"""q118 — C0의 채권 다리를 다른 만기로 바꾸면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q118_bond_duration.
C0의 신호(SPX 12개월 SMA, 인플레·EY·변동성 분기)는 그대로 두고 채권 다리 수익만 바꾼다.
A1 2년 단독, A2 2년50+10년50, A3 듀레이션 5년(2년44+10년56), A4 10년70+30년30.
1배(레버리지 없음)로 재고, 주 통계량은 ΔCalmar. 창 2004-01-02~2026-11-30.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_EXE_LAG", "0")
os.environ["C0_END"] = "2026-11-30"

import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.03, 0.10, 2000, 12, 20261208


def monthly_bond_return(csv: str, col: str, mat: float) -> pd.Series:
    """FRED 금리 CSV로 만든 액면 근사 월 수익(c0_lib의 10년물과 같은 방식)."""
    d = pd.read_csv(REPO / "data/raw" / csv)
    d.columns = ["date", col]
    d["date"] = pd.to_datetime(d["date"])
    s = d.dropna().set_index("date")[col].astype(float)
    s = s.reindex(A.CAL).ffill(limit=5)
    me = s.groupby([s.index.year, s.index.month]).last()
    me.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in me.index]) + pd.offsets.MonthEnd(0)
    y0 = (me / 100.0).shift(1)
    r = A.par_bond_price(me / 100.0, y0, mat) - 1.0 + y0 / 12.0
    r.index = pd.DatetimeIndex(r.index)
    return r


def to_daily(r_m: pd.Series, cal: pd.DatetimeIndex) -> pd.Series:
    n = cal.to_series().groupby([cal.year, cal.month]).transform("size").to_numpy()
    lut = {(d.year, d.month): v for d, v in r_m.items()}
    vals = []
    for (yy, mm), nn in zip(pd.MultiIndex.from_arrays([cal.year, cal.month]), n):
        v = lut.get((yy, mm), np.nan)
        vals.append((1.0 + v) ** (1.0 / nn) - 1.0 if np.isfinite(v) else 0.0)
    return pd.Series(vals, index=cal)


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex, stat) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    pos = {m: np.where(per == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = stat(a[rows]) - stat(b[rows])
    return float((fs <= 0).mean())


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]
    tgt, _ = A.monthly_view(0)
    TT = A.c0_targets(tgt)
    T = pd.DataFrame({"SPX": TT["S"].to_numpy(float), "B10": TT["B"].to_numpy(float)},
                     index=pd.DatetimeIndex(TT["D"].to_numpy()))

    b2 = to_daily(monthly_bond_return("dgs2_fred.csv", "DGS2", 2.0 - 1.0 / 12.0), A.CAL)
    b10 = A.R_B10
    b30 = to_daily(monthly_bond_return("dgs30_fred.csv", "DGS30", 30.0 - 1.0 / 12.0), A.CAL)

    mixes = {
        "A1 2년": {"b2": 1.0},
        "A2 2+10 바벨": {"b2": 0.5, "b10": 0.5},
        "A3 듀레이션5": {"b2": 0.44, "b10": 0.56},
        "A4 10+30": {"b10": 0.7, "b30": 0.3},
    }
    legs = {"b2": b2, "b10": b10, "b30": b30}

    def run(bond: pd.Series) -> dict:
        assets = pd.DataFrame({"SPX": A.R_SPX, "B10": bond}, index=A.CAL)
        out = A.simulate(assets, T, fin_mode="tb")
        r = out["r"].reindex(cal).to_numpy(float)
        return {"r": r, "ann_turn": float(out["turn"].mean() * 252.0)}

    base = run(b10)
    mc, mm_, mcal = metrics(base["r"])
    res = {}
    for name, w in mixes.items():
        bond = sum(legs[k] * v for k, v in w.items())
        d = run(bond)
        cagr, mdd, calmar = metrics(d["r"])
        f = cagr - mc
        fcal = calmar - mcal
        p = boot_p(d["r"], base["r"], cal, lambda x: metrics(x)[2])
        i1 = (cal >= H1[0]) & (cal <= H1[1])
        i2 = (cal >= H2[0]) & (cal <= H2[1])
        h1 = metrics(d["r"][i1])[2] - metrics(base["r"][i1])[2]
        h2 = metrics(d["r"][i2])[2] - metrics(base["r"][i2])[2]
        ok = (fcal >= THR) and (p <= ALPHA) and (mdd >= mm_) and (np.sign(h1) == np.sign(h2))
        res[name] = {"w": w, "cagr": round(cagr, 2), "mdd": round(mdd, 2),
                     "calmar": round(calmar, 3), "f": round(f, 2), "fcal": round(fcal, 3),
                     "dmdd": round(mdd - mm_, 2), "p": round(p, 3),
                     "h1": round(h1, 3), "h2": round(h2, 3),
                     "pass": bool(ok), "turn_ann": round(d["ann_turn"], 2)}
    board = {}
    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {"window": [LO, HI], "days": int(len(cal)), "exe_lag": 0, "n": 4,
           "thr_fcal": THR, "alpha": ALPHA, "lev": 1.0,
           "base_C0": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3),
                       "turn_ann": round(base["ann_turn"], 2)},
           "results": res, "board": board,
           "verdict": "채택" if any(v["pass"] for v in res.values()) else "미달"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (1배, 집행 지연 0)" % (LO, HI, len(cal)))
    print("기준 C0  CAGR %.2f  MDD %.2f  Calmar %.3f" % (mc, mm_, mcal))
    print("%-14s %7s %7s %7s %6s %6s %6s %5s %6s %6s  %s" %
          ("칸", "CAGR", "MDD", "Calmar", "ΔCAGR", "ΔCalmar", "ΔMDD", "p", "앞", "뒤", "판정"))
    for k, v in res.items():
        print("%-14s %7.2f %7.2f %7.3f %+6.2f %+6.3f %+6.2f %5.3f %+6.3f %+6.3f  %s" %
              (k, v["cagr"], v["mdd"], v["calmar"], v["f"], v["fcal"], v["dmdd"], v["p"],
               v["h1"], v["h2"], "채택" if v["pass"] else "미달"))
    print("보드:", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
