#!/usr/bin/env python3
"""q246 — CPI 12개월 상승률의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q246_cpi_surprise_gate.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
from asof_vintages import Levels, load_vintages  # noqa: E402

RAW = REPO / "data/raw"
CPI = RAW / "cpiaucsl_alfred_vintages_20261115.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
MINOBS = 60
YOY_LAG = 12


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


def cpi_signal():
    d = load_vintages(CPI)
    lv = Levels(d)
    cols = lv.cols  # unique realtime_start dates (releases)
    cache = {}
    for c in cols:
        s = lv.at(pd.Timestamp(c))
        if s.empty:
            cache[pd.Timestamp(c)] = (np.nan, None, np.nan)
            continue
        x = 100.0 * (np.log(s) - np.log(s.shift(YOY_LAG))).dropna()
        if len(x) < MINOBS:
            cache[pd.Timestamp(c)] = (np.nan, str(s.index.max().date()), np.nan)
            continue
        mu = x.expanding(min_periods=MINOBS).mean().iloc[-1]
        sd = x.expanding(min_periods=MINOBS).std(ddof=0).iloc[-1]
        xl = float(x.iloc[-1])
        z = (xl - mu) / sd if sd and sd > 0 else np.nan
        cache[pd.Timestamp(c)] = (float(z), str(s.index.max().date()), xl)
    meta = {
        "rows": int(len(d)),
        "realtime_start": str(d["realtime_start"].min().date()),
        "realtime_end": str(d["realtime_start"].max().date()),
        "obs_start": str(d["observation_date"].min().date()),
        "obs_end": str(d["observation_date"].max().date()),
        "vintages": int(len(cols)),
    }
    return cols, cache, meta


def main():
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_eq = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_eq)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    cols, cache, meta = cpi_signal()
    cidx = pd.DatetimeIndex(cols)
    # for each trading day, latest release <= day
    pos = np.searchsorted(cidx.values, idx.values, side="right") - 1
    z = np.full(len(idx), np.nan)
    f = np.zeros(len(idx))
    obs_last = []
    rel_used = []
    for k, p in enumerate(pos):
        if p < 0:
            obs_last.append(None)
            rel_used.append(None)
            continue
        zz, ob, xl = cache[pd.Timestamp(cidx[p])]
        rel_used.append(str(cidx[p].date()))
        obs_last.append(ob)
        if np.isnan(zz):
            continue
        z[k] = zz
        f[k] = min(max(zz, 0.0), 2.0) / 2.0
    f_prev = np.concatenate([[0.0], f[:-1]])

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_eq[i1]), metrics(r_eq[i2])

    variants = {}
    any_pass = False
    for kk in KS:
        m_exp = 1.0 - kk * f_prev
        r_var = r_eq * m_exp
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1v = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2v = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1v[1] >= 0 and d1v[0] >= DCAGR_THR)
        ok2 = bool(d2v[1] >= 0 and d2v[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        dm = np.abs(np.diff(m_exp, prepend=m_exp[0]))
        cost = np.zeros_like(r_var)
        cost[1:] = dm[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"k_{kk:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1v[0], "dmdd": d1v[1], "ok": ok1},
            "h2": {"dcagr": d2v[0], "dmdd": d2v[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(dm.mean() * 252), 2),
            "pass": ok,
        }

    r_zero = r_eq * (1.0 - KS[-1] * 0.0)
    self_diff = float(np.max(np.abs(r_zero - r_eq)))

    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for dstr in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(dstr)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[dstr] = {"z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                         "f": round(float(f[j]), 3),
                         "f_prev": round(float(f_prev[j]), 3),
                         "cpi_obs": obs_last[j], "release": rel_used[j]}
    f_nz = f[~np.isnan(z)]
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_LB1A": {"cagr": round(base[0], 2), "mdd": round(base[1], 2),
                      "calmar": round(base[2], 3), "mdd_span": mdd_span(r_eq, idx)},
        "signal": {
            "asset": "CPIAUCSL YoY 12m (as-of ALFRED vintage), expanding z (min 60m, ddof=0), f=clip(z,0,2)/2",
            "min_obs": MINOBS, "sources": meta,
            "z_mean": round(float(np.nanmean(z)), 3),
            "z_min": round(float(np.nanmin(z)), 3),
            "z_max": round(float(np.nanmax(z)), 3),
            "f_mean": round(float(f.mean()), 3),
            "f_gt0_share": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "episodes": eps,
            "key_days": key,
        },
        "variants": variants,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
