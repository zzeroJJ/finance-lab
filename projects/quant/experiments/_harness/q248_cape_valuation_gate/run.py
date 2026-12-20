#!/usr/bin/env python3
"""q248 — Shiller CAPE 밸류에이션 확장창 z 게이트가 LB1A의 CAGR·MDD를 나아지게 하는가.

사전등록: projects/quant/prereg.md §q248_cape_valuation_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
CAPE = REPO / "data/raw/shiller_ie_data_monthly.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
MINMON = 120
LAG_M = 2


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


def cape_signal():
    df = pd.read_csv(CAPE)
    df = df[["month", "cape"]].copy()
    df["month"] = pd.to_datetime(df["month"], format="%Y-%m")
    df["cape"] = pd.to_numeric(df["cape"], errors="coerce")
    df = df.dropna(subset=["cape"]).sort_values("month")
    x = np.log(df["cape"].astype(float))
    mu = x.expanding(min_periods=MINMON).mean()
    sd = x.expanding(min_periods=MINMON).std(ddof=0)
    z = (x - mu) / sd.replace(0.0, np.nan)
    out = pd.DataFrame({"month": df["month"].to_numpy(), "cape": df["cape"].to_numpy(),
                        "x": x.to_numpy(), "z": z.to_numpy()})
    out = out.dropna(subset=["z"])
    out["f"] = np.clip(out["z"], 0.0, 2.0) / 2.0
    # 관측월 m -> 적용 시작 m+2개월 1일
    out["avail"] = out["month"] + pd.DateOffset(months=LAG_M)
    meta = {"start": str(df["month"].min().date()), "end": str(df["month"].max().date()),
            "rows": int(len(df)), "signal_months": int(len(out))}
    return out, meta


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

    sig, meta = cape_signal()
    sv = sig.set_index("avail").sort_index()
    fser = sv["f"].reindex(idx, method="ffill")
    zser = sv["z"].reindex(idx, method="ffill")
    f = np.nan_to_num(fser.to_numpy(float), nan=0.0)
    z = zser.to_numpy(float)
    f_prev = np.concatenate([[0.0], f[:-1]])

    # 월별 진단
    f_day_df = pd.DataFrame({"f": f}, index=idx)
    f_m = f_day_df["f"].resample("ME").last().dropna()
    d_fm = f_m.diff().fillna(f_m)
    eps = int((d_fm > 0).sum())

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_eq[i1]), metrics(r_eq[i2])

    variants = {}
    any_pass = False
    for k in KS:
        m_exp = 1.0 - k * f_prev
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
        variants[f"k_{k:.2f}"] = {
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

    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                      "f": round(float(f[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_eq, idx)},
        "signal": {
            "asset": "Shiller CAPE monthly ln, expanding z (min 120m, ddof=0), f=clip(z,0,2)/2, applied from m+2 month start",
            "min_months": MINMON, "lag_months": LAG_M,
            "sources": meta,
            "cape_last": {"month": str(sig["month"].iloc[-1].date()), "cape": round(float(sig["cape"].iloc[-1]), 2),
                          "z": round(float(sig["z"].iloc[-1]), 3), "f": round(float(sig["f"].iloc[-1]), 3)},
            "z_mean": round(float(sig["z"].mean()), 3),
            "z_min": round(float(sig["z"].min()), 3),
            "z_max": round(float(sig["z"].max()), 3),
            "f_mean_daily": round(float(f.mean()), 3),
            "f_gt0_share_daily": round(float((f > 0).mean()), 3),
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
