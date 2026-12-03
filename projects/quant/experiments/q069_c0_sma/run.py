#!/usr/bin/env python3
"""q069 — C0의 추세 기간을 바꾸면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q069_c0_sma (576a220).

f = Calmar(C0변형) − Calmar(C0 12개월). SMA 기간 6·9·15·18·24.
창 2004-01-02~2026-11-30, 배율 1.0, 결정일 종가, 비용 0.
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

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR = 0.02
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261204
LS = [6, 9, 15, 18, 24]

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
    A.COST_BPS = 0.0
    orig = A.sma_state

    def c0_with(L: int) -> pd.Series:
        A.sma_state = (lambda p, L_: orig(p, L)) if True else orig
        try:
            b = Q6B.monthly_books(0)
            r = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
        finally:
            A.sma_state = orig
        r.index = pd.DatetimeIndex(r.index)
        return r

    base_r = c0_with(12)
    idx = base_r.index
    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    b_r = base_r.reindex(I).fillna(0.0).to_numpy(float)
    base = met(b_r)
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])
    b1 = met(b_r[m1]); b2 = met(b_r[m2])

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "alpha": ALPHA,
           "base": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
           "bands": {}}

    for L in LS:
        r = c0_with(L).reindex(I).fillna(0.0).to_numpy(float)
        m = met(r)
        f = m[2] - base[2]
        a = met(r[m1]); bb = met(r[m2])
        f1, f2 = a[2] - b1[2], bb[2] - b2[2]
        p0 = boot_f(r, b_r, I)
        res["bands"]["L%d" % L] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "f": round(f, 4), "p_f_le0": round(p0, 3),
            "h1_f": round(f1, 4), "h2_f": round(f2, 4),
            "half_same_sign": bool(f1 * f2 > 0),
            "pass": bool(f > THR and p0 < ALPHA and f1 * f2 > 0),
        }

    ok = [k for k, v in res["bands"].items() if v["pass"]]
    res["verdict"] = ("채택 " + ",".join(sorted(ok, key=lambda k: -res["bands"][k]["f"]))) if ok else "기각"
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    print("L12 기준 %.2f / %.2f  Calmar %.3f" % (base[0], base[1], base[2]))
    for L in LS:
        v = res["bands"]["L%d" % L]
        print("L%-3d CAGR %6.2f  MDD %7.2f  Calmar %.3f  f %+0.4f  p %.3f  반쪽 %+0.3f·%+0.3f %s  %s"
              % (L, v["cagr"], v["mdd"], v["calmar"], v["f"], v["p_f_le0"],
                 v["h1_f"], v["h2_f"], v["half_same_sign"], "채택" if v["pass"] else "미달"))
    print("판정:", res["verdict"])
    return 0


def boot_f(a: np.ndarray, bser: np.ndarray, idx: pd.DatetimeIndex) -> float:
    months = pd.PeriodIndex(idx, freq="M")
    order = np.unique(months)
    pos = {m: np.where(months == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = met(a[rows])[2] - met(bser[rows])[2]
    return float((fs <= 0).mean())


if __name__ == "__main__":
    raise SystemExit(main())
