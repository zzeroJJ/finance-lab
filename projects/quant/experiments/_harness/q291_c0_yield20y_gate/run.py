#!/usr/bin/env python3
"""q291 — 채택된 20년물 금리 급등 게이트(q285)를 C0 책에 적용하면 C0의 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q291_c0_yield20y_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
DGS20 = RAW / "dgs20_fred_20261221.csv"
MORT = RAW / "mortgage30us_fred_w.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
WIN = 63
MINOBS = 252
WIN_W, MINOBS_W = 13, 52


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
    z1, s1, e1, n1 = read_rate(DGS20, "DGS20")
    f = np.clip(z1, 0.0, 2.0) / 2.0
    out = pd.DataFrame({"z": z1, "f": f})
    meta = {"dgs20": {"start": s1, "end": e1, "rows": int(n1)}}
    return out, meta


def _z_series(path, col):
    df = pd.read_csv(path)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df[col], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    s = df.set_index("date")["value"].astype(float)
    x = s - s.shift(WIN)
    mu = x.expanding(min_periods=MINOBS).mean()
    sd = x.expanding(min_periods=MINOBS).std(ddof=0)
    return ((x - mu) / sd.replace(0.0, np.nan)).dropna()


def overlap_with_adopted(idx, f_prev):
    z1 = _z_series(RAW / "dgs1_fred_20261220.csv", "DGS1")
    z2 = _z_series(RAW / "dgs2_fred.csv", "DGS2")
    z30 = _z_series(RAW / "dgs30_fred.csv", "DGS30")
    df = pd.read_csv(MORT)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df["MORTGAGE30US"], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    sm = df.set_index("date")["value"].astype(float)
    xm = sm - sm.shift(WIN_W)
    zm = (xm - xm.expanding(min_periods=MINOBS_W).mean()) / xm.expanding(min_periods=MINOBS_W).std(ddof=0).replace(0.0, np.nan)
    zm = zm.dropna()
    zm.index = zm.index + pd.Timedelta(days=1)
    out = {}
    for name, zz in (("q290_dgs1", z1), ("q247_avg_dgs2_dgs30", (z2 + z30).dropna() / 2.0),
                     ("q237_dgs2", z2), ("q275_mortgage", zm)):
        ff = np.clip(zz, 0.0, 2.0) / 2.0
        fp = ff.reindex(idx).ffill(limit=5)
        fp = np.nan_to_num(fp.to_numpy(float), nan=0.0)
        fp_prev = np.concatenate([[0.0], fp[:-1]])
        m = (fp_prev > 0) | (f_prev > 0)
        out[name] = {
            "f_prev_corr": round(float(np.corrcoef(fp_prev, f_prev)[0, 1]), 3),
            "both_on_share": round(float(np.mean((fp_prev > 0) & (f_prev > 0))), 3),
            "either_on_share": round(float(np.mean(m)), 3),
        }
    return out


def main():
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    r_c0 = eqd["C0"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    base = metrics(r_c0)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    sig, meta = curve_signal()
    zs = sig["z"].reindex(idx).ffill(limit=5)
    fs = sig["f"].reindex(idx).ffill(limit=5)
    z = zs.to_numpy(float)
    f = np.nan_to_num(fs.to_numpy(float), nan=0.0)
    f_prev = np.concatenate([[0.0], f[:-1]])

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_c0[i1]), metrics(r_c0[i2])

    variants = {}
    any_pass = False
    for k in KS:
        m_exp = 1.0 - k * f_prev
        r_var = r_c0 * m_exp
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

    r_zero = r_c0 * (1.0 - KS[-1] * 0.0)
    self_diff = float(np.max(np.abs(r_zero - r_c0)))

    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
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
        "base_c0": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                    "mdd_span": mdd_span(r_c0, idx)},
        "signal": {
            "asset": "DGS20_t - DGS20_{t-63} expanding z",
            "window_days": WIN, "min_obs": MINOBS,
            "sources": meta,
            "signal_days": int(len(sig)),
            "z_mean": round(float(sig["z"].mean()), 3),
            "z_min": round(float(sig["z"].min()), 3),
            "z_max": round(float(sig["z"].max()), 3),
            "f_mean_daily": round(float(sig["f"].mean()), 3),
            "f_gt0_share_daily": round(float((sig["f"] > 0).mean()), 3),
            "f_mean": round(float(f.mean()), 3),
            "f_gt0_share": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "episodes": eps,
            "key_days": key,
        },
        "overlap_with_adopted": overlap_with_adopted(idx, f_prev),
        "variants": variants,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
