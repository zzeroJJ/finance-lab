#!/usr/bin/env python3
"""q145 — 두 다리가 같이 주식 롱일 때 주식 총노출을 상한으로 자르면 LB1 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q145_stock_overlap (커밋 21f15c2 / rebase 후 4b5bf93).

겹침 ws = 0.5·wC_SPX + 0.5·k·wT_SPX (레버리지 전). e = max(0, ws − c).
mix' = mix − e·(r_SPX − r_TB). 잘린 몫은 현금. 회전은 SPX 열만 다시 센다.
LB1 = 1.64·mix' − 0.64·(tb+2.0%/252) − 1.64·회전·5bp. 창 2004-01-02~2026-11-30, MOC.
"""
from __future__ import annotations

import json
import runpy
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
Q144 = REPO / "projects/quant/experiments/_harness/q144_usd_tilt/run.py"

g = runpy.run_path(str(Q144), run_name="q144_lib")
cal_all = g["cal_all"]
tb = g["tb"]
r_spx = g["r_spx"]
build = g["build"]
curve = g["curve"]
wC_asof = g["wC_asof"]
LEV, SPREAD, BPS = g["LEV"], g["SPREAD"], g["BPS"]
LO, HI = g["LO"], g["HI"]
B_BOOT, BLOCK, SEED, HALF = g["B_BOOT"], g["BLOCK"], g["SEED"], g["HALF"]
CAL = pd.DatetimeIndex(cal_all)
fund = tb + SPREAD / 252.0

base = build(None)
k_d = base["k"].reindex(CAL).ffill().fillna(1.0)
wT_spx = base["wT"]["SPX"].reindex(CAL).fillna(0.0)
ws = 0.5 * wC_asof["SPX"].reindex(CAL).fillna(0.0) + 0.5 * k_d * wT_spx
to_base = base["to"].reindex(CAL).fillna(0.0).to_numpy(float)
mix_base = base["r"].reindex(CAL).fillna(0.0).to_numpy(float)
tbv = tb.reindex(CAL).fillna(0.0).to_numpy(float)
rspx = r_spx.reindex(CAL).fillna(0.0).to_numpy(float)

W = CAL >= pd.Timestamp(LO)
cal = CAL[W]
NN = len(cal)
ANN = 365.25 / float((cal[-1] - cal[0]).days)

ws_v = ws.to_numpy(float)


def book(c: float | None):
    if c is None:
        return (LEV * mix_base - (LEV - 1.0) * fund.reindex(CAL).fillna(0.0).to_numpy(float)
                - LEV * to_base * (BPS / 1e4)), np.zeros(NN)
    e = np.clip(ws_v - c, 0.0, None)
    mix = mix_base - e * (rspx - tbv)
    to = to_base - np.abs(np.diff(ws_v, prepend=ws_v[0])) + np.abs(
        np.diff(np.minimum(ws_v, c), prepend=min(ws_v[0], c)))
    r = LEV * mix - (LEV - 1.0) * fund.reindex(CAL).fillna(0.0).to_numpy(float) - LEV * to * (BPS / 1e4)
    return r, e


R = {}
R["base"], _ = book(None)
cells = {}
for c in (0.75, 1.00):
    R[f"c{c:.2f}"], e_all = book(c)
    e = e_all[W]
    cr = curve(R[f"c{c:.2f}"][W], cal)
    cb = curve(R["base"][W], cal)
    cells[f"c{c:.2f}"] = {
        "cap": c,
        "cagr": round(cr[0], 3), "mdd": round(cr[1], 3), "calmar": round(cr[2], 4),
        "d_cagr": round(cr[0] - cb[0], 3), "d_mdd": round(cr[1] - cb[1], 3),
        "d_calmar": round(cr[2] - cb[2], 4),
        "bind_share": round(float((ws_v[W] > c).mean()), 4),
        "e_mean": round(float(e.mean()), 4),
        "e_max": round(float(e.max()), 4),
        "stock_gross_postlev_mean": round(float(LEV * ws_v[W].mean()), 3),
    }
c_base = curve(R["base"][W], cal)
cells["base"] = {"cagr": round(c_base[0], 3), "mdd": round(c_base[1], 3), "calmar": round(c_base[2], 4),
                 "ws_mean": round(float(ws_v[W].mean()), 4), "ws_max": round(float(ws_v[W].max()), 4),
                 "ws_gt75": round(float((ws_v[W] > 0.75).mean()), 4)}

# ---------------- 부트스트랩 (252일 이동 블록, B=2,000, 시드 144) ----------------
rng = np.random.default_rng(SEED)
nb = NN // BLOCK
tail = NN - nb * BLOCK
picks = []
for _ in range(B_BOOT):
    pick = rng.integers(0, nb, nb)
    picks.append(np.concatenate([np.arange(b_ * BLOCK, (b_ + 1) * BLOCK) for b_ in pick]
                                + ([np.arange(nb * BLOCK, NN)] if tail else [])))


