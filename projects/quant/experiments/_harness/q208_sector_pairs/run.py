#!/usr/bin/env python3
"""q208 — 섹터 ETF 페어 3쌍 60일 스프레드 평균회귀 롱숏 슬리브를 LB1A에 얹으면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q208_sector_pairs (커밋 14a9e7c).
카탈로그 Ab2(페어·유동성) 첫 시험. 신규 자료 0.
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
H_GRID = (0.20, 0.40)
WIN = 60
ZCAP = 2.0
DMDD_THR, DCAGR_THR = 0.5, -0.20
COST_BP = 5.0
BOARD = REPO / "projects/quant/knowledge/board"
SEC = REPO / "data/raw/sector_spdr_1d_20261113"
PAIRS = (("XLY", "XLP"), ("XLF", "XLU"), ("XLI", "XLB"))


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def load_sector(sym: str, cal: pd.DatetimeIndex) -> pd.Series:
    d = pd.read_csv(SEC / (sym + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
    d = pd.to_numeric(d, errors="coerce").dropna().sort_index()
    d = d[~d.index.duplicated(keep="last")]
    return d.reindex(cal)


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)

    px = {s: load_sector(s, idx) for p in PAIRS for s in p}
    end_last = {s: str(px[s].last_valid_index().date()) for s in px}
    r = {s: px[s].pct_change().fillna(0.0).to_numpy(float) for s in px}

    # 월별 결정일: 각 달 마지막 거래일
    dec_dates = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).max().to_numpy()
    dec_dates = pd.DatetimeIndex(dec_dates)

    # 결정일별 z, u
    pos = {d: i for i, d in enumerate(idx)}
    u_tbl = {}
    for d in dec_dates:
        i = pos[d]
        if i < WIN - 1:
            u_tbl[d] = np.zeros(len(PAIRS))
            continue
        us = []
        for a, b in PAIRS:
            pa = px[a].iloc[i - WIN + 1:i + 1]
            pb = px[b].iloc[i - WIN + 1:i + 1]
            x = np.log(pa.to_numpy() / pb.to_numpy())
            if np.isnan(x).any():
                us.append(0.0)
                continue
            sd = float(np.std(x, ddof=0))
            z = (x[-1] - float(np.mean(x))) / sd if sd > 0 else 0.0
            us.append(-np.clip(z, -ZCAP, ZCAP) / 2.0)
        u_tbl[d] = np.array(us)

    # 일별 u (결정일 종가부터 다음 결정일 전일까지)
    U = np.zeros((len(idx), len(PAIRS)))
    for k, d in enumerate(dec_dates):
        i0 = pos[d]
        i1 = pos[dec_dates[k + 1]] if k + 1 < len(dec_dates) else len(idx)
        U[i0:i1, :] = u_tbl[d]
    spread = np.zeros((len(idx), len(PAIRS)))
    for j, (a, b) in enumerate(PAIRS):
        spread[:, j] = r[a] - r[b]
    r_p = (U * spread).mean(axis=1)

    base = metrics(r_lb1a)
    i1m = (idx >= H1[0]) & (idx <= H1[1])
    i2m = (idx >= H2[0]) & (idx <= H2[1])

    # 월별 회전 (u 변화) — 5bp 감독용
    du = np.zeros(len(idx))
    for k, d in enumerate(dec_dates):
        prev = u_tbl[dec_dates[k - 1]] if k > 0 else np.zeros(len(PAIRS))
        du[pos[d]] = float(np.abs(u_tbl[d] - prev).sum()) * 2.0 / 3.0

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "sector_data_last": end_last,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
        "u_mean_abs": round(float(np.abs(U).mean()), 3),
        "cells": {},
    }

    yrs = len(idx) / 252.0
    for h in H_GRID:
        r_new = r_lb1a + h * r_p
        m = metrics(r_new)
        h1 = metrics(r_new[i1m]), metrics(r_lb1a[i1m])
        h2 = metrics(r_new[i2m]), metrics(r_lb1a[i2m])
        d1 = (round(h1[0][0] - h1[1][0], 2), round(h1[0][1] - h1[1][1], 2))
        d2 = (round(h2[0][0] - h2[1][0], 2), round(h2[0][1] - h2[1][1], 2))
        ok_h = (d1[1] >= 0 and d1[0] >= DCAGR_THR and d2[1] >= 0 and d2[0] >= DCAGR_THR)
        dmdd, dcagr = round(m[1] - base[1], 2), round(m[0] - base[0], 2)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok_h)
        turn = float(du.sum() / yrs)
        r_cost = r_new - h * (du * COST_BP / 1e4)
        mc = metrics(r_cost)
        out["cells"][f"h={h:.2f}"] = {
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "turnover_yr_gross": round(turn, 3),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "sleeve_cagr_contrib": round(float(np.mean(h * r_p) * 252.0 * 100.0), 2),
            "pass": ok,
        }
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
