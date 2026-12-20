#!/usr/bin/env python3
"""q252 — 미국 민간신용/GDP 갭(BIS, 한쪽 HP) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q252_bis_credit_gap_gate.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
RAW = REPO / "data/raw"
BIS = RAW / "bis_credit_gdp_us_q.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
HP_LAM = 400000.0
MIN_HP_Q = 12
MIN_Z_Q = 20
LAG_Q = 2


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


def hp_trend(y):
    n = len(y)
    if n < 3:
        return y.copy()
    D = np.zeros((n - 2, n))
    for i in range(n - 2):
        D[i, i] = 1.0
        D[i, i + 1] = -2.0
        D[i, i + 2] = 1.0
    A = np.eye(n) + HP_LAM * (D.T @ D)
    return np.linalg.solve(A, y)


def curve_signal():
    df = pd.read_csv(BIS)
    df["date"] = pd.to_datetime(df["date"])
    df["value"] = pd.to_numeric(df["value"], errors="coerce")
    df = df.dropna(subset=["value"]).drop_duplicates("date", keep="first").sort_values("date")
    d = df["date"].reset_index(drop=True)
    y = df["value"].to_numpy(float)
    n = len(y)
    gap = np.full(n, np.nan)
    for i in range(MIN_HP_Q - 1, n):
        tau = hp_trend(y[: i + 1])
        gap[i] = y[i] - tau[-1]
    g = pd.Series(gap, index=d)
    mu = g.expanding(min_periods=MIN_Z_Q).mean()
    sd = g.expanding(min_periods=MIN_Z_Q).std(ddof=0)
    z = (g - mu) / sd.replace(0.0, np.nan)
    f = np.clip(z, 0.0, 2.0) / 2.0
    out = pd.DataFrame({"gap": g, "z": z, "f": f}).dropna(subset=["z"])
    # 두 분기 지연: 관측 분기 Q의 신호를 Q+LAG_Q 분기 첫 거래일부터 적용
    eff = pd.DataFrame({
        "eff": out.index + pd.DateOffset(months=3 * LAG_Q),
        "gap": out["gap"].to_numpy(float),
        "z": out["z"].to_numpy(float),
        "f": out["f"].to_numpy(float),
    }).set_index("eff")
    return eff, str(d.iloc[0].date()), str(d.iloc[-1].date()), len(df)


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
    zs = sig["z"].reindex(idx, method="ffill")
    fs = sig["f"].reindex(idx, method="ffill")
    z = np.nan_to_num(zs.to_numpy(float), nan=0.0)
    f = np.nan_to_num(fs.to_numpy(float), nan=0.0)
    f_prev = f.copy()  # 분기 시작일부터 유효, 별도 하루 지연 없음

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

    r_zero = r_lb1a * (1.0 - KS[-1] * 0.0)
    self_diff = float(np.max(np.abs(r_zero - r_lb1a)))

    on = f > 0
    eps = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    key = {}
    for d in ("2015-08-24", "2020-03-23", "2022-10-12", "2024-08-05"):
        ts = pd.Timestamp(d)
        if ts in idx:
            j = int(np.where(idx == ts)[0][0])
            key[d] = {"z": None if np.isnan(z[j]) else round(float(z[j]), 3),
                      "f": round(float(f[j]), 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "signal": {
            "asset": "BIS US private credit-to-GDP ratio minus one-sided HP trend (lambda 400000), expanding z, 2-quarter lag",
            "hp_lambda": HP_LAM, "min_hp_q": MIN_HP_Q, "min_z_q": MIN_Z_Q, "lag_q": LAG_Q,
            "data_start": d0, "data_end": d1, "data_rows": int(nrows),
            "signal_quarters": int(len(sig)),
            "gap_mean": round(float(sig["gap"].mean()), 3),
            "gap_min": round(float(sig["gap"].min()), 3),
            "gap_max": round(float(sig["gap"].max()), 3),
            "z_mean": round(float(sig["z"].mean()), 3),
            "z_min": round(float(sig["z"].min()), 3),
            "z_max": round(float(sig["z"].max()), 3),
            "f_mean_q": round(float(sig["f"].mean()), 3),
            "f_gt0_share_q": round(float((sig["f"] > 0).mean()), 3),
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
