#!/usr/bin/env python3
"""q212 — NFCI 금융여건 확장창 z가 긴축일 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q212_nfci_gate (커밋 662a173).
기존 보드 equity_daily.csv(2004-01-02~2026-11-30)의 LB1A와 data/raw/nfci_fred_w.csv만 쓴다.
신규 자료 0, 재검증 아님.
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
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
GRID = (0.25, 0.50)
LAG_DAYS = 7          # 관측일 <= t - 7일 (금요일 관측 -> 다음 주 수요일 공표)
MIN_WEEKS = 104       # 확장창 최소 2년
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


def main() -> int:
    # 기존 엔진 정렬 창과 같은 배가 아님: 보드 equity_daily 그대로
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    books = {c: [round(x, 2) for x in metrics(eqd[c].pct_change().fillna(0.0).to_numpy(float))[:2]]
             for c in ("B0", "B1", "C0", "EQ3T", "LB1A")}
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_lb1a)

    # NFCI 주간
    nf = pd.read_csv(RAW / "nfci_fred_w.csv", parse_dates=["observation_date"])
    nf = nf.rename(columns={"observation_date": "date", "NFCI": "v"}).dropna()
    nf["date"] = pd.to_datetime(nf["date"])
    nf = nf.sort_values("date").reset_index(drop=True)

    # 월말 결정일 (보드 달력)
    me = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).max().to_numpy()
    me = pd.DatetimeIndex(me)
    me = me[(me >= idx[0]) & (me <= idx[-1])]

    dec = []
    for t in me:
        cut = t - pd.Timedelta(days=LAG_DAYS)
        sub = nf[nf["date"] <= cut]
        if len(sub) < MIN_WEEKS:
            dec.append((t, np.nan, np.nan))
            continue
        x = float(sub["v"].iloc[-1])
        mu = float(sub["v"].mean())
        sd = float(sub["v"].std(ddof=0))
        z = (x - mu) / sd if sd > 0 else 0.0
        dec.append((t, z, float(np.clip(z, 0.0, 2.0) / 2.0)))
    D = pd.DataFrame(dec, columns=["date", "z", "f"]).set_index("date")

    # 결정일 t의 f를 다음 거래일부터 다음 결정일까지 적용 (다음 달 첫 거래일~월말)
    f_daily = pd.Series(0.0, index=idx)
    fv_list = D["f"].fillna(0.0).to_numpy(float)
    me_list = list(me)
    for k, t in enumerate(me_list):
        fval = fv_list[k]
        end = me_list[k + 1] if k + 1 < len(me_list) else idx[-1]
        m = (idx > t) & (idx <= end)
        f_daily.loc[m] = fval
    fv = f_daily.to_numpy(float)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    yrs = len(idx) / 252.0
    wt = pd.read_csv(BOARD / "weights_monthly.csv")
    gross_mean = float(wt[wt.book == "LB1A"]["gross"].mean()) if (wt.book == "LB1A").any() else 2.8

    out = {"window": [LO, HI], "days": int(len(idx)),
           "board_books": books,
           "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
           "dec_months": int(len(D)), "dec_f_nonzero_after_lag": int((D["f"].fillna(0) > 0).sum()),
           "z_mean": round(float(D["z"].dropna().mean()), 3),
           "z_max": round(float(D["z"].dropna().max()), 3),
           "z_max_date": str(D["z"].idxmax().date()),
           "f_mean_dec": round(float(D["f"].fillna(0).mean()), 3),
           "cells": {}}

    pos = {d: i for i, d in enumerate(idx)}
    for kap in GRID:
        g = 1.0 - kap * fv
        r_new = r_lb1a * g
        m = metrics(r_new)
        d1 = (round(metrics(r_new[i1])[0] - metrics(r_lb1a[i1])[0], 2),
              round(metrics(r_new[i1])[1] - metrics(r_lb1a[i1])[1], 2))
        d2 = (round(metrics(r_new[i2])[0] - metrics(r_lb1a[i2])[0], 2),
              round(metrics(r_new[i2])[1] - metrics(r_lb1a[i2])[1], 2))
        dmdd, dcagr = round(m[1] - base[1], 2), round(m[0] - base[0], 2)
        ok_h = (d1[1] >= 0 and d1[0] >= DCAGR_THR and d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok_h)
        # 5bp 감독: 결정마다 노출 변화 |Δ(κ f)| × 평균 gross
        df = D["f"].fillna(0.0).diff().abs()
        if len(df):
            df.iloc[0] = D["f"].fillna(0.0).iloc[0]
        turn_yr = float(kap * df.sum() * gross_mean / yrs)
        r_cost = r_new.copy()
        for d, v in (kap * df).items():
            nxt = idx[idx > d]
            if len(nxt):
                r_cost[pos[nxt[0]]] -= float(v) * gross_mean * COST_BP / 1e4
        mc = metrics(r_cost)
        out["cells"][f"k={kap:.2f}"] = {
            "f_mean_daily": round(float(fv.mean()), 3), "f_pos_share_daily": round(float((fv > 0).mean()), 3),
            "g_mean": round(float(g.mean()), 3),
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "turnover_yr": round(turn_yr, 2),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "pass": ok,
        }
        if kap == GRID[0]:
            z0 = np.zeros_like(fv)
            out["selftest_f0_maxdiff"] = float(np.max(np.abs(r_lb1a * (1.0 - kap * z0) - r_lb1a)))
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
