#!/usr/bin/env python3
"""q066 — 세 다리 비중 격자에서 EQ3T·LB1을 동시에 이기는 조합이 있는가.

사전등록: projects/quant/prereg.md §q066_mix_grid (4db5f2b).

w = (w_C0, w_G, w_T), 5% 격자 231개. 배율 2.086 고정, 결정일 종가, 비용 0.
판정: 전체 창과 반쪽 두 창 모두에서 f_CAGR > 0 이고 f_MDD > 0.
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


def met(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    return (float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0,
            float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0)


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0).to_numpy(float)
    G = D["G"].reindex(idx).ffill().fillna(0.0).to_numpy(float)
    T = D["T"].reindex(idx).ffill().fillna(0.0).to_numpy(float)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tb[sel].to_numpy(float)
    c0, g, t = C0[sel], G[sel], T[sel]
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])

    def book(w0: float, w1: float, w2: float) -> np.ndarray:
        mix = w0 * c0 + w1 * g + w2 * t
        return LEV * mix - (LEV - 1.0) * (Tb + SPREAD / 252.0)

    base = {"EQ3T": book(1 / 3, 1 / 3, 1 / 3), "LB1": book(0.5, 0.0, 0.5)}
    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "base": {}, "grid": [], "winners": []}
    for nm, r in base.items():
        m = met(r)
        res["base"][nm] = {"cagr": round(m[0], 2), "mdd": round(m[1], 2),
                           "h1": [round(x, 2) for x in met(r[m1])],
                           "h2": [round(x, 2) for x in met(r[m2])]}
    bmax_cagr = max(res["base"][k]["cagr"] for k in base)
    bmax_mdd = max(res["base"][k]["mdd"] for k in base)

    steps = np.round(np.arange(0.0, 1.0001, STEP), 2)
    for w0 in steps:
        for w1 in steps:
            w2 = round(1.0 - w0 - w1, 2)
            if w2 < -1e-9 or w2 > 1.0:
                continue
            w2 = max(w2, 0.0)
            r = book(w0, w1, w2)
            m = met(r)
            a = met(r[m1])
            b = met(r[m2])
            res["grid"].append({"w": [w0, w1, w2],
                                "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                                "calmar": round(m[0] / abs(m[1]), 3),
                                "h1": [round(x, 2) for x in a], "h2": [round(x, 2) for x in b],
                                "dom": bool(m[0] > bmax_cagr and m[1] > bmax_mdd),
                                "dom_half": bool(m[0] > bmax_cagr and m[1] > bmax_mdd
                                                 and a[0] > max(res["base"][k]["h1"][0] for k in base)
                                                 and a[1] > max(res["base"][k]["h1"][1] for k in base)
                                                 and b[0] > max(res["base"][k]["h2"][0] for k in base)
                                                 and b[1] > max(res["base"][k]["h2"][1] for k in base))})

    res["winners"] = [d["w"] for d in res["grid"] if d["dom_half"]]
    res["n_dom"] = sum(1 for d in res["grid"] if d["dom"])
    res["n_dom_half"] = len(res["winners"])
    res["verdict"] = "우월 조합 있음" if res["n_dom_half"] > 0 else "현행 두 책이 지배되지 않는다"

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창", res["window"][0], "~", res["window"][1], res["days"], "행, 조합", len(res["grid"]))
    for nm in base:
        b = res["base"][nm]
        print("%-5s %6.2f / %7.2f   앞 %6.2f/%7.2f  뒤 %6.2f/%7.2f"
              % (nm, b["cagr"], b["mdd"], b["h1"][0], b["h1"][1], b["h2"][0], b["h2"][1]))
    print("전체 창 지배 조합", res["n_dom"], "개, 반쪽까지 지배", res["n_dom_half"], "개")
    top = sorted(res["grid"], key=lambda d: -(d["calmar"]))[:8]
    for d in top:
        print("  w C0 %.2f G %.2f T %.2f  CAGR %6.2f  MDD %7.2f  Calmar %.3f"
              % (d["w"][0], d["w"][1], d["w"][2], d["cagr"], d["mdd"], d["calmar"]))
    print("판정:", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
