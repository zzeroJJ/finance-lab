#!/usr/bin/env python3
"""q211 — 월별 능선 전환점 예측(다음 달 SPX 초과수익 하락 확률)으로 LB1A 노출을 깎으면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q211_ea3_turn_ml (커밋 6047506).
카탈로그 Ea3(ML 전환점) 첫 시험. 신규 자료 0.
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
GRID = (0.25, 0.50)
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


def load_daily(col: str, path: Path) -> pd.Series:
    d = pd.read_csv(path)
    dc = d.columns[0]
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(float),
                  index=pd.to_datetime(d[dc], errors="coerce"))
    s = s[s.index.notna()].sort_index()
    return s[~s.index.duplicated(keep="last")]


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    books = {c: [round(x, 2) for x in metrics(eqd[c].pct_change().fillna(0.0).to_numpy(float))[:2]]
             for c in ("B0", "B1", "C0", "EQ3T", "LB1A")}
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_lb1a)

    px = load_daily("adjclose", RAW / "sp500_tr_yahoo_1d.csv").dropna()
    vix = load_daily("close", RAW / "vix_yahoo_1d.csv")
    tb = load_daily("DTB3", RAW / "dtb3_fred.csv")
    cal = pd.DatetimeIndex(A.CAL)
    f_all = breadth(cal)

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
        bf = float(f_all.asof(d)) if pd.notna(f_all.asof(d)) else np.nan
        tbs = float(tb.asof(d)) if pd.notna(tb.asof(d)) else np.nan
        ex = P[t + 1] / P[t] - 1.0 - tbs / 100.0 / 12.0
        rows.append({"date": d, "mom": mom, "rev": rev, "vol21": rv, "vix": vx,
                     "bread": bf, "ex": ex, "y": 1.0 if ex < 0 else 0.0})
    M = pd.DataFrame(rows).set_index("date")
    feats = ["mom", "rev", "vol21", "vix", "bread"]
    M = M.dropna(subset=feats + ["y"])

    p_hat = pd.Series(np.nan, index=M.index)
    for t in range(len(M)):
        if t < MIN_TRAIN:
            continue
        tr = M.iloc[:t]  # 목표가 t 이전 월에 실현된 행만
        Xtr = tr[feats].to_numpy(float)
        ytr = tr["y"].to_numpy(float)
        mu = Xtr.mean(axis=0)
        sd = Xtr.std(axis=0, ddof=0)
        sd = np.where(sd == 0, 1.0, sd)
        Xs = (Xtr - mu) / sd
        ym = ytr.mean()
        yc = ytr - ym
        beta = np.linalg.solve(Xs.T @ Xs + LAM * np.eye(len(feats)), Xs.T @ yc)
        x = (M.iloc[t][feats].to_numpy(float) - mu) / sd
        p_hat.iloc[t] = float(np.clip(x @ beta + ym, 0.0, 1.0))
    # 결정일은 월말 행; 2004-01~2026-11 판정 창의 결정
    p_dec = p_hat.dropna()

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    yrs = len(idx) / 252.0

    wt = pd.read_csv(BOARD / "weights_monthly.csv")
    gross_mean = float(wt[wt.book == "LB1A"]["gross"].mean()) if (wt.book == "LB1A").any() else 2.8

    out = {"window": [LO, HI], "days": int(len(idx)),
           "board_books": books,
           "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2),
                         "calmar": round(base[2], 3)},
           "p_dec_n": int(len(p_dec)), "p_mean": round(float(p_dec.mean()), 3),
           "label_pos_share": round(float(M["y"].mean()), 3),
           "oat_gross_mean": round(gross_mean, 3),
           "cells": {}}

    for kap in GRID:
        f_dec = np.clip(2.0 * (p_dec - 0.5), 0.0, 1.0)
        # 결정값 f는 다음 달 첫 거래일부터 적용: 월말 행의 f를 그 다음 거래일부터 ffill
        f_ser = f_dec.copy()
        f_ser.index = f_ser.index + pd.Timedelta(days=1)  # 거친 이동 후 거래일 ffill로 실현
        f_daily = f_ser.reindex(idx, method="ffill").fillna(0.0)
        # 첫 달은 학습 전이라 f=0
        fv = f_daily.to_numpy(float)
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
        # 5bp 감독: 결정마다 노출 변화 |Δ(kap·f)| × 평균 gross 에 5bp
        df = f_dec.diff().abs().fillna(f_dec.iloc[0] if len(f_dec) else 0.0)
        turn_yr = float(kap * df.sum() * gross_mean / yrs)
        r_cost = r_new.copy()
        pos = {d: i for i, d in enumerate(idx)}
        for d, v in (kap * df).items():
            nxt = idx[idx > d]
            if len(nxt):
                r_cost[pos[nxt[0]]] -= float(v) * gross_mean * COST_BP / 1e4
        mc = metrics(r_cost)
        out["cells"][f"k={kap:.2f}"] = {
            "f_mean": round(float(fv.mean()), 3), "f_pos_share": round(float((fv > 0).mean()), 3),
            "g_mean": round(float(g.mean()), 3),
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "turnover_yr": round(turn_yr, 2),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "pass": ok,
        }
        # 규약: 자기검정 f≡0 -> 후보=LB1A
        if kap == GRID[0]:
            z = np.zeros_like(fv)
            out["selftest_f0_maxdiff"] = float(np.max(np.abs(r_lb1a * (1.0 - kap * z) - r_lb1a)))
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
