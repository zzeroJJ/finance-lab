#!/usr/bin/env python3
"""q072 — 표본을 1988년부터 늘리면 세 다리 책의 우위가 남는가.

사전등록: projects/quant/prereg.md §q072_long_window.

f = CAGR(책) − CAGR(C0 1배)  [%p]
판정: f >= +1.0, ΔMDD >= −5.0%p, p(f* <= 0) < 0.10, 반쪽 두 창 부호 일치
창 1988-01-04~2026-11-30, 배율 2.086, 결정일 종가(MOC), 비용 0, 조달 T-bill+2.0%/yr.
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

LO, HI = "1988-01-04", "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
LEV = 2.086
SPREAD = 0.020
THR = 1.0
MDD_FLOOR = -5.0
ALPHA = 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261204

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


def boot_p(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> float:
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    fs = np.empty(nb)
    for i in range(nb):
        st = rng.integers(0, n - block, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in st])
        fs[i] = met(a[idx])[0] - met(b[idx])[0]
    return float((fs <= 0).mean())


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    D = Q54.daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    tb = D["tb"].reindex(I).fillna(0.0).to_numpy(float)
    c0 = D["C0"].reindex(I).ffill().fillna(0.0).to_numpy(float)
    g = D["G"].reindex(I).ffill().fillna(0.0).to_numpy(float)
    t = D["T"].reindex(I).ffill().fillna(0.0).to_numpy(float)
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])

    def book(mix: np.ndarray) -> np.ndarray:
        return LEV * mix - (LEV - 1.0) * (tb + SPREAD / 252.0)

    books = {
        "EQ3T": book((c0 + g + t) / 3.0),
        "LB1": book((c0 + t) / 2.0),
        "C0": c0,
        "B0": A.R_SPX.reindex(I).fillna(0.0).to_numpy(float),
    }
    # B1 60/40: 월 1회 리밸런스, 회전 5bp
    bdf = pd.DataFrame({"s": A.R_SPX.reindex(I).fillna(0.0), "b": A.R_B10.reindex(I).fillna(0.0)})
    per = pd.PeriodIndex(bdf.index, freq="M")
    first = ~per.duplicated()
    w_s = pd.Series(np.where(first, 0.6, np.nan), index=bdf.index).ffill()
    prev_mix = w_s.shift(1).fillna(0.6)
    r_bs = prev_mix * bdf["s"] + (1.0 - prev_mix) * bdf["b"]
    turn = (np.where(first, 0.0, np.abs(prev_mix - prev_mix.shift(1).fillna(0.6))))
    books["B1"] = (r_bs.to_numpy(float) - turn * 5.0 / 1e4)

    mm = {k: met(v) for k, v in books.items()}
    mb = {k: ((1.0 + pd.Series(v, index=I)).resample("ME").prod() - 1.0).to_numpy(float)
          for k, v in books.items()}

    f0 = mm["EQ3T"][0] - mm["C0"][0]
    d0 = mm["EQ3T"][1] - mm["C0"][1]
    p0 = boot_p(mb["EQ3T"], mb["C0"], BLOCK, NBOOT, SEED)
    f1_ = mm["LB1"][0] - mm["C0"][0]
    d1_ = mm["LB1"][1] - mm["C0"][1]
    p1_ = boot_p(mb["LB1"], mb["C0"], BLOCK, NBOOT, SEED)

    def half(r, m):
        return met(r[m])

    h_eq = [round(half(books["EQ3T"], m1)[0] - half(books["C0"], m1)[0], 2),
            round(half(books["EQ3T"], m2)[0] - half(books["C0"], m2)[0], 2)]
    h_lb = [round(half(books["LB1"], m1)[0] - half(books["C0"], m1)[0], 2),
            round(half(books["LB1"], m2)[0] - half(books["C0"], m2)[0], 2)]

    ok_eq = (f0 >= THR) and (d0 >= MDD_FLOOR) and (p0 < ALPHA) and h_eq[0] > 0 and h_eq[1] > 0
    ok_lb = (f1_ >= THR) and (d1_ >= MDD_FLOOR) and (p1_ < ALPHA) and h_lb[0] > 0 and h_lb[1] > 0

    # 10년 단위 연율 CAGR(조달 비용 드래그 확인용)
    dec = {}
    for k in ("EQ3T", "LB1", "C0", "B0", "B1"):
        rr = pd.Series(books[k], index=I)
        dec[k] = {str(y): round(float(((1.0 + rr[rr.index.year == y]).prod()) ** (252.0 / max(1, int((rr.index.year == y).sum()))) - 1.0) * 100.0, 2)
                  for y in (1988, 1995, 2000, 2005, 2010, 2015, 2020, 2025)}

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)), "lev": LEV,
           "spread": SPREAD, "cost_bps": 0.0, "thr": THR, "mdd_floor": MDD_FLOOR,
           "alpha": ALPHA, "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 2,
           "books": {k: {"cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3)}
                     for k, v in mm.items()},
           "eq3t": {"f": round(f0, 2), "dmdd": round(d0, 2), "p": round(p0, 3),
                    "h1": h_eq[0], "h2": h_eq[1], "pass": bool(ok_eq)},
           "lb1": {"f": round(f1_, 2), "dmdd": round(d1_, 2), "p": round(p1_, 3),
                   "h1": h_lb[0], "h2": h_lb[1], "pass": bool(ok_lb)},
           "by_year": dec}
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s  %d행  배율 %.3f  조달 T-bill+%.1f%%  비용 0  N=2"
          % (res["window"][0], res["window"][1], res["days"], LEV, SPREAD * 100))
    for k in ("B0", "B1", "C0", "EQ3T", "LB1"):
        d = res["books"][k]
        print("%-5s CAGR %6.2f  MDD %7.2f  Calmar %.3f" % (k, d["cagr"], d["mdd"], d["calmar"]))
    print("EQ3T 대 C0  f %+6.2f  dMDD %+6.2f  p %.3f  앞 %+5.2f 뒤 %+5.2f  %s"
          % (f0, d0, p0, h_eq[0], h_eq[1], "통과" if ok_eq else "미달"))
    print("LB1  대 C0  f %+6.2f  dMDD %+6.2f  p %.3f  앞 %+5.2f 뒤 %+5.2f  %s"
          % (f1_, d1_, p1_, h_lb[0], h_lb[1], "통과" if ok_lb else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
