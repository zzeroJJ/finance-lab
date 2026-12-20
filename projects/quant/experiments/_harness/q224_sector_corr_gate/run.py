#!/usr/bin/env python3
"""q224 — 9개 SPDR 섹터 60거래일 평균 쌍별 상관의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q224_sector_corr_gate.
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
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
LOOK = 60
MINOBS = 252
SEC = REPO / "data/raw/sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def metrics(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    dd = eq / np.maximum.accumulate(eq) - 1.0
    mdd = float(dd.min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def mdd_span(r, idx):
    eq = np.cumprod(1.0 + r)
    dd = eq / np.maximum.accumulate(eq) - 1.0
    j = int(np.argmin(dd))
    i = int(np.argmax(eq[: j + 1]))
    return str(idx[i].date()), str(idx[j].date())


def corr_signal():
    cal = pd.DatetimeIndex(A.CAL)
    rets = {}
    last_date = None
    for c in SECTORS:
        px = pd.read_csv(SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = pd.to_numeric(px, errors="coerce").reindex(cal).ffill()
        rets[c] = np.log(px).diff()
        if last_date is None or px.dropna().index.max() < last_date:
            last_date = px.dropna().index.max()
    R = pd.DataFrame(rets)
    cols = SECTORS
    pairs = [(a, b) for i, a in enumerate(cols) for b in cols[i + 1:]]
    cors = [R[a].rolling(LOOK, min_periods=LOOK).corr(R[b]) for a, b in pairs]
    rho = pd.concat(cors, axis=1).mean(axis=1)
    mu = rho.expanding(min_periods=MINOBS).mean()
    sd = rho.expanding(min_periods=MINOBS).std()
    z = (rho - mu) / sd
    return rho, z, last_date


def main():
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx_all = pd.DatetimeIndex(eqd.index)
    idx = idx_all[(idx_all >= LO) & (idx_all <= HI)]
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    rho_all, z_all, sec_last = corr_signal()
    f_all = (np.clip(z_all, 0.0, 2.0) / 2.0).dropna()
    last_date = f_all.index.max()

    rho = rho_all.reindex(idx, method="ffill").to_numpy(float)
    z = z_all.reindex(idx, method="ffill").to_numpy(float)
    f = f_all.reindex(idx, method="ffill").fillna(0.0).to_numpy(float)
    f_prev = np.concatenate([[0.0], f[:-1]])

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for k in KS:
        m_exp = 1.0 - k * f_prev
        r_var = r_lb1a * m_exp
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1 = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2 = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)
        ok2 = bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        dm = np.abs(np.diff(m_exp, prepend=m_exp[0]))
        cost = np.zeros_like(r_var)
        cost[1:] = dm[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"k_{k:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dm.mean() * 252), 2),
            "pass": ok,
        }

    r_zero = r_lb1a * (1.0 - KS[-1] * 0.0)
    self_diff = float(np.max(np.abs(r_zero - r_lb1a)))

    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"rho": None if np.isnan(rho[j]) else round(float(rho[j]), 3),
                      "z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                      "f": round(float(f[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "asset": "9 SPDR sector 60d mean pairwise corr", "look": LOOK, "min_obs": MINOBS,
            "sector_data_end": str(sec_last.date()), "signal_last": str(last_date.date()),
            "rho_mean": round(float(np.nanmean(rho)), 3),
            "rho_min": round(float(np.nanmin(rho)), 3),
            "rho_max": round(float(np.nanmax(rho)), 3),
            "z_mean": round(float(np.nanmean(z)), 3),
            "z_min": round(float(np.nanmin(z)), 3),
            "z_max": round(float(np.nanmax(z)), 3),
            "f_mean": round(float(f.mean()), 3),
            "f_gt0_share": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "episodes": eps,
            "key_dates": key,
        },
        "variants": variants,
        "any_pass": bool(any_pass),
        "selftest_f0_maxdiff": self_diff,
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
