#!/usr/bin/env python3
"""q293 — 하루 앞섬 고친 보드 LB1A 기준에서 금리 급등 게이트 19칸을 다시 재고 순위를 낸다.

사전등록: projects/quant/prereg.md §q293_rate_gates_onfix.
"""
from __future__ import annotations

import io
import json
import subprocess
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
BOARD = REPO / "projects/quant/knowledge/board"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
WIN, MINOBS, FFILL_LIMIT = 63, 252, 5
WIN_W, MINOBS_W = 13, 156
OLD_COMMIT = "15648226"

FILES = {"DGS1": ("dgs1_fred_20261220.csv", "DGS1"),
         "DGS2": ("dgs2_fred.csv", "DGS2"),
         "DGS5": ("dgs5_fred_20261221.csv", "DGS5"),
         "DGS7": ("dgs7_fred_20261221.csv", "DGS7"),
         "DGS10": ("DGS10.csv", "DGS10"),
         "DGS20": ("dgs20_fred_20261221.csv", "DGS20"),
         "DGS30": ("dgs30_fred.csv", "DGS30")}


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


def z_daily(fn, col):
    df = pd.read_csv(RAW / fn)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    s = df.set_index("date")["value"].astype(float)
    x = s - s.shift(WIN)
    mu = x.expanding(min_periods=MINOBS).mean()
    sd = x.expanding(min_periods=MINOBS).std(ddof=0)
    return ((x - mu) / sd.replace(0.0, np.nan)).dropna()


def z_mort():
    df = pd.read_csv(RAW / "mortgage30us_fred_w.csv")
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df["MORTGAGE30US"], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    s = df.set_index("date")["value"].astype(float)
    x = s - s.shift(WIN_W)
    mu = x.expanding(min_periods=MINOBS_W).mean()
    sd = x.expanding(min_periods=MINOBS_W).std(ddof=0)
    z = ((x - mu) / sd.replace(0.0, np.nan)).dropna()
    z.index = z.index + pd.Timedelta(days=1)
    return z


def f_series(z, idx):
    f = np.clip(z.reindex(idx).ffill(limit=FFILL_LIMIT).to_numpy(float), 0.0, 2.0) / 2.0
    return np.nan_to_num(f, nan=0.0)


def evaluate(r_base, idx, f, kappa):
    base = metrics(r_base)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_base[i1]), metrics(r_base[i2])
    f_prev = np.concatenate([[0.0], f[:-1]])
    m_exp = 1.0 - kappa * f_prev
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
        "mdd_span": mdd_span(r_var, idx),
        "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
        "turn_per_yr": round(float(dm.mean() * 252), 2),
        "pass": ok,
    }


def main():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_new = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)

    old_txt = subprocess.run(
        ["git", "-C", str(REPO), "show", f"{OLD_COMMIT}:projects/quant/knowledge/board/equity_daily.csv"],
        check=True, capture_output=True, text=True).stdout
    eqo = pd.read_csv(io.StringIO(old_txt), parse_dates=["date"]).set_index("date")
    r_old = eqo["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)

    z = {k: z_daily(*v) for k, v in FILES.items()}
    zm = z_mort()

    raws = {}
    for k in FILES:
        raws[k] = f_series(z[k], idx)
    zbar = ((z["DGS2"] + z["DGS30"]).dropna() / 2.0)
    fy = f_series(zbar, idx)
    fm = f_series(zm, idx)
    raws["AVG2_30"] = fy
    raws["STACK"] = 1.0 - (1.0 - 0.50 * fy) * (1.0 - 0.25 * fm)

    cells = []
    for k in ("DGS1", "DGS2", "DGS5", "DGS7", "DGS10", "DGS20", "DGS30", "AVG2_30"):
        for kap in (0.25, 0.50):
            cells.append((f"{k}_k{kap:.2f}", raws[k], kap))
    cells += [("MORT_k0.25", fm, 0.25), ("MORT_k0.50", fm, 0.50), ("STACK", raws["STACK"], 1.0)]

    out = {}
    for nm, f, kap in cells:
        out[nm] = {"new": evaluate(r_new, idx, f, kap), "old": evaluate(r_old, idx, f, kap)}

    ranking = sorted(
        [(nm, v["new"]) for nm, v in out.items() if v["new"]["pass"]],
        key=lambda kv: (-kv[1]["calmar"], -kv[1]["mdd"]))
    allrank = sorted([(nm, v["new"]) for nm, v in out.items()],
                     key=lambda kv: (-kv[1]["calmar"], -kv[1]["mdd"]))
    res = {
        "window": [LO, HI], "days": int(len(idx)),
        "base_new": {"cagr": round(metrics(r_new)[0], 2), "mdd": round(metrics(r_new)[1], 2),
                     "calmar": round(metrics(r_new)[2], 3), "mdd_span": mdd_span(r_new, idx)},
        "base_old": {"cagr": round(metrics(r_old)[0], 2), "mdd": round(metrics(r_old)[1], 2),
                     "calmar": round(metrics(r_old)[2], 3)},
        "cells": out,
        "ranking_pass_new": [nm for nm, _ in ranking],
        "ranking_all_new": [nm for nm, _ in allrank],
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
    }
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    print("base new", res["base_new"], "old", res["base_old"])
    print("pass", len(ranking), "of", len(out))
    for nm, v in allrank:
        print("%-13s %s %6.2f %7.2f %5.3f  dCAGR %+5.2f dMDD %+5.2f  H1 %s H2 %s 5bp %.2f/%.2f %s" % (
            nm, "PASS" if v["pass"] else "fail", v["cagr"], v["mdd"], v["calmar"], v["dcagr"], v["dmdd"],
            ("%.2f/%.2f" % (v["h1"]["dcagr"], v["h1"]["dmdd"])),
            ("%.2f/%.2f" % (v["h2"]["dcagr"], v["h2"]["dmdd"])),
            v["cost5bp"]["cagr"], v["cost5bp"]["mdd"], v["mdd_span"]))


if __name__ == "__main__":
    main()
