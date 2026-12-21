#!/usr/bin/env python3
"""q272 — 채택된 두 금리 급등 게이트(q241 금리 κ0.50 + q263 모기지 κ0.25)를 합성 f 하나로 EQ3T에 함께 적용하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q272_stacked_yield_mortgage_eq3t_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
DGS2 = RAW / "dgs2_fred.csv"
DGS30 = RAW / "dgs30_fred.csv"
MORT = RAW / "mortgage30us_fred_w.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
K_Y, K_M = 0.50, 0.25
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
WIN_Y, MINOBS_Y = 63, 252
WIN_W, MINOBS_W = 13, 156
FFILL_LIMIT = 5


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


def read_rate(path, col):
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    s = df.set_index("date")["value"].astype(float)
    x = s - s.shift(WIN_Y)
    mu = x.expanding(min_periods=MINOBS_Y).mean()
    sd = x.expanding(min_periods=MINOBS_Y).std(ddof=0)
    z = (x - mu) / sd.replace(0.0, np.nan)
    return z.dropna(), str(s.index.min().date()), str(s.index.max().date()), len(df)


def curve_signal_yield():
    z2, s2, e2, n2 = read_rate(DGS2, "DGS2")
    z30, s30, e30, n30 = read_rate(DGS30, "DGS30")
    df = pd.DataFrame({"z2": z2, "z30": z30}).dropna()
    zbar = (df["z2"] + df["z30"]) / 2.0
    f = np.clip(zbar, 0.0, 2.0) / 2.0
    out = pd.DataFrame({"z": zbar, "f": f})
    meta = {"dgs2": {"start": s2, "end": e2, "rows": int(n2)},
            "dgs30": {"start": s30, "end": e30, "rows": int(n30)},
            "z_corr": round(float(df["z2"].corr(df["z30"])), 3)}
    return out, meta


def curve_signal_mort():
    df = pd.read_csv(MORT)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df["MORTGAGE30US"], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    s = df.set_index("date")["value"].astype(float)
    x = s - s.shift(WIN_W)
    mu = x.expanding(min_periods=MINOBS_W).mean()
    sd = x.expanding(min_periods=MINOBS_W).std(ddof=0)
    z = (x - mu) / sd.replace(0.0, np.nan)
    f = np.clip(z, 0.0, 2.0) / 2.0
    out = pd.DataFrame({"z": z, "f": f}).dropna(subset=["z"])
    out.index = out.index + pd.Timedelta(days=1)
    meta = {"start": str(s.index.min().date()), "end": str(s.index.max().date()), "rows": int(len(df))}
    return out, meta


def main():
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_lb1a = eqd["EQ3T"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    sig_y, meta_y = curve_signal_yield()
    sig_m, meta_m = curve_signal_mort()
    fy = np.nan_to_num(sig_y["f"].reindex(idx).ffill(limit=FFILL_LIMIT).to_numpy(float), nan=0.0)
    fm = np.nan_to_num(sig_m["f"].reindex(idx).ffill(limit=FFILL_LIMIT).to_numpy(float), nan=0.0)
    f_comb = 1.0 - (1.0 - K_Y * fy) * (1.0 - K_M * fm)
    f_prev = np.concatenate([[0.0], f_comb[:-1]])

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    m_exp = 1.0 - f_prev
    r_var = r_lb1a * m_exp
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

    r_zero = r_lb1a * 1.0
    self_diff = float(np.max(np.abs(r_zero - r_lb1a)))

    on = f_comb > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"f_y": round(float(fy[j]), 3), "f_m": round(float(fm[j]), 3),
                      "f_comb": round(float(f_comb[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    variant = {
        "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
        "dcagr": dcagr, "dmdd": dmdd,
        "h1": {"dcagr": d1v[0], "dmdd": d1v[1], "ok": ok1},
        "h2": {"dcagr": d2v[0], "dmdd": d2v[1], "ok": ok2},
        "mdd_span": mdd_span(r_var, idx),
        "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
        "turn_per_yr": round(float(dm.mean() * 252), 2),
        "pass": ok,
    }

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_eq3t": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "definition": "f_comb = 1 - (1 - 0.50 f_y)(1 - 0.25 f_m), f_y q241, f_m q263, lag 1 day",
            "k_y": K_Y, "k_m": K_M,
            "yield": {"asset": "(z_DGS2 + z_DGS30)/2, each DGS_t - DGS_{t-63} expanding z", "window_days": WIN_Y, "min_obs": MINOBS_Y, **meta_y},
            "mort": {"asset": "MORTGAGE30US_t - MORTGAGE30US_{t-13w} expanding z, +1d index", "window_weeks": WIN_W, "min_obs": MINOBS_W, **meta_m},
            "ffill_limit": FFILL_LIMIT,
            "f_y_mean": round(float(fy.mean()), 3), "f_y_gt0_share": round(float((fy > 0).mean()), 3),
            "f_m_mean": round(float(fm.mean()), 3), "f_m_gt0_share": round(float((fm > 0).mean()), 3),
            "f_mean": round(float(f_comb.mean()), 3), "f_gt0_share": round(float((f_comb > 0).mean()), 3),
            "f_max": round(float(f_comb.max()), 3), "episodes": eps,
            "overlap_share": round(float(((fy > 0) & (fm > 0)).mean()), 3),
            "key_days": key,
        },
        "variant": variant,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(ok),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
