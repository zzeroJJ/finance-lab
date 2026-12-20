#!/usr/bin/env python3
"""q213 — 일별 복합 스트레스 지수(VIX·MOVE·달러 3개월 상승) 확장창 z가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q213_daily_stress_gate (커밋 987a130).
기존 보드 equity_daily.csv(2004-01-02~2026-11-30)의 LB1A와 data/raw의 등록 일별 자료 셋만 쓴다.
신규 자료 0, 재검증 아님.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
GRID = (0.25, 0.50)
MIN_DAYS = 252
SMOOTH = 5
DXY_WIN = 63
DMDD_THR, DCAGR_THR = 0.5, -0.20
COST_BP = 5.0
BOARD = REPO / "projects/quant/knowledge/board"
RAW = REPO / "data/raw"


def metrics(r: np.ndarray):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def load_close(name: str, col: str = "close") -> pd.Series:
    d = pd.read_csv(RAW / name, parse_dates=["date"])
    if "date" not in d.columns:
        d = d.rename(columns={d.columns[0]: "date"})
    s = d[[col, "date"]].copy()
    s["date"] = pd.to_datetime(s["date"])
    s = s.dropna().drop_duplicates("date", keep="first").set_index("date")[col].astype(float)
    return s.sort_index()


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    books = {c: [round(x, 2) for x in metrics(eqd[c].pct_change().fillna(0.0).to_numpy(float))[:2]]
             for c in ("B0", "B1", "C0", "EQ3T", "LB1A")}
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_lb1a)

    vix = load_close("vix_yahoo_1d.csv").reindex(idx).ffill(limit=5)
    move = load_close("move_yahoo_1d.csv").reindex(idx).ffill(limit=5)
    dxy_raw = load_close("dxy_yahoo_1d.csv")
    dxy_r = (np.log(dxy_raw) - np.log(dxy_raw.shift(DXY_WIN))).dropna()
    dxy = dxy_r.reindex(idx).ffill(limit=5)

    def uz(s: pd.Series) -> pd.Series:
        mu = s.expanding(min_periods=MIN_DAYS).mean()
        sd = s.expanding(min_periods=MIN_DAYS).std(ddof=0)
        z = (s - mu) / sd.replace(0.0, np.nan)
        return np.clip(z, 0.0, 2.0) / 2.0

    u_vix, u_move, u_dxy = uz(vix), uz(move), uz(dxy)
    c = pd.concat([u_vix, u_move, u_dxy], axis=1).mean(axis=1, skipna=True).fillna(0.0)
    f = c.rolling(SMOOTH, min_periods=1).mean().clip(0.0, 1.0).fillna(0.0)
    fv = f.to_numpy(float)
    fl = np.concatenate([[0.0], fv[:-1]])  # f_{t-1}: 다음 날 수익에 적용

    wt = pd.read_csv(BOARD / "weights_monthly.csv")
    gross_mean = float(wt[wt.book == "LB1A"]["gross"].mean()) if (wt.book == "LB1A").any() else 2.8

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    yrs = len(idx) / 252.0

    def dd_seg(r):
        eq = np.cumprod(1.0 + r)
        peak = np.maximum.accumulate(eq)
        dd = eq / peak - 1.0
        j = int(dd.argmin())
        k = int(np.argmax(eq[: j + 1]))
        return str(idx[k].date()), str(idx[j].date()), round(float(dd[j]) * 100.0, 2)

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": books,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "dd_seg": dd_seg(r_lb1a)},
        "c_components_last_obs": {"vix": int(vix.notna().sum()), "move": int(move.notna().sum()),
                                  "dxy": int(dxy.notna().sum())},
        "f_mean_daily": round(float(fv.mean()), 3),
        "f_pos_share_daily": round(float((fv > 0).mean()), 3),
        "f_max": round(float(fv.max()), 3),
        "f_max_date": str(idx[int(fv.argmax())].date()),
        "cells": {},
    }

    # 발동 에피소드(f>0) 개수와 주요 날짜의 f
    on = fv > 0
    starts = int(np.sum(on & ~np.concatenate([[False], on[:-1]])))
    out["episodes_f_pos"] = starts
    for d in ("2015-08-21", "2015-08-24", "2015-08-25", "2020-02-24", "2020-03-16", "2020-03-23",
              "2022-06-13", "2022-10-12", "2023-03-13", "2026-03-01"):
        ts = pd.Timestamp(d)
        if ts in f.index:
            out.setdefault("f_probe", {})[d] = round(float(f.loc[ts]), 3)

    for kap in GRID:
        g = 1.0 - kap * fl
        r_new = r_lb1a * g
        m = metrics(r_new)
        d1 = (round(metrics(r_new[i1])[0] - metrics(r_lb1a[i1])[0], 2),
              round(metrics(r_new[i1])[1] - metrics(r_lb1a[i1])[1], 2))
        d2 = (round(metrics(r_new[i2])[0] - metrics(r_lb1a[i2])[0], 2),
              round(metrics(r_new[i2])[1] - metrics(r_lb1a[i2])[1], 2))
        dmdd, dcagr = round(m[1] - base[1], 2), round(m[0] - base[0], 2)
        ok_h = (d1[1] >= 0 and d1[0] >= DCAGR_THR and d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok_h)
        # 일별 노출 변화 |Δg| × 평균 gross
        dg = np.abs(np.diff(g, prepend=g[0]))
        turn_yr = float(dg.sum() * gross_mean / yrs)
        r_cost = r_new.copy()
        ch = np.where(dg > 0)[0]
        for j in ch:
            r_cost[j] -= dg[j] * gross_mean * COST_BP / 1e4  # 같은 날 수익에서 비용 차감(보수적)
        mc = metrics(r_cost)
        out["cells"][f"k={kap:.2f}"] = {
            "g_mean": round(float(g.mean()), 3),
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd, "dd_seg": dd_seg(r_new),
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "turnover_yr": round(turn_yr, 2),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "pass": ok,
        }
        if kap == GRID[0]:
            out["selftest_f0_maxdiff"] = float(np.max(np.abs(r_lb1a * (1.0 - kap * np.zeros_like(fv)) - r_lb1a)))
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    # 일별 f 진단
    pd.DataFrame({"date": idx.strftime("%Y-%m-%d"), "f": np.round(fv, 4)}).to_csv(HERE / "f_daily.csv", index=False)
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
