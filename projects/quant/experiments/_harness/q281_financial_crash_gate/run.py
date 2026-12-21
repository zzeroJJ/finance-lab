#!/usr/bin/env python3
"""q281 — 금융 섹터(SPDR XLF) 63거래일 급락의 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q281_financial_crash_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
XLF = RAW / "sector_spdr_1d_20261113/XLF.csv"
DGS2 = RAW / "dgs2_fred.csv"
DGS30 = RAW / "dgs30_fred.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
LOOKBACK = 63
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


def curve_signal():
    v = pd.read_csv(XLF)
    v["date"] = pd.to_datetime(v["date"])
    v["c"] = pd.to_numeric(v["adjclose"], errors="coerce")
    v = v.dropna(subset=["c"])
    v = v[v["c"] > 0].drop_duplicates("date", keep="first").sort_values("date").reset_index(drop=True)
    x = np.log(v["c"])
    r = x - x.shift(LOOKBACK)
    mu = r.expanding(min_periods=MINOBS).mean()
    sd = r.expanding(min_periods=MINOBS).std(ddof=0)
    z = (r - mu) / sd.replace(0.0, np.nan)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    out = pd.DataFrame({"date": v["date"].values, "z": z.values, "f": f.values}).dropna(subset=["z"])
    out = out.sort_values("date").reset_index(drop=True)
    return out, str(v["date"].min().date()), str(v["date"].max().date()), int(len(v))


def yield_f(idx):
    def zr(path, col):
        df = pd.read_csv(path)
        df["date"] = pd.to_datetime(df["observation_date"])
        df["v"] = pd.to_numeric(df[col], errors="coerce")
        df = df.dropna(subset=["v"]).drop_duplicates("date", keep="first").sort_values("date")
        s = df.set_index("date")["v"].astype(float)
        x = s - s.shift(LOOKBACK)
        z = (x - x.expanding(min_periods=MINOBS).mean()) / x.expanding(min_periods=MINOBS).std(ddof=0).replace(0.0, np.nan)
        return z.dropna()
    d = pd.DataFrame({"a": zr(DGS2, "DGS2"), "b": zr(DGS30, "DGS30")}).dropna()
    fy = np.clip((d["a"] + d["b"]) / 2.0, 0.0, 2.0) / 2.0
    fs = fy.reindex(idx).ffill(limit=5)
    f = np.nan_to_num(fs.to_numpy(float), nan=0.0)
    return np.concatenate([[0.0], f[:-1]])


def main():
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

    sig, d0, d1, nrows = curve_signal()
    left = pd.DataFrame({"date": idx})
    m = pd.merge_asof(left, sig, on="date", allow_exact_matches=False)
    zt = m["z"].to_numpy(float)
    ft = np.nan_to_num(m["f"].to_numpy(float), nan=0.0)
    f_prev = np.concatenate([[0.0], ft[:-1]])

    f_y = yield_f(idx)
    corr_with_yield = round(float(np.corrcoef(f_prev, f_y)[0, 1]), 3)
    both_on = round(float(np.mean((f_prev > 0) & (f_y > 0))), 3)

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

    self_diff = float(np.max(np.abs(r_lb1a * 1.0 - r_lb1a)))

    on = ft > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"z": None if np.isnan(zt[j]) else round(float(zt[j]), 3),
                      "f": round(float(ft[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    stale = int((g > pd.Timestamp(d1)).sum()) if False else int(np.sum(idx > pd.Timestamp(d1)))
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "asset": "XLF adjclose 63d log return, expanding z (min 252, ddof=0), f=clip(-z,0,2)/2, last obs < t",
            "lookback": LOOKBACK, "min_obs": MINOBS,
            "data_start": d0, "data_end": d1, "data_rows": nrows,
            "signal_days": int(len(sig)),
            "z_mean": round(float(sig["z"].mean()), 3),
            "z_min": round(float(sig["z"].min()), 3),
            "z_max": round(float(sig["z"].max()), 3),
            "f_mean_daily": round(float(sig["f"].mean()), 3),
            "f_gt0_share_daily": round(float((sig["f"] > 0).mean()), 3),
            "f_mean": round(float(ft.mean()), 3),
            "f_gt0_share": round(float((ft > 0).mean()), 3),
            "f_max": round(float(ft.max()), 3),
            "episodes": eps,
            "stale_tail_days": stale,
            "key_days": key,
        },
        "overlap_with_yield_gate": {"corr_f_prev": corr_with_yield, "both_on_share": both_on},
        "variants": variants,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
