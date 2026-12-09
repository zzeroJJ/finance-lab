#!/usr/bin/env python3
"""q122 — 추세 전환점 확인 지평을 연속 점수로 넣으면 C0의 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q122_turn_horizon.
f = (log P − log MA_N) / (60일 실현변동성 × √N). 주식 목표 = C0의 S × clip(0.5 + 0.5·f, 0, 1).
N ∈ {50, 100, 200, 250}. 창 2004-01-02~2026-11-30, MOC, 비용 5bp, 조달 T-bill + 2.0%/yr.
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
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"

import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.030, 0.10, 2000, 12, 20261209
NS = (50, 100, 200, 250)
VOLWIN = 60


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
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
        fs[i] = metrics(a[rows])[2] - metrics(b[rows])[2]
    return float((fs <= 0).mean())


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    R = pd.Series(np.asarray(A.R_SPX, float), index=cal)
    P = np.log((1.0 + R).cumprod())
    sig = R.rolling(VOLWIN, min_periods=40).std() * np.sqrt(252.0)

    tgt, _ = A.monthly_view(0)
    TT = A.c0_targets(tgt)
    D = pd.DatetimeIndex(TT["D"].to_numpy())
    T0 = pd.DataFrame({"SPX": TT["S"].to_numpy(float), "B10": TT["B"].to_numpy(float)}, index=D)

    mult = {}
    for N in NS:
        ma = P.rolling(N, min_periods=max(20, N // 2)).mean()
        f = (P - ma) / (sig * np.sqrt(float(N)))
        m = (0.5 + 0.5 * f).clip(0.0, 1.0)
        mult[N] = m.reindex(D).fillna(1.0).to_numpy(float)

    assets = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10}, index=A.CAL)
    cat = pd.DatetimeIndex(A.CAL)
    cat = cat[(cat >= LO) & (cat <= HI)]

    def run(scale: np.ndarray) -> np.ndarray:
        T = pd.DataFrame({"SPX": T0["SPX"].to_numpy(float) * scale,
                          "B10": T0["B10"].to_numpy(float)}, index=D)
        return A.simulate(assets, T, fin_mode="tb")["r"].reindex(cat).fillna(0.0).to_numpy(float)

    base = run(np.ones(len(D)))
    mc, mm_, mcal = metrics(base)
    res = {}
    for N in NS:
        r = run(mult[N])
        cagr, mdd, calmar = metrics(r)
        p = boot_p(r, base, cat)
        i1 = (cat >= H1[0]) & (cat <= H1[1])
        i2 = (cat >= H2[0]) & (cat <= H2[1])
        h1 = metrics(r[i1])[2] - metrics(base[i1])[2]
        h2 = metrics(r[i2])[2] - metrics(base[i2])[2]
        fcal = calmar - mcal
        ok = (fcal >= THR) and (p <= ALPHA) and (mdd >= mm_) and (np.sign(h1) == np.sign(h2))
        res["N%d" % N] = {"N": N, "cagr": round(cagr, 2), "mdd": round(mdd, 2),
                          "calmar": round(calmar, 3), "f": round(cagr - mc, 2),
                          "fcal": round(fcal, 3), "dmdd": round(mdd - mm_, 2),
                          "m_mean": round(float(mult[N].mean()), 3),
                          "p": round(p, 3), "h1": round(h1, 3), "h2": round(h2, 3),
                          "pass": bool(ok)}

    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {"window": [LO, HI], "days": int(len(cat)), "n": 4, "cost_bps": 5,
           "thr_fcal": THR, "alpha": ALPHA, "volwin": VOLWIN,
           "base_C0": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
           "results": res, "board": board,
           "verdict": "채택" if any(v["pass"] for v in res.values()) else "미달"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (MOC, 5bp)" % (LO, HI, len(cat)))
    print("기준 C0  CAGR %.2f  MDD %.2f  Calmar %.3f" % (mc, mm_, mcal))
    print("%-6s %6s %7s %7s %7s %6s %6s %6s %5s %6s %6s  %s" %
          ("칸", "평균m", "CAGR", "MDD", "Calmar", "ΔCAGR", "ΔCalmar", "ΔMDD", "p", "앞", "뒤", "판정"))
    for k, v in res.items():
        print("%-6s %6.3f %7.2f %7.2f %7.3f %+6.2f %+6.3f %+6.2f %5.3f %+6.3f %+6.3f  %s" %
              (k, v["m_mean"], v["cagr"], v["mdd"], v["calmar"], v["f"], v["fcal"], v["dmdd"],
               v["p"], v["h1"], v["h2"], "채택" if v["pass"] else "미달"))
    print("보드:", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
