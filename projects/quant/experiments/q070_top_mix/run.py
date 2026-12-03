#!/usr/bin/env python3
"""q070 — 세 다리 비중 격자에서 CAGR 상위 3과 Calmar 상위 3.

사전등록: projects/quant/prereg.md §q070_top_mix (6fd876b).

다리: C0(현행 12개월), G1(q068 채택 변동성 목표 10%), T(TSMOM).
비중 5% 격자 231개, 배율 2.086 고정, 결정일 종가, 비용 0.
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
LEV = 2.086
SPREAD = 0.020
STEP = 0.05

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


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    D = Q54.daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0)
    T = D["T"].reindex(idx).ffill().fillna(0.0)

    # G1: 12개월 초과수익 > 0 이면 변동성 목표 10%(상한 2)
    tb_m = S.tb_month()
    gp = S.month_px(A.gold_d)
    ex12 = gp / gp.shift(12) - (1.0 + tb_m).cumprod() / (1.0 + tb_m).cumprod().shift(12)
    vol36 = gp.pct_change().rolling(36, min_periods=24).std() * np.sqrt(12.0)
    wg = ((ex12 > 0).astype(float) * (0.10 / vol36).clip(upper=2.0)).fillna(0.0)
    per = pd.PeriodIndex(idx, freq="M")
    wg.index = pd.PeriodIndex(wg.index, freq="M")
    wgd = wg.shift(1).reindex(per).ffill().fillna(0.0).to_numpy(float)
    gold = A.gold_d.copy(); gold.index = pd.DatetimeIndex(gold.index)
    gret = gold.pct_change().reindex(idx).fillna(0.0).to_numpy(float)
    tbv = tb.to_numpy(float)
    G = tbv + wgd * (gret - tbv)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tbv[sel]
    c0, g, t = C0.to_numpy(float)[sel], G[sel], T.to_numpy(float)[sel]
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])

    def book(w0, w1, w2):
        mix = w0 * c0 + w1 * g + w2 * t
        return LEV * mix - (LEV - 1.0) * (Tb + SPREAD / 252.0)

    rows = []
    steps = np.round(np.arange(0.0, 1.0001, STEP), 2)
    for w0 in steps:
        for w1 in steps:
            w2 = round(1.0 - w0 - w1, 2)
            if w2 < -1e-9 or w2 > 1.0:
                continue
            w2 = max(w2, 0.0)
            r = book(w0, w1, w2)
            m = met(r)
            a = met(r[m1]); b = met(r[m2])
            rows.append({"w": [round(w0, 2), round(w1, 2), round(w2, 2)],
                         "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
                         "h1": [round(a[0], 2), round(a[1], 2)],
                         "h2": [round(b[0], 2), round(b[1], 2)]})

    eq3t = met(book(1 / 3, 1 / 3, 1 / 3))
    top_cagr = sorted(rows, key=lambda d: -d["cagr"])[:3]
    top_cal = sorted(rows, key=lambda d: -d["calmar"])[:3]
    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)), "lev": LEV,
           "eq3t_ref": {"cagr": round(eq3t[0], 2), "mdd": round(eq3t[1], 2), "calmar": round(eq3t[2], 3)},
           "top_cagr": top_cagr, "top_calmar": top_cal, "n": len(rows)}
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행, 조합", len(rows))
    print("참고 EQ3T(C0 1/3·G 1/3·T 1/3) %.2f / %.2f  Calmar %.3f"
          % (res["eq3t_ref"]["cagr"], res["eq3t_ref"]["mdd"], res["eq3t_ref"]["calmar"]))
    print("CAGR 상위 3")
    for d in top_cagr:
        print("  w C0 %.2f G %.2f T %.2f  CAGR %6.2f  MDD %7.2f  Calmar %.3f  앞 %.2f/%.2f  뒤 %.2f/%.2f"
              % (d["w"][0], d["w"][1], d["w"][2], d["cagr"], d["mdd"], d["calmar"],
                 d["h1"][0], d["h1"][1], d["h2"][0], d["h2"][1]))
    print("Calmar 상위 3")
    for d in top_cal:
        print("  w C0 %.2f G %.2f T %.2f  CAGR %6.2f  MDD %7.2f  Calmar %.3f  앞 %.2f/%.2f  뒤 %.2f/%.2f"
              % (d["w"][0], d["w"][1], d["w"][2], d["cagr"], d["mdd"], d["calmar"],
                 d["h1"][0], d["h1"][1], d["h2"][0], d["h2"][1]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
