#!/usr/bin/env python3
"""q116 — 실질금리를 금 다리 조건에 넣으면 CAGR이나 MDD가 좋아지는가.

사전등록: projects/quant/prereg.md §q116_real_yield.
금 다리 비중 W를 실질금리(DFII10) 12개월 변화로 바꾼 네 칸을 EQ3T로 다시 조립한다.
f = CAGR(후보) − CAGR(EQ3T 기준). 창 2004-01-02~2026-11-30, 배율 2.086 고정.
"""
from __future__ import annotations

import importlib.util
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR_CAGR, MDD_GATE, ALPHA = 0.30, -2.0, 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261208

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import sys
sys.path.insert(0, str(REPO / "projects/quant/code"))


def load(rel: str, name: str):
    spec = importlib.util.spec_from_file_location(name, REPO / rel)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


Q54 = load("projects/quant/experiments/q054_daily_brake/run.py", "q54")
S = load("projects/quant/code/sleeves.py", "sl")
A = S.A


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def real_yield_month() -> pd.Series:
    s = S.price("dfii10_fred.csv", "DFII10")
    return pd.Series(A.asof(s, S.ME), index=S.PIDX)


def gold_leg_from_w(w: pd.Series, gold_ret: pd.Series, tb_d: pd.Series) -> pd.Series:
    """월 비중(이미 shift 완료)을 그 달 일별 금 초과수익에 적용."""
    wm = pd.Series(w.to_numpy(float), index=pd.PeriodIndex(w.index, freq="M"))
    per = pd.PeriodIndex(tb_d.index, freq="M")
    wd = pd.Series(wm.reindex(per).fillna(0.0).to_numpy(float), index=tb_d.index)
    return tb_d + wd * (gold_ret - tb_d)


def boot_cagr(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    """월 블록(12개월) 부트스트랩. p(f* <= 0)."""
    months = pd.PeriodIndex(idx, freq="M")
    order = np.unique(months)
    pos = {m: np.where(months == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])
        ix = np.concatenate([pos[m] for m in take])
        out[i] = metrics(a[ix])[0] - metrics(b[ix])[0]
    return float((out <= 0.0).mean())


def main() -> int:
    A.COST_BPS = 0.0
    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb_d = D["tb"].reindex(idx).fillna(0.0)
    gold_d = A.gold_d.copy()
    gold_d.index = pd.DatetimeIndex(gold_d.index)
    gold_ret = gold_d.pct_change().reindex(idx).fillna(0.0)

    ry = real_yield_month()
    dry = (ry - ry.shift(12)).dropna()
    g_r, g_w = S.gold_card(tb_m, 0.0)
    trend = g_w.copy()                      # 이미 shift(1) 완료
    trend.index = pd.PeriodIndex(trend.index, freq="M")

    cond = {
        "A1_ry_only": pd.Series(np.where(dry < 0, 1.0, 0.0), index=dry.index),
        "A2_trend_and_ry": pd.Series(
            np.where((trend.reindex(dry.index).fillna(0.0) > 0) & (dry < 0), 1.0, 0.0), index=dry.index),
        "A3_trend_or_ry": pd.Series(
            np.where((trend.reindex(dry.index).fillna(0.0) > 0) | (dry < 0), 1.0, 0.0), index=dry.index),
        "A4_linear": (0.8 - 1.2 * dry).clip(0.0, 1.0),
    }

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    T = tb_d.to_numpy(float)[sel]
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0).to_numpy(float)[sel]
    Tl = D["T"].reindex(idx).ffill().fillna(0.0).to_numpy(float)[sel]

    def eq3t(gleg: np.ndarray) -> tuple[np.ndarray, float, float, float]:
        mix = (C0 + gleg + Tl) / 3.0
        r, _, _ = Q54.path(mix, T, np.ones(len(mix)), "fixed")
        m = metrics(r)
        return r, *m

    base_r, b_cagr, b_mdd, b_cal = eq3t(D["G"].reindex(idx).ffill().fillna(0.0).to_numpy(float)[sel])

    out = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "lev": float(Q54.LEV_HI), "spread": float(Q54.SPREAD), "cost_bps": 0.0,
           "thr_cagr": THR_CAGR, "mdd_gate": MDD_GATE, "alpha": ALPHA,
           "base": {"cagr": round(b_cagr, 2), "mdd": round(b_mdd, 2), "calmar": round(b_cal, 3)},
           "cells": {}}

    for nm, w in cond.items():
        w_shift = w.shift(1).reindex(S.PIDX)
        g = gold_leg_from_w(w_shift.fillna(0.0), gold_ret, tb_d)
        gl = g.reindex(idx).ffill().fillna(0.0).to_numpy(float)[sel]
        r, c, m, cal = eq3t(gl)
        f = c - b_cagr
        dm = m - b_mdd
        p = boot_cagr(r, base_r, I)
        i1 = (I >= H1[0]) & (I <= H1[1])
        i2 = (I >= H2[0]) & (I <= H2[1])
        f1 = metrics(r[i1])[0] - metrics(base_r[i1])[0]
        f2 = metrics(r[i2])[0] - metrics(base_r[i2])[0]
        ok = (f >= THR_CAGR) and (dm >= MDD_GATE) and (p < ALPHA) and (f1 * f2 > 0)
        out["cells"][nm] = {
            "w_mean": round(float(w_shift.reindex(S.PIDX).fillna(0.0).mean()), 3),
            "cagr": round(c, 2), "mdd": round(m, 2), "calmar": round(cal, 3),
            "f": round(f, 2), "dmdd": round(dm, 2), "p": round(p, 3),
            "h1": round(f1, 2), "h2": round(f2, 2), "pass": bool(ok)}

    passed = [k for k, v in out["cells"].items() if v["pass"]]
    out["verdict"] = ("채택 " + ",".join(passed)) if passed else "기각"

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창", out["window"][0], "~", out["window"][1], out["days"], "행  배율", out["lev"])
    print("기준 EQ3T %.2f / %.2f / %.3f" % (b_cagr, b_mdd, b_cal))
    for nm, v in out["cells"].items():
        print("%-16s W %.2f  CAGR %6.2f  MDD %7.2f  Calmar %5.3f  f %+5.2f  dMDD %+5.2f  p %.3f  반쪽 %+5.2f·%+5.2f  %s"
              % (nm, v["w_mean"], v["cagr"], v["mdd"], v["calmar"], v["f"], v["dmdd"], v["p"],
                 v["h1"], v["h2"], "채택" if v["pass"] else "미달"))
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