def boot_stats(r):
    out = np.empty(B_BOOT)
    for i, idx in enumerate(picks):
        e = np.cumprod(1.0 + r[idx])
        cagr = e[-1] ** ANN - 1.0
        dd = (e / np.maximum.accumulate(e) - 1.0).min()
        out[i] = cagr / abs(dd)
    return out


cb = boot_stats(R["base"][W])
for name in ("c0.75", "c1.00"):
    ca = boot_stats(R[name][W])
    dd = ca - cb
    cells[name]["p"] = round(float((dd <= 0).mean()), 4)
    cells[name]["boot"] = {"p05": round(float(np.percentile(dd, 5)), 3),
                           "median": round(float(np.median(dd)), 3),
                           "p95": round(float(np.percentile(dd, 95)), 3)}
    for lab, msk in (("h1", cal <= pd.Timestamp(HALF)), ("h2", cal > pd.Timestamp(HALF))):
        cells[name].setdefault("halves", {})[lab] = round(
            curve(R[name][W][msk], cal[msk])[2] - curve(R["base"][W][msk], cal[msk])[2], 4)

pri = cells["c0.75"]
crit = {
    "c1_dcalmar": pri["d_calmar"] >= 0.030,
    "c2_dmdd": pri["d_mdd"] >= 2.0,
    "c3_dcagr": pri["d_cagr"] >= -0.50,
    "c4_p": pri["p"] <= 0.10,
    "c5_halves": (pri["halves"]["h1"] > 0) and (pri["halves"]["h2"] > 0),
}
pri["criteria"] = crit
pri["pass"] = all(crit.values())

# ---------------- 진단 ----------------
def dd_win(r):
    e = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(e)
    i = int(np.argmin(e / peak - 1.0))
    j = int(np.argmax(e[:i + 1])) if i > 0 else 0
    return j, i, float(e[i] / peak[i] - 1.0) * 100.0


diag = {}
for name in ("base", "c0.75"):
    j, i, mdd = dd_win(R[name][W])
    diag[name] = {"peak": str(cal[j].date()), "trough": str(cal[i].date()), "mdd": round(mdd, 3)}
    # 손실이 얼마나 집중됐나: 창 안 최대 5거래일 누적손실
    seg = R[name][W][j:i + 1]
    cum5 = pd.Series(seg).rolling(5).apply(lambda x: np.prod(1.0 + x) - 1.0, raw=True)
    diag[name]["worst5"] = round(float(cum5.min()) * 100.0, 3)
    diag[name]["conc5"] = round(float(cum5.min()) * 100.0 / mdd, 3)
    # 다리 기여: 같은 창의 C0 몫과 T 몫
    mix_legs = 0.5 * g["rC"].reindex(CAL).fillna(0.0).to_numpy(float)
    kk = k_d.to_numpy(float)
    rt = base["rT"].reindex(CAL).fillna(0.0).to_numpy(float)
    tleg = 0.5 * (tbv + kk * (rt - tbv))
    diag[name]["c0_leg"] = round(float(np.prod(1.0 + mix_legs[W][j:i + 1]) - 1.0) * 100.0, 3)
    diag[name]["t_leg"] = round(float(np.prod(1.0 + tleg[W][j:i + 1]) - 1.0) * 100.0, 3)
    diag[name]["k_mean_win"] = round(float(kk[W][j:i + 1].mean()), 3)
    diag[name]["ws_max_win"] = round(float(ws_v[W][j:i + 1].max()), 3)
    diag[name]["stk_gross_postlev_max_win"] = round(float(LEV * ws_v[W][j:i + 1].max()), 3)

yrs = {}
for y in (2008, 2015, 2020, 2022):
    msk = np.array([d.year == y for d in cal])
    yrs[str(y)] = {nm: round(float(np.prod(1.0 + R[nm][W][msk]) - 1.0) * 100.0, 2) for nm in ("base", "c0.75", "c1.00")}

out = {
    "window": [LO, HI], "n_days": int(NN), "window_end": str(cal[-1].date()),
    "lev": LEV, "spread": SPREAD, "bps": BPS, "seed": SEED, "block": BLOCK, "B": B_BOOT,
    "base": cells["base"], "cells": {k_: v for k_, v in cells.items() if k_ != "base"},
    "diagnostics": diag, "years": yrs,
    "prereg_commit": "4b5bf93",
}
(HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
pd.DataFrame({"base": R["base"][W], "c0.75": R["c0.75"][W], "c1.00": R["c1.00"][W]},
             index=cal).to_csv(HERE / "daily.csv")
print(json.dumps({k_: out[k_] for k_ in ("base", "cells", "diagnostics", "years")}, ensure_ascii=False, indent=1))
