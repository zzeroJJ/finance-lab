#!/usr/bin/env python3
"""q216 — 주식·채권 60일 상관 양수일 때 장기채(IEF) 숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q216_sb_corr_bond_short.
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
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402
import equity_daily as E  # noqa: E402

RAW = REPO / "data/raw"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
HS = (0.10, 0.20)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
WIN = 60


def metrics(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def main():
    A.COST_BPS = 0.0
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    spx_px = pd.read_csv(RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"]
    ief_px = pd.read_csv(RAW / "ief_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"]
    spx_r = spx_px.pct_change()
    ief_r_full = ief_px.pct_change()
    both = spx_r.index.intersection(ief_r_full.index)
    rho_full = spx_r.reindex(both).rolling(WIN, min_periods=WIN).corr(ief_r_full.reindex(both))
    f_full = rho_full.clip(lower=0.0, upper=1.0)

    D = E.load_q54().daily_assets(S.tb_month())
    tb = pd.Series(np.asarray(D["tb"], float), index=pd.DatetimeIndex(D["tb"].index))

    r_tb = tb.reindex(idx).fillna(0.0).to_numpy(float)
    r_ief = ief_r_full.reindex(idx).fillna(0.0).to_numpy(float)
    f = f_full.reindex(idx).fillna(0.0).to_numpy(float)
    rho = rho_full.reindex(idx).to_numpy(float)
    f_prev = np.concatenate([[0.0], f[:-1]])
    sleeve = r_tb - r_ief

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    base_h1, base_h2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for h in HS:
        pos = h * f_prev
        r_var = r_lb1a + pos * sleeve
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1 = (round(v1[0] - base_h1[0], 2), round(v1[1] - base_h1[1], 2))
        d2 = (round(v2[0] - base_h2[0], 2), round(v2[1] - base_h2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        okh = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR and d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and okh)
        any_pass = any_pass or ok
        cost = np.zeros_like(r_var)
        dpos = np.abs(np.diff(pos, prepend=0.0))
        # 비용은 하루 뒤 거래일 수익에서 차감
        cost[1:] = dpos[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"h_{h:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "pass": ok,
        }

    # 자기검정: f≡0 -> h=0.20 판이 LB1A와 같은가; 그리고 h=0
    h0 = HS[-1]
    r_zero_f = r_lb1a + h0 * 0.0 * sleeve
    self_diff = float(np.max(np.abs(r_zero_f - r_lb1a)))

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
        "signal": {"win": WIN, "f_mean": round(float(f.mean()), 3),
                   "f_gt0_share": round(float((f > 0).mean()), 3),
                   "f_max": round(float(f.max()), 3),
                   "rho_mean": round(float(np.nanmean(rho)), 3),
                   "rho_pos_share": round(float(np.nanmean(rho > 0)), 3),
                   "rho_min": round(float(np.nanmin(rho)), 3),
                   "rho_max": round(float(np.nanmax(rho)), 3)},
        "sleeve_unit": {"cagr": round(metrics(sleeve)[0], 2), "mdd": round(metrics(sleeve)[1], 2),
                        "vol": round(float(np.std(sleeve) * np.sqrt(252) * 100), 2)},
        "variants": variants,
        "selftest_f0_maxdiff": self_diff,
        "pass": bool(any_pass),
        "verdict": "채택" if any_pass else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
