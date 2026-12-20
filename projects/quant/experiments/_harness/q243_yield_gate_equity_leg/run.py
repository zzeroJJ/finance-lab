#!/usr/bin/env python3
"""q243 — 금리 급등 게이트를 LB1A 주식 다리 축소·단기채 전환으로 적용하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q243_yield_gate_equity_leg.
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
RAW = REPO / "data/raw"
BOARD = REPO / "projects/quant/knowledge/board"
DGS2 = RAW / "dgs2_fred.csv"
DGS30 = RAW / "dgs30_fred.csv"
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.50, 1.00)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
WIN = 63
MINOBS = 252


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
    x = s - s.shift(WIN)
    mu = x.expanding(min_periods=MINOBS).mean()
    sd = x.expanding(min_periods=MINOBS).std(ddof=0)
    z = (x - mu) / sd.replace(0.0, np.nan)
    return z.dropna(), str(s.index.min().date()), str(s.index.max().date()), len(df)


def curve_signal():
    z2, s2, e2, n2 = read_rate(DGS2, "DGS2")
    z30, s30, e30, n30 = read_rate(DGS30, "DGS30")
    df = pd.DataFrame({"z2": z2, "z30": z30}).dropna()
    zbar = (df["z2"] + df["z30"]) / 2.0
    f = np.clip(zbar, 0.0, 2.0) / 2.0
    out = pd.DataFrame({"z2": df["z2"], "z30": df["z30"], "z": zbar, "f": f})
    meta = {
        "dgs2": {"start": s2, "end": e2, "rows": int(n2)},
        "dgs30": {"start": s30, "end": e30, "rows": int(n30)},
        "z_corr": round(float(df["z2"].corr(df["z30"])), 3),
    }
    return out, meta


def lb1a_weights(idx):
    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w["book"] == "LB1A"].copy()
    w["applies_from"] = pd.to_datetime(w["applies_from"] + "-01")
    w = w.sort_values("applies_from").drop_duplicates("applies_from", keep="last")
    w = w.set_index("applies_from")
    ws = w["SPX"].reindex(idx, method="ffill")
    return ws.astype(float), w


def main():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    rTB = pd.Series(np.asarray(A.R_TB, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    ws_s, wdf = lb1a_weights(idx)
    wS = ws_s.ffill().bfill().fillna(0.0).to_numpy(float)

    sig, meta = curve_signal()
    zs = sig["z"].reindex(idx).ffill(limit=5)
    fs = sig["f"].reindex(idx).ffill(limit=5)
    z = zs.to_numpy(float)
    f = np.nan_to_num(fs.to_numpy(float), nan=0.0)
    f_prev = np.concatenate([[0.0], f[:-1]])

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for k in KS:
        shift = k * f_prev * wS          # 줄인 주식 가중(그날 반영)
        r_var = r_lb1a - shift * (rS - rTB)
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1v = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2v = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1v[1] >= 0 and d1v[0] >= DCAGR_THR)
        ok2 = bool(d2v[1] >= 0 and d2v[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        dm = np.abs(np.diff(shift, prepend=0.0))
        cost = np.zeros_like(r_var)
        cost[1:] = dm[1:] * COST_BP / 1e4
        mc = metrics(r_var - cost)
        variants[f"k_{k:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1v[0], "dmdd": d1v[1], "ok": ok1},
            "h2": {"dcagr": d2v[0], "dmdd": d2v[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "shift_mean": round(float(shift.mean()), 4),
            "shift_max": round(float(shift.max()), 4),
            "turn_per_yr": round(float(dm.mean() * 252), 3),
            "pass": ok,
        }

    self_diff = float(np.max(np.abs((r_lb1a - 0.0 * (rS - rTB)) - r_lb1a)))

    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                      "f": round(float(f[j]), 3), "f_prev": round(float(f_prev[j]), 3),
                      "wS": round(float(wS[j]), 4),
                      "shift_k050": round(float(0.5 * f_prev[j] * wS[j]), 4)}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "asset": "(z_DGS2 + z_DGS30)/2, each DGS_t - DGS_{t-63} expanding z; apply to LB1A SPX leg",
            "window_days": WIN, "min_obs": MINOBS,
            "sources": meta,
            "signal_days": int(len(sig)),
            "f_mean": round(float(f.mean()), 3),
            "f_gt0_share": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "episodes": eps,
            "key_days": key,
        },
        "weights": {"rows": int(len(wdf)), "first": str(wdf.index.min().date()),
                    "last": str(wdf.index.max().date()),
                    "wS_first_window": round(float(wS[0]), 4),
                    "wS_last_window": round(float(wS[-1]), 4)},
        "variants": variants,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
