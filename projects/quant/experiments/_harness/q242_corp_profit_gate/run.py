#!/usr/bin/env python3
"""q242 — 기업이익(CPROFIT) 4분기 로그 변화 확장창 z가 음일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q242_corp_profit_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
CPROFIT = RAW / "cprofit_fred_q.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
MINOBS = 20
AVAIL_DAYS = 180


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


def profit_signal():
    df = pd.read_csv(CPROFIT)
    df["date"] = pd.to_datetime(df["observation_date"])
    df["value"] = pd.to_numeric(df["CPROFIT"], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date").reset_index(drop=True)
    # 4-quarter log change: shift by 4 rows (quarterly grid, contiguous)
    x = 100.0 * np.log(df["value"] / df["value"].shift(4))
    mu = x.expanding(min_periods=MINOBS).mean()
    sd = x.expanding(min_periods=MINOBS).std(ddof=0)
    z = (x - mu) / sd.replace(0.0, np.nan)
    df["x"] = x
    df["z"] = z
    df["f"] = np.clip(-z, 0.0, 2.0) / 2.0
    df["avail"] = df["date"] + pd.Timedelta(days=AVAIL_DAYS)
    sig = df.dropna(subset=["z"]).reset_index(drop=True)
    meta = {
        "rows": int(len(df)), "start": str(df["date"].min().date()), "end": str(df["date"].max().date()),
        "signal_rows": int(len(sig)),
        "quarters": {str(r.date.date()): {"x": round(float(r.x), 3), "z": round(float(r.z), 3),
                                          "f": round(float(r.f), 3), "avail": str(r.avail.date())}
                     for r in sig.itertuples()},
    }
    return sig[["avail", "x", "z", "f"]], meta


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

    sig, meta = profit_signal()
    daily = pd.DataFrame({"date": idx})
    merged = pd.merge_asof(daily.sort_values("date"), sig.sort_values("avail"),
                           left_on="date", right_on="avail", direction="backward")
    f = np.nan_to_num(merged["f"].to_numpy(float), nan=0.0)
    z = merged["z"].to_numpy(float)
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

    self_diff = float(np.max(np.abs(r_lb1a * (1.0 - 0.0) - r_lb1a)))

    key = {}
    for d in ("2008-10-15", "2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                      "f": round(float(f[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    sig_dates = sig["avail"].to_numpy()
    on_days = f > 0
    # episodes on the quarterly signal grid
    rem = merged.dropna(subset=["z"]).drop_duplicates("avail")
    onq = rem["f"] > 0
    epsq = int(np.sum(onq & ~onq.shift(1, fill_value=False)))

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "asset": "CPROFIT 4-quarter log change (%), expanding z min 20 q, f=clip(-z,0,2)/2, avail = obs date + 180d",
            "min_obs": MINOBS, "avail_days": AVAIL_DAYS,
            "source": {k: meta[k] for k in ("rows", "start", "end", "signal_rows")},
            "signal_days": int(on_days.sum()),
            "f_mean": round(float(f.mean()), 3),
            "f_gt0_share": round(float((f > 0).mean()), 3),
            "f_max": round(float(f.max()), 3),
            "episodes_q": epsq,
            "key_days": key,
            "quarterly": meta["quarters"],
        },
        "variants": variants,
        "self_test_max_diff": self_diff,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    slim = {k: v for k, v in out.items() if k not in ("signal",)}
    slim["signal"] = {k: v for k, v in out["signal"].items() if k != "quarterly"}
    print(json.dumps(slim, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
