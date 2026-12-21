#!/usr/bin/env python3
"""q292 — 하루 앞섬을 고친 보드 LB1A 기준에서 금리 급등 게이트 채택 3칸이 다시 문턱을 넘는가.

사전등록: projects/quant/prereg.md §q292_lookahead_fix_recheck.
칸: (1) q283 DGS1 63거래일 급등 κ=0.50, (2) q237 DGS2 63거래일 급등 κ=0.50,
(3) q271 합성 f=1−(1−0.50 f_y)(1−0.25 f_m).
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


def z_daily(path, col):
    df = pd.read_csv(path)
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


def f_prev_from_z(z, idx):
    f = np.clip(z.reindex(idx).ffill(limit=FFILL_LIMIT).to_numpy(float), 0.0, 2.0) / 2.0
    f = np.nan_to_num(f, nan=0.0)
    return np.concatenate([[0.0], f[:-1]])


def evaluate(r_base, idx, f_prev, kappa):
    base = metrics(r_base)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_base[i1]), metrics(r_base[i2])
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

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        m = metrics(eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float))
        board[c] = [round(m[0], 2), round(m[1], 2)]
    m_old = metrics(r_old)

    z1 = z_daily(RAW / "dgs1_fred_20261220.csv", "DGS1")
    z2 = z_daily(RAW / "dgs2_fred.csv", "DGS2")
    z30 = z_daily(RAW / "dgs30_fred.csv", "DGS30")
    zbar = ((z2 + z30).dropna() / 2.0)
    zm = z_mort()

    fp_dgs1 = f_prev_from_z(z1, idx)
    fp_dgs2 = f_prev_from_z(z2, idx)
    fy = np.clip(zbar.reindex(idx).ffill(limit=FFILL_LIMIT).to_numpy(float), 0.0, 2.0) / 2.0
    fy = np.nan_to_num(fy, nan=0.0)
    fm = np.clip(zm.reindex(idx).ffill(limit=FFILL_LIMIT).to_numpy(float), 0.0, 2.0) / 2.0
    fm = np.nan_to_num(fm, nan=0.0)
    f_comb = 1.0 - (1.0 - 0.50 * fy) * (1.0 - 0.25 * fm)
    fp_stack = np.concatenate([[0.0], f_comb[:-1]])

    cells = {"q283_dgs1_k0.50": (fp_dgs1, 0.50), "q237_dgs2_k0.50": (fp_dgs2, 0.50),
             "q271_stack": (fp_stack, 1.00)}
    corrected = {nm: evaluate(r_new, idx, fp, k) for nm, (fp, k) in cells.items()}
    oldcheck = {nm: evaluate(r_old, idx, fp, k) for nm, (fp, k) in cells.items()}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a_corrected": {"cagr": round(metrics(r_new)[0], 2), "mdd": round(metrics(r_new)[1], 2),
                                "calmar": round(metrics(r_new)[2], 3), "mdd_span": mdd_span(r_new, idx)},
        "base_lb1a_old": {"cagr": round(m_old[0], 2), "mdd": round(m_old[1], 2), "calmar": round(m_old[2], 3)},
        "corrected_baseline": corrected,
        "old_baseline_check": oldcheck,
        "pass_any_corrected": bool(any(v["pass"] for v in corrected.values())),
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
