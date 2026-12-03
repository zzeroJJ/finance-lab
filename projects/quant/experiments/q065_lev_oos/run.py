#!/usr/bin/env python3
"""q065 — 앞 절반에서 고른 배율을 뒤 절반에 쓰면 수익이 남는가.

사전등록: projects/quant/prereg.md §q065_lev_oos (e1bec99).

f = CAGR(검증 절반, L*_선택) − CAGR(검증 절반, 기준). 양방향 × k 세 판 = 6칸.
문턱 f > +0.30%p, p(f*<=0) < 0.10. 결정일 종가, 비용 0.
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
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV_BASE = 2.086
SPREAD = 0.020
LGRID = np.round(np.arange(1.20, 2.3001, 0.02), 4)
THR = 0.30
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261204
VCAP = 3.0
VTGT = 0.08

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def lever(mix: np.ndarray, tb: np.ndarray, L: float) -> np.ndarray:
    return L * mix - (L - 1.0) * (tb + SPREAD / 252.0)


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    Q51 = load(REPO / "projects/quant/experiments/q051_turnover_cost/run.py", "q51")

    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0)
    G = D["G"].reindex(idx).ffill().fillna(0.0)
    T = D["T"].reindex(idx).ffill().fillna(0.0)
    tex = (T - tb)

    per = pd.PeriodIndex(idx, freq="M")
    W, _, _ = Q51.tsmom_weights(tb_m)
    gross = W.sum(axis=1)
    gross.index = pd.PeriodIndex(gross.index, freq="M")
    tex_m = tex.groupby(per).apply(lambda x: (1.0 + x).prod() - 1.0)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tb[sel].to_numpy(float)

    mix_base = ((C0 + G + T) / 3.0).to_numpy(float)[sel]
    r_base = lever(mix_base, Tb, LEV_BASE)

    def k_from_series(s_m: pd.Series) -> np.ndarray:
        s_m = s_m.copy()
        s_m.index = pd.PeriodIndex(s_m.index, freq="M")
        return s_m.reindex(per).ffill().fillna(1.0).to_numpy(float)

    g_mean36 = gross.rolling(36, min_periods=24).mean()
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    specs = {
        "k2": np.full(len(idx), 2.0),
        "kdyn": k_from_series((1.0 / g_mean36).clip(upper=VCAP)),
        "kvol8": k_from_series((VTGT / vol36).clip(upper=VCAP)),
    }

    masks = {"A_to_B": ((I >= H1[0]) & (I <= H1[1]), (I >= H2[0]) & (I <= H2[1])),
             "B_to_A": ((I >= H2[0]) & (I <= H2[1]), (I >= H1[0]) & (I <= H1[1]))}

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "alpha": ALPHA, "cells": {}, "base": {}}

    mixes = {}
    for nm, kd in specs.items():
        tprime = tb.to_numpy(float) + kd * tex.to_numpy(float)
        mixes[nm] = ((C0.to_numpy(float) + G.to_numpy(float) + tprime) / 3.0)[sel]

    for dname, (msk_pick, msk_test) in masks.items():
        rb_pick = r_base[msk_pick]
        rb_test = r_base[msk_test]
        I_test = I[msk_test]
        base_mdd = metrics(rb_pick)[1]
        res["base"][dname] = {"pick_cagr": round(metrics(rb_pick)[0], 2),
                              "pick_mdd": round(base_mdd, 2),
                              "test_cagr": round(metrics(rb_test)[0], 2),
                              "test_mdd": round(metrics(rb_test)[1], 2)}
        for nm in specs:
            mix = mixes[nm]
            best = None
            for L in LGRID:
                m = metrics(lever(mix[msk_pick], Tb[msk_pick], float(L)))
                gap = abs(m[1] - base_mdd)
                if best is None or gap < best[0] - 1e-12:
                    best = (gap, float(L))
            L = best[1]
            r_test = lever(mix[msk_test], Tb[msk_test], L)
            m = metrics(r_test)
            f = m[0] - metrics(rb_test)[0]
            p0 = boot_f(r_test, rb_test, I_test)
            res["cells"]["%s/%s" % (nm, dname)] = {
                "L_star": round(L, 2), "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                "f": round(f, 2), "p_f_le0": round(p0, 3),
                "pass": bool(f > THR and p0 < ALPHA),
            }

    res["verdict"] = "채택" if all(v["pass"] for v in res["cells"].values()) else "기각"
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행")
    for dname in masks:
        b = res["base"][dname]
        print("%s  선택절반 기준 %6.2f/%7.2f   검증절반 기준 %6.2f/%7.2f"
              % (dname, b["pick_cagr"], b["pick_mdd"], b["test_cagr"], b["test_mdd"]))
    for key, v in res["cells"].items():
        print("%-14s L* %.2f  CAGR %6.2f  MDD %7.2f  f %+5.2f  p %.3f  %s"
              % (key, v["L_star"], v["cagr"], v["mdd"], v["f"], v["p_f_le0"],
                 "통과" if v["pass"] else "미달"))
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
        starts = rng.integers(0, max(n - BLOCK + 1, 1), size=nb)
        take = np.concatenate([order[s:s + BLOCK] for s in starts])
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = metrics(a[rows])[0] - metrics(bser[rows])[0]
    return float((fs <= 0).mean())


if __name__ == "__main__":
    raise SystemExit(main())
