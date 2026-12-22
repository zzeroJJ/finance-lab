#!/usr/bin/env python3
"""q295~q314 공통 엔진 — 보드 LB1G 기준 게이트·스케일 평가 (2026-12-22)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAW = REPO / "data/raw"
BOARD = REPO / "projects/quant/knowledge/board"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
KS = (0.25, 0.50)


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


def zexp(s, min_obs):
    mu = s.expanding(min_periods=min_obs).mean()
    sd = s.expanding(min_periods=min_obs).std(ddof=0)
    return (s - mu) / sd.replace(0.0, np.nan)


def to_board(fs, idx, limit=5):
    f = fs.reindex(idx).ffill(limit=limit)
    return np.nan_to_num(f.to_numpy(float), nan=0.0)


def base_series():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r = eqd["LB1G"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    return idx, r


def board():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r = eqd["LB1G"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    stats = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1G"):
        m = metrics(eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float))
        stats[c] = [round(m[0], 2), round(m[1], 2)]
    return idx, r, stats


def evaluate(r_base, idx, m_exp, bh):
    base = metrics(r_base)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = bh
    r_var = r_base * m_exp
    v = metrics(r_var)
    v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
    d1v = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
    d2v = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
    dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
    ok1 = bool(d1v[1] >= 0 and d1v[0] >= DCAGR_THR)
    ok2 = bool(d2v[1] >= 0 and d2v[0] >= DCAGR_THR)
    ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
    dm = np.abs(np.diff(m_exp, prepend=m_exp[0]))
    cost = np.zeros_like(r_var)
    cost[1:] = dm[:-1] * COST_BP / 1e4
    mc = metrics(r_var - cost)
    return {
        "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
        "dcagr": dcagr, "dmdd": dmdd,
        "h1": {"cagr": round(v1[0], 2), "mdd": round(v1[1], 2), "dcagr": d1v[0], "dmdd": d1v[1], "ok": ok1},
        "h2": {"cagr": round(v2[0], 2), "mdd": round(v2[1], 2), "dcagr": d2v[0], "dmdd": d2v[1], "ok": ok2},
        "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
        "turn_per_yr": round(float(dm.mean() * 252), 2),
        "mdd_span": mdd_span(r_var, idx),
        "pass": ok,
    }


def _pack(r_base, idx, cells):
    base = metrics(r_base)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh = (metrics(r_base[i1]), metrics(r_base[i2]))
    variants = {}
    any_pass = False
    for nm, m_exp in cells.items():
        v = evaluate(r_base, idx, m_exp, bh)
        variants[nm] = v
        any_pass = any_pass or v["pass"]
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "base_lb1g": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_base, idx)},
        "variants": variants, "any_pass": bool(any_pass),
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
    }
    return out


def run_gate(here, f, meta, data, ks=KS, lag=True):
    idx, r_base, stats = board()
    f = np.nan_to_num(np.asarray(f, float), nan=0.0)
    assert len(f) == len(idx), (len(f), len(idx))
    fp = np.concatenate([[0.0], f[:-1]]) if lag else f
    fpos = f > 0
    episodes = int(np.sum(fpos & ~np.concatenate([[False], fpos[:-1]])))
    cells = {"k_%.2f" % k: 1.0 - k * fp for k in ks}
    out = _pack(r_base, idx, cells)
    out["board"] = stats
    out["data"] = data
    out["signal"] = dict(meta)
    out["signal"].update({
        "f_mean_daily": round(float(f.mean()), 3),
        "f_gt0_share_daily": round(float(fpos.mean()), 3),
        "episodes": episodes,
        "lag": 1 if lag else 0,
    })
    (here / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"base": out["base_lb1g"], "variants": {k: (v["cagr"], v["mdd"], v["dcagr"], v["dmdd"], v["pass"]) for k, v in out["variants"].items()}, "signal": out["signal"]}, ensure_ascii=False))


def run_scale(here, cells, meta, data):
    idx, r_base, stats = board()
    out = _pack(r_base, idx, cells)
    out["board"] = stats
    out["data"] = data
    out["signal"] = dict(meta)
    (here / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({"base": out["base_lb1g"], "variants": {k: (v["cagr"], v["mdd"], v["dcagr"], v["dmdd"], v["pass"]) for k, v in out["variants"].items()}}, ensure_ascii=False))
