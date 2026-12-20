#!/usr/bin/env python3
"""q207 — 5개 시장 입력 릿지 예측으로 C0 주식 몫을 깎으면 LB1A의 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q207_ml_ridge (커밋 1ebc78f).
카탈로그 Ea1(ML 예측) 첫 시험. 신규 자료 0.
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
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
GRID = (0.30, 0.60)
LAM = 10.0
MIN_TRAIN = 48
DMDD_THR, DCAGR_THR = 0.5, -0.20
COST_BP = 5.0
BOARD = REPO / "projects/quant/knowledge/board"
RAW = REPO / "data/raw"
SEC = RAW / "sector_spdr_1d_20261113"
SECTORS = ["XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY"]


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def breadth(cal: pd.DatetimeIndex) -> pd.Series:
    out = []
    for c in SECTORS:
        px = pd.read_csv(SEC / (c + ".csv"), parse_dates=["date"]).set_index("date")["adjclose"]
        px = px.reindex(cal).ffill()
        ma = px.rolling(200, min_periods=200).mean()
        out.append((px > ma).astype(float).where(ma.notna()))
    return pd.concat(out, axis=1).mean(axis=1)


def load_daily(col: str, path: Path, fmt: str | None = None) -> pd.Series:
    d = pd.read_csv(path)
    dc = d.columns[0]
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(float),
                  index=pd.to_datetime(d[dc], format=fmt, errors="coerce"))
    s = s[s.index.notna()].sort_index()
    return s[~s.index.duplicated(keep="last")]


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    r_c0 = eqd["C0"].pct_change().fillna(0.0).to_numpy(float)

    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    rB = pd.Series(np.asarray(A.R_B10, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)

    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w.book == "C0"].copy()
    w["decision_date"] = pd.to_datetime(w["decision_date"])
    w = w.sort_values("decision_date").set_index("decision_date")
    wS = w["SPX"].reindex(idx, method="ffill").fillna(1.0).to_numpy(float)

    f_all = breadth(cal)
    f_dec = f_all.reindex(w.index)
    f = f_dec.reindex(idx, method="ffill").fillna(0.5).to_numpy(float)

    # ---- 월별 특징·목표 ----
    px = load_daily("adjclose", RAW / "sp500_tr_yahoo_1d.csv")
    px = px.dropna()
    vix = load_daily("close", RAW / "vix_yahoo_1d.csv")
    tb = load_daily("DTB3", RAW / "dtb3_fred.csv")
    # 월말 거래일: SPX 달력의 각 달 마지막 날
    me = px.groupby([px.index.year, px.index.month]).tail(1)
    me.index = pd.DatetimeIndex(me.index)
    me = me.loc["1998-01-01":HI]
    P = me.values
    rday = px.pct_change()
    rows = []
    for t in range(len(me)):
        d = me.index[t]
        if t < 12 or t + 1 >= len(me):
            continue
        mom = P[t - 1] / P[t - 12] - 1.0
        rev = P[t] / P[t - 1] - 1.0
        rv = float(rday.loc[:d].tail(21).std() * np.sqrt(252.0))
        vx = float(vix.asof(d)) if pd.notna(vix.asof(d)) else np.nan
        bf = float(f_dec.get(d, np.nan)) if d in f_dec.index else np.nan
        if np.isnan(bf):
            bf = float(f_all.asof(d))
        tbs = float(tb.asof(d)) if pd.notna(tb.asof(d)) else np.nan
        y = P[t + 1] / P[t] - 1.0 - tbs / 100.0 / 12.0
        rows.append({"date": d, "mom": mom, "rev": rev, "vol21": rv, "vix": vx,
                     "bread": bf, "y": y})
    M = pd.DataFrame(rows).set_index("date")
    feats = ["mom", "rev", "vol21", "vix", "bread"]
    M = M.dropna(subset=feats + ["y"])

    # 확장창 능선회귀: t월 예측은 목표가 t월까지 실현된 표본(t−1 이하)만 학습에 쓴다.
    z = pd.Series(np.nan, index=M.index)
    for t in range(len(M)):
        if t < MIN_TRAIN:
            continue
        tr = M.iloc[:t]
        Xtr = tr[feats].to_numpy(float)
        ytr = tr["y"].to_numpy(float)
        mu = Xtr.mean(axis=0)
        sd = Xtr.std(axis=0, ddof=0)
        sd = np.where(sd == 0, 1.0, sd)
        Xs = (Xtr - mu) / sd
        ym = ytr.mean()
        yc = ytr - ym
        beta = np.linalg.solve(Xs.T @ Xs + LAM * np.eye(len(feats)), Xs.T @ yc)
        resid = yc - Xs @ beta
        sig = float(resid.std(ddof=0))
        x = (M.iloc[t][feats].to_numpy(float) - mu) / sd
        pred = float(x @ beta + ym)
        z.iloc[t] = pred / sig if sig > 0 else 0.0

    z_dec = z.reindex(w.index)

    base = metrics(r_lb1a)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    wSf = wS * f
    rC0p = wSf * rS + (1.0 - wSf) * rB

    out = {"window": [LO, HI], "days": int(len(idx)),
           "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2),
                         "calmar": round(base[2], 3)},
           "z_nonnull": int(z.notna().sum()), "z_mean": round(float(z.mean()), 3),
           "cells": {}}

    for a in GRID:
        zv = z_dec.reindex(idx, method="ffill").fillna(0.0).to_numpy(float)
        g = np.clip(1.0 + a * np.minimum(zv, 0.0), 0.0, 1.0)
        wS2 = wSf * g
        rC0pp = wS2 * rS + (1.0 - wS2) * rB
        r_new = r_lb1a + 0.5 * (rC0pp - rC0p)
        m = metrics(r_new)
        h1 = metrics(r_new[i1]), metrics(r_lb1a[i1])
        h2 = metrics(r_new[i2]), metrics(r_lb1a[i2])
        d1 = (round(h1[0][0] - h1[1][0], 2), round(h1[0][1] - h1[1][1], 2))
        d2 = (round(h2[0][0] - h2[1][0], 2), round(h2[0][1] - h2[1][1], 2))
        ok_h = (d1[1] >= 0 and d1[0] >= DCAGR_THR and d2[1] >= 0 and d2[0] >= DCAGR_THR)
        dmdd, dcagr = round(m[1] - base[1], 2), round(m[0] - base[0], 2)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok_h)
        # 5bp 감독용: 추가 비중 변화 |Δ(wS·f·(g−1))| 에 왕복 5bp
        extra_w = pd.Series(wSf * (g - 1.0), index=idx)
        dw = extra_w.groupby([idx.year, idx.month]).first().diff().abs().fillna(0.0)
        yrs = len(idx) / 252.0
        r_cost = r_new.copy()
        turn = dw.sum() / yrs
        # 결정일별 비용을 그 달 첫 거래일에 반영
        pos = {d: i for i, d in enumerate(idx)}
        monthly_dates = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).first()
        for k, v in dw.items():
            d0 = monthly_dates.get(k)
            if d0 is not None:
                r_cost[pos[d0]] -= float(v) * COST_BP / 1e4
        mc = metrics(r_cost)
        out["cells"][f"a={a:.2f}"] = {
            "g_mean": round(float(g.mean()), 3),
            "cut_share": round(float((g < 0.999).mean()), 3),
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "turnover_yr": round(float(turn), 3),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "pass": ok,
        }
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
