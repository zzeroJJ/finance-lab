#!/usr/bin/env python3
"""q158 사후 진단(등급 밖) — 평균 노출 위약.

주간 칸의 이득이 '결정 주기'가 아니라 '평균 주식 노출을 16% 깎은 수준 효과'인지 가른다.
g ≡ mean(g_week) 상수 판을 같은 식으로 조립해 비교한다. 사전등록 판정에는 쓰지 않는다.

T 다리(rT2)와 회전(to_base)은 daily.csv 값을 그대로 쓴다. 게이트가 상수라 회전은 기준과 같다.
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

LO_WARM, LO, HI = "1988-01-04", "2004-01-02", "2026-11-30"
LEV, SPREAD, BPS = 1.64, 0.02, 5.0

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"

import c0_lib as A  # noqa: E402


def mets(x: pd.Series) -> dict:
    y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    tr = dd.idxmin()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "mdd_peak": str(eq.loc[:tr].idxmax().date()), "mdd_trough": str(tr.date())}


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    rmat = pd.DataFrame({"SPX": r_spx, "BOND": r_b10}, index=cal)

    def at(p: pd.Series, dates) -> np.ndarray:
        idx = p.index.to_numpy()
        pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
        out = np.full(len(pos), np.nan)
        ok = pos >= 0
        out[ok] = p.to_numpy(float)[pos[ok]]
        return out

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n_, m_ = M.shape
        h = np.zeros(m_)
        out = np.zeros(n_)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (0.004 / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    mview, _ = A.monthly_view(0)
    c0t = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)

    d = pd.read_csv(HERE / "daily.csv", index_col=0, parse_dates=True)
    win = (d.index >= pd.Timestamp(LO)) & (d.index <= pd.Timestamp(HI))
    gbar_w = float(d["g_week"][win].mean())
    gbar_d = float(d["g_daily"][win].mean())
    rT2 = d["rT2"].reindex(cal)
    to_base = d["to_base"].reindex(cal).fillna(0.0)

    out = {"gbar_week": round(gbar_w, 4), "gbar_daily": round(gbar_d, 4), "cells": {}}
    for name, gv in (("placebo_week_mean", gbar_w), ("placebo_daily_mean", gbar_d)):
        c0p = pd.DataFrame({"SPX": base_S.to_numpy() * gv, "B10": base_B.to_numpy()}, index=cal)
        rCp = sim(rmat, c0p.reindex(wC.index).rename(columns={"B10": "BOND"}))
        mix = 0.5 * rCp + 0.5 * rT2
        rs = (LEV * mix.to_numpy(float)
              - (LEV - 1.0) * (tb.to_numpy(float) + SPREAD / 252.0)
              - LEV * to_base.to_numpy(float) * BPS / 1e4)
        out["cells"][name] = mets(pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal))
    out["base"] = mets(d["LB1_base"])
    out["weekly"] = mets(d["LB1_weekly"])
    out["daily"] = mets(d["LB1_daily"])
    ph = out["cells"]["placebo_week_mean"]
    for k in ("weekly",):
        out[f"timing_effect_{k}"] = {
            "dCalmar_vs_placebo": round(out[k]["calmar"] - ph["calmar"], 3),
            "dMDD_vs_placebo": round(out[k]["mdd"] - ph["mdd"], 2),
            "dCAGR_vs_placebo": round(out[k]["cagr"] - ph["cagr"], 2),
            "level_effect_vs_base": {"dCalmar": round(ph["calmar"] - out["base"]["calmar"], 3),
                                     "dMDD": round(ph["mdd"] - out["base"]["mdd"], 2),
                                     "dCAGR": round(ph["cagr"] - out["base"]["cagr"], 2)}}
    (HERE / "result_placebo.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
