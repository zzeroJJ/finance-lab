#!/usr/bin/env python3
"""q083 — FOMC 발표일 하루만 들고 레버리지를 맞추면 C0를 이기는가.

사전등록: projects/quant/prereg.md §q083_fomc_drift.

f = CAGR(L*) − CAGR(C0 1배). L* = MDD 가 C0보다 나쁘지 않은 가장 큰 L(격자 1~8).
창 1994-02-04~2020-12-16, 편도 5bp, 조달 T-bill + 0.4%p.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "1994-02-04", "2020-12-16"
H1 = ("1994-02-04", "2007-06-29")
H2 = ("2007-07-02", "2020-12-16")
THR = 0.50
ALPHA = 0.10
GRID = (1, 2, 3, 4, 5, 6, 7, 8)
FIN = 0.004
NBOOT, BLOCK, SEED = 2000, 12, 20261206
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def cagr_of(m: np.ndarray) -> float:
    return float(np.cumprod(1.0 + m)[-1] ** (12.0 / len(m)) - 1.0) * 100.0


def boot_p_cagr(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> float:
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    if k < 2:
        return float("nan")
    fs = np.empty(nb)
    for i in range(nb):
        starts = rng.integers(0, n - block, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        fs[i] = cagr_of(a[idx]) - cagr_of(b[idx])
    return float((fs <= 0).mean())


def event_book(cal: pd.DatetimeIndex, spx: pd.Series, tb: pd.Series,
               days: list[int], L: float, bp: float) -> tuple[pd.Series, pd.Series]:
    """발표일 종가까지 보유. 진입은 전일 종가."""
    w = np.zeros(len(cal))
    for p in days:
        if p - 1 >= 0:
            w[p - 1] = L      # 전일 종가에 진입해 다음 날 종가까지 보유
            w[p] = 0.0        # 발표일 종가에 청산
    r = np.zeros(len(cal))
    turn = np.zeros(len(cal))
    h = 0.0
    c = bp / 1e4
    sp = spx.to_numpy(float)
    tbv = tb.to_numpy(float)
    for t in range(len(cal)):
        cash = 1.0 - h
        ex = h * (sp[t] - tbv[t]) - max(0.0, h - 1.0) * FIN / 252.0
        R = tbv[t] + ex
        if 1.0 + R > 0:
            h = h * (1.0 + sp[t]) / (1.0 + R) if h != 0 else 0.0
        if abs(w[t] - h) > 1e-12:
            tr = abs(w[t] - h)
            R = (1.0 + R) * (1.0 - c * tr) - 1.0
            turn[t] = tr
            h = w[t]
        r[t] = R
    return pd.Series(r, index=cal), pd.Series(turn, index=cal)


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]
    spx = A.R_SPX.reindex(cal).fillna(0.0)
    tb = A.R_TB.reindex(cal).fillna(0.0)

    d = pd.read_csv(RAW / "fomc_meetings_1994_2020.csv", parse_dates=["date"])
    days = []
    for ts in d["date"]:
        pos = cal.searchsorted(ts)
        if 0 <= pos < len(cal) and pos > 0:
            days.append(int(pos))
    days = sorted(set(days))

    m0, _ = A.monthly_view(0)
    c0 = A.c0_targets(m0).set_index("D")[["S", "B"]].rename(columns={"B": "B10"})
    c0 = c0[(c0.index >= cal[0]) & (c0.index <= cal[-1])]
    assets = pd.DataFrame({"S": spx, "B10": A.R_B10.reindex(cal).fillna(0.0)})
    base = A.simulate(assets, c0)
    br = base["r"]
    m_base = met(br.to_numpy(float))
    mb = monthly(br)

    rows = {}
    for L in GRID:
        r, turn = event_book(cal, spx, tb, days, float(L), BP)
        m = met(r.to_numpy(float))
        rows[L] = {"L": L, "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                   "calmar": round(m[2], 3), "turnover": round(float(turn.sum()) / (len(cal) / 252.0), 3)}

    okL = [L for L in GRID if rows[L]["mdd"] >= m_base[1]]
    Ls = max(okL) if okL else 1
    r, turn = event_book(cal, spx, tb, days, float(Ls), BP)
    m = met(r.to_numpy(float))
    f = m[0] - m_base[0]
    p = boot_p_cagr(monthly(r), mb, BLOCK, NBOOT, SEED)
    i1 = (r.index >= H1[0]) & (r.index <= H1[1])
    i2 = (r.index >= H2[0]) & (r.index <= H2[1])
    f1 = met(r[i1].to_numpy(float))[0] - met(br[i1].to_numpy(float))[0]
    f2 = met(r[i2].to_numpy(float))[0] - met(br[i2].to_numpy(float))[0]
    pass_ = (f >= THR) and (Ls >= 2) and (p < ALPHA) and (f1 > 0) and (f2 > 0)

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "events": int(len(days)), "cost_bps": BP, "fin": FIN, "thr": THR, "alpha": ALPHA,
           "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 1, "L_star": Ls,
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3)},
           "grid": {str(k): v for k, v in rows.items()},
           "cand": {"label": "FOMC 드리프트 L*=%d" % Ls, "L": Ls, "cagr": round(m[0], 2),
                    "mdd": round(m[1], 2), "calmar": round(m[2], 3), "f": round(f, 2),
                    "p": round(p, 3), "h1": round(f1, 2), "h2": round(f2, 2), "pass": bool(pass_)}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("기준 C0   CAGR %.2f  MDD %.2f  Calmar %.3f  (회의 %d건)"
          % (m_base[0], m_base[1], m_base[2], len(days)))
    for L in GRID:
        d2 = rows[L]
        print("  L=%d  CAGR %6.2f  MDD %7.2f  Calmar %5.3f  회전 %.2f%s"
              % (L, d2["cagr"], d2["mdd"], d2["calmar"], d2["turnover"], "  <= L*" if L == Ls else ""))
    print("L*=%d  CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.2f  p %.3f  앞 %+.2f 뒤 %+.2f  %s"
          % (Ls, m[0], m[1], m[2], f, p, f1, f2, "통과" if pass_ else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
