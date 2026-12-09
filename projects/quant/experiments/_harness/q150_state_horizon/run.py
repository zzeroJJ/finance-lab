#!/usr/bin/env python3
"""q150 — C0 추세 지평을 실현변동성 국면에 조건부로(고변동 6·9개월/저변동 12개월) 바꾸면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q150_state_horizon (74f1b54).
  A안: L_t = 6 if vol63 > vol252 else 12
  B안: L_t = 9 / 12
그 외 C0 규칙(인플레·EY 1.5배와 F1 게이트·B1 재진입·F2 비대칭 평활)과 MOC·편도 5bp·배율 1.0 동결.
창 1988-01-04~2026-11-30. 판정 5조건 전부.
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

LO, HI = "1988-01-04", "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
THR, ALPHA = 0.030, 0.10
NBOOT, BLOCK, SEED = 2000, 252, 150
CELLS = {"A_6_12": (6, 12), "B_9_12": (9, 12)}

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def main() -> int:
    A.COST_BPS = 5.0
    orig = A.sma_state

    m0, _ = A.monthly_view(0)
    v63 = pd.Series(np.asarray(m0["vol63"], float), index=m0.index)
    v252 = pd.Series(np.asarray(m0["vol252"], float), index=m0.index)
    vh = (v63 > v252).where(v63.notna() & v252.notna())

    def make_sma(lh: int, ll: int):
        def f(p: pd.Series, L: int) -> pd.Series:
            mh, ml = p.rolling(lh).mean(), p.rolling(ll).mean()
            ch, cl = p.rolling(lh).count(), p.rolling(ll).count()
            st = vh.reindex(p.index).to_numpy(dtype=object)
            hi = np.array([bool(x) if x is not None and x == x else False for x in st])
            up_h = ((p > mh) & (ch == lh)).to_numpy()
            up_l = ((p > ml) & (cl == ll)).to_numpy()
            ok_h = (ch == lh).to_numpy()
            ok_l = (cl == ll).to_numpy()
            val = np.where(hi, up_h, up_l).astype(float)
            ok = np.where(hi, ok_h, ok_l)
            return pd.Series(np.where(ok, val, np.nan), index=p.index)
        return f

    def run(lh: int, ll: int) -> pd.Series:
        A.sma_state = make_sma(lh, ll)
        try:
            b = Q6B.monthly_books(0)
            out = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")
        finally:
            A.sma_state = orig
        r = out["r"].copy()
        r.index = pd.DatetimeIndex(r.index)
        r.attrs["turn"] = out["turn"]
        return r

    base_r = run(12, 12)
    idx = base_r.index
    I = idx[(idx >= LO) & (idx <= HI)]
    b_r = base_r.reindex(I).fillna(0.0).to_numpy(float)
    base = met(b_r)
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])
    b1, b2 = met(b_r[m1]), met(b_r[m2])
    turn = base_r.attrs["turn"]
    yrs = (I[-1] - I[0]).days / 365.25
    base_turn = float(turn[(turn.index >= LO) & (turn.index <= HI)].sum() / yrs)
    hi_share = float(vh.reindex(m0.index[(m0["D"] >= pd.Timestamp(LO)) & (m0["D"] <= pd.Timestamp(HI))]).mean())

    res = {"experiment": "q150_state_horizon",
           "window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "alpha": ALPHA, "boot": {"block": BLOCK, "B": NBOOT, "seed": SEED},
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                    "turnover": round(base_turn, 2)},
           "vol_high_share": round(hi_share, 4), "cells": {}}

    for name, (lh, ll) in CELLS.items():
        r = run(lh, ll)
        rv = r.reindex(I).fillna(0.0).to_numpy(float)
        m = met(rv)
        f = m[2] - base[2]
        a, bb = met(rv[m1]), met(rv[m2])
        f1, f2 = a[2] - b1[2], bb[2] - b2[2]
        p0 = boot_f(rv, b_r)
        tr = r.attrs["turn"]
        tv = float(tr[(tr.index >= LO) & (tr.index <= HI)].sum() / yrs)
        cond = {"d_calmar": bool(f >= THR), "d_mdd": bool((m[1] - base[1]) >= 2.0),
                "d_cagr": bool((m[0] - base[0]) >= -0.50), "p": bool(p0 <= ALPHA),
                "halves": bool(f1 > 0 and f2 > 0)}
        res["cells"][name] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "d_cagr": round(m[0] - base[0], 2), "d_mdd": round(m[1] - base[1], 2), "f": round(f, 4),
            "p_f_le0": round(p0, 3), "h1_f": round(f1, 4), "h2_f": round(f2, 4),
            "turnover": round(tv, 2), "cond": cond, "pass": bool(all(cond.values())),
        }

    ok = [k for k, v in res["cells"].items() if v["pass"]]
    res["verdict"] = ("채택 " + ",".join(ok)) if ok else "미달"
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행, 고변동 월 비율 %.1f%%" % (hi_share * 100))
    print("기준 C0 %.2f / %.2f  Calmar %.3f  회전 %.2f" % (base[0], base[1], base[2], base_turn))
    for k, v in res["cells"].items():
        print("%-9s CAGR %6.2f (%+0.2f)  MDD %7.2f (%+0.2f)  Calmar %.3f  f %+0.4f  p %.3f  반쪽 %+0.3f·%+0.3f  회전 %.2f  %s"
              % (k, v["cagr"], v["d_cagr"], v["mdd"], v["d_mdd"], v["calmar"], v["f"], v["p_f_le0"],
                 v["h1_f"], v["h2_f"], v["turnover"], "채택" if v["pass"] else "미달"))
        print("   조건", v["cond"])
    print("판정:", res["verdict"])
    return 0


def boot_f(a: np.ndarray, bser: np.ndarray) -> float:
    n = len(a)
    nb = int(np.ceil(n / BLOCK))
    rng = np.random.default_rng(SEED)
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        rows = np.concatenate([np.arange(s, min(s + BLOCK, n)) for s in st])
        fs[i] = met(a[rows])[2] - met(bser[rows])[2]
    return float((fs <= 0).mean())


if __name__ == "__main__":
    raise SystemExit(main())
