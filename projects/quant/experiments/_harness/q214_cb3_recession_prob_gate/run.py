#!/usr/bin/env python3
"""q214 — 침체확률 종합(기간스프레드 T10Y2Y + Sahm 규칙) 확장 로지스틱이 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q214_cb3_recession_prob_gate (커밋 fde250b9).
기존 보드 equity_daily.csv의 LB1A와 등록 자료(usrec_fred·t10y2y_fred·unrate_fred)만 쓴다.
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
MIN_TRAIN = 60
LAM = 1.0
LAG_LABEL_MONTHS = 13   # 행 s의 달 <= t의 달 - 13개월
DMDD_THR, DCAGR_THR = 0.5, -0.20
COST_BP = 5.0
BOARD = REPO / "projects/quant/knowledge/board"
RAW = REPO / "data/raw"


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def load_series(path: Path, col: str, parse: str = "date") -> pd.Series:
    d = pd.read_csv(path)
    dc = d.columns[0]
    v = pd.to_numeric(d[col], errors="coerce").to_numpy(float)
    dt = pd.to_datetime(d[dc], errors="coerce")
    s = pd.Series(v, index=dt)
    s = s[s.index.notna()].sort_index()
    return s[~s.index.duplicated(keep="last")]


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1.0 / (1.0 + np.exp(-np.clip(z, -30.0, 30.0)))


def fit_logit(X: np.ndarray, y: np.ndarray, lam: float = LAM) -> np.ndarray:
    """능선 로지스틱, IRLS. X는 절편 열을 포함하고 표준화된 특징만 벌점."""
    n, k = X.shape
    pen = np.eye(k) * lam
    pen[0, 0] = 0.0
    b = np.zeros(k)
    for _ in range(50):
        p = sigmoid(X @ b)
        w = np.clip(p * (1.0 - p), 1e-8, None)
        g = X.T @ (y - p) - pen @ b
        H = (X * w[:, None]).T @ X + pen
        step = np.linalg.solve(H, g)
        b = b + step
        if np.max(np.abs(step)) < 1e-10:
            break
    return b


def dd_seg(r: np.ndarray, idx: pd.DatetimeIndex):
    eq = np.cumprod(1.0 + r)
    dd = eq / np.maximum.accumulate(eq) - 1.0
    j = int(dd.argmin())
    k = int(np.argmax(eq[: j + 1]))
    return str(idx[k].date()), str(idx[j].date()), round(float(dd[j]) * 100.0, 2)


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    books = {c: [round(x, 2) for x in metrics(eqd[c].pct_change().fillna(0.0).to_numpy(float))[:2]]
             for c in ("B0", "B1", "C0", "EQ3T", "LB1A")}
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_lb1a)

    # 월말 거래일 달력: SPX TR 일별 자료
    spx = load_series(RAW / "sp500_tr_yahoo_1d.csv", "adjclose")
    spx = spx.dropna()
    spx = spx[spx.index <= pd.Timestamp(HI)]
    me = spx.groupby([spx.index.year, spx.index.month]).tail(1)
    me_dates = pd.DatetimeIndex(me.index)

    t10y2y = load_series(RAW / "t10y2y_fred.csv", "T10Y2Y").dropna()
    unrate = load_series(RAW / "unrate_fred.csv", "UNRATE").dropna()
    usrec = load_series(RAW / "usrec_fred.csv", "USREC").dropna()

    # 월별 실업률(월 인덱스)
    u_m = pd.Series(unrate.to_numpy(float),
                    index=pd.PeriodIndex(unrate.index, freq="M")).sort_index()
    # Sahm 규칙: A_m = 최근 3개월 평균, x = A_m - min(A_{m-12..m-1})
    a3 = u_m.rolling(3).mean()
    sahm = pd.Series(index=u_m.index, dtype=float)
    vals = a3.values
    for i in range(len(u_m)):
        if i >= 12 and np.isfinite(vals[i]):
            prior = vals[i - 12:i]
            if np.all(np.isfinite(prior)):
                sahm.iloc[i] = vals[i] - np.min(prior)
    # USREC 월별
    rec_m = pd.Series(usrec.to_numpy(float),
                      index=pd.PeriodIndex(usrec.index, freq="M")).sort_index()
    rec_m = rec_m[~rec_m.index.duplicated(keep="last")]

    t10_idx = t10y2y.index.to_numpy()
    rows = []
    for d in me_dates:
        cm = d.year * 12 + d.month  # 결정일이 속한 달
        j = int(np.searchsorted(t10_idx, np.datetime64(d), side="right")) - 1
        x1 = float(t10y2y.iloc[j]) if j >= 0 else np.nan
        x1_obs = str(t10y2y.index[j].date()) if j >= 0 else ""
        pm = pd.Period(d, freq="M") - 1  # 관측월 <= t의 달 - 1개월
        x2 = sahm.get(pm, np.nan)
        # 목표: s월 다음 12개월 중 USREC=1
        months = [pd.Period(d, freq="M") + k for k in range(1, 13)]
        if all(m in rec_m.index for m in months):
            y = 1.0 if float(rec_m.loc[months].max()) > 0.5 else 0.0
        else:
            y = np.nan
        rows.append({"date": d, "cm": cm, "x1": float(x1) if pd.notna(x1) else np.nan,
                     "x2": float(x2) if pd.notna(x2) else np.nan, "y": y,
                     "x1_obs": x1_obs})
    M = pd.DataFrame(rows).set_index("date")

    p_hat = pd.Series(np.nan, index=M.index, dtype=float)
    b_hat = pd.Series(np.nan, index=M.index, dtype=float)
    n_tr = {}
    for i in range(len(M)):
        t = M.iloc[i]
        tr = M[(M["cm"] <= t["cm"] - LAG_LABEL_MONTHS) & M["x1"].notna() & M["x2"].notna() & M["y"].notna()]
        n_tr[i] = len(tr)
        if len(tr) < MIN_TRAIN or not np.isfinite(t["x1"]) or not np.isfinite(t["x2"]):
            continue
        Xtr_raw = tr[["x1", "x2"]].to_numpy(float)
        mu = Xtr_raw.mean(axis=0)
        sd = Xtr_raw.std(axis=0, ddof=0)
        sd = np.where(sd == 0.0, 1.0, sd)
        Xtr = np.column_stack([np.ones(len(tr)), (Xtr_raw - mu) / sd])
        ytr = tr["y"].to_numpy(float)
        beta = fit_logit(Xtr, ytr)
        xt = (np.array([t["x1"], t["x2"]], dtype=float) - mu) / sd
        p_hat.iloc[i] = float(sigmoid(np.array([1.0, xt[0], xt[1]]) @ beta))
        b_hat.iloc[i] = float(ytr.mean())

    valid = p_hat.notna()
    pv = p_hat[valid]
    bv = b_hat[valid]
    f_dec = ((pv - bv) / (1.0 - bv)).clip(0.0, 1.0)

    # 일별 적용: 결정일 다음 거래일부터 다음 결정일 전날까지
    f_ser = f_dec.copy()
    f_ser.index = f_ser.index + pd.Timedelta(days=1)
    f_daily = f_ser.reindex(idx, method="ffill").fillna(0.0)
    fv = f_daily.to_numpy(float)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    yrs = len(idx) / 252.0

    wt = pd.read_csv(BOARD / "weights_monthly.csv")
    lb = wt[wt.book == "LB1A"] if (wt.book == "LB1A").any() else None
    gross_mean = float(lb["gross"].mean()) if lb is not None and len(lb) else 2.8077

    # 발동 구간(결정일 기준 f>0이 이어지는 구간)
    epi = []
    cur = None
    for d, v in f_dec.items():
        if v > 0:
            if cur is None:
                cur = [str(d.date()), str(d.date()), round(float(v), 3)]
            else:
                cur[1] = str(d.date())
                cur[2] = max(cur[2], round(float(v), 3))
        elif cur is not None:
            epi.append(cur)
            cur = None
    if cur is not None:
        epi.append(cur)

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": books,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "dd_seg": dd_seg(r_lb1a, idx)},
        "decision_rows": int(len(M)),
        "decisions_scored": int(valid.sum()),
        "decisions_scored_window": [str(f_dec.index[0].date()), str(f_dec.index[-1].date())],
        "p_mean": round(float(pv.mean()), 3), "p_max": round(float(pv.max()), 3),
        "p_max_date": str(pv.idxmax().date()),
        "b_mean": round(float(bv.mean()), 3),
        "f_mean_dec": round(float(f_dec.mean()), 3),
        "f_pos_share_dec": round(float((f_dec > 0).mean()), 3),
        "f_max": round(float(f_dec.max()), 3),
        "f_max_date": str(f_dec.idxmax().date()),
        "episodes_f_pos": epi,
        "f_mean_daily": round(float(fv.mean()), 3),
        "f_pos_share_daily": round(float((fv > 0).mean()), 3),
        "f_dec": {str(d.date()): [round(float(pv[d]), 3), round(float(bv[d]), 3), round(float(v), 3)]
                  for d, v in f_dec.items()},
        "oat_gross_mean": round(gross_mean, 3),
        "cells": {},
    }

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
            "g_mean": round(float(g.mean()), 3),
            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "dcagr": dcagr, "dmdd": dmdd, "dd_seg": dd_seg(r_new, idx),
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)},
            "turnover_yr": round(turn_yr, 2),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "pass": ok,
        }
        if kap == GRID[0]:
            z = np.zeros_like(fv)
            out["selftest_f0_maxdiff"] = float(np.max(np.abs(r_lb1a * (1.0 - kap * z) - r_lb1a)))
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    pd.DataFrame({"date": idx.strftime("%Y-%m-%d"), "f": np.round(fv, 4)}).to_csv(HERE / "f_daily.csv", index=False)
    brief = {k: v for k, v in out.items() if k != "f_dec"}
    print(json.dumps(brief, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
