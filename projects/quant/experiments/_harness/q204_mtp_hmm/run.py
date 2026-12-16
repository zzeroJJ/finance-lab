#!/usr/bin/env python3
"""q204 — 4상태 HMM 전환점 확률로 C0 주식 비중을 조절하면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q204_mtp_hmm (커밋 a0d9072).
A: wS' = wS × f, B: wS' = f. 나머지는 B10. 후보 = LB1 + 0.5·(C0' − C0).
f = 결정월까지 적합한 4상태 가우시안 HMM의 P(μ_s > 0). 매년 1월 확장창 재적합.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from hmmlearn.hmm import GaussianHMM

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.020, 0.10, 2000, 12, 20261216
BOARD = REPO / "projects/quant/knowledge/board"
SPX_FILE = REPO / "data/raw/sp500_tr_yahoo_1d.csv"


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    dif = a - b
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n - BLOCK + 1, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        fs[i] = float(np.sum([dif[per == m].sum() for m in take]))
    lo_, hi_ = np.percentile(fs, [5, 95])
    return float(min((fs <= 0).mean(), (fs >= 0).mean()) * 2.0) if lo_ * hi_ > 0 else 1.0


def monthly_spx() -> pd.Series:
    d = pd.read_csv(SPX_FILE, parse_dates=["date"]).set_index("date")["adjclose"]
    d = d.loc[:"2026-11-30"]
    m = d.groupby(pd.PeriodIndex(d.index, freq="M")).last()
    return np.log(m).diff().dropna()


def fit_one(X: np.ndarray, seed: int):
    best = None
    for s in range(seed, seed + 5):
        mm = GaussianHMM(n_components=4, covariance_type="diag", n_iter=200, random_state=s)
        try:
            mm.fit(X.reshape(-1, 1))
        except Exception:
            continue
        ll = mm.score(X.reshape(-1, 1))
        if best is None or ll > best[0]:
            best = (ll, mm)
    return best[1]


def main() -> int:
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date").loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1 = eqd["LB1"].pct_change().fillna(0.0).to_numpy(float)
    r_c0 = eqd["C0"].pct_change().fillna(0.0).to_numpy(float)
    cal = pd.DatetimeIndex(A.CAL)
    rS = pd.Series(np.asarray(A.R_SPX, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)
    rB = pd.Series(np.asarray(A.R_B10, float), index=cal).reindex(idx).fillna(0.0).to_numpy(float)

    w = pd.read_csv(BOARD / "weights_monthly.csv")
    w = w[w.book == "C0"].copy()
    w["decision_date"] = pd.to_datetime(w["decision_date"])
    w = w.sort_values("decision_date").set_index("decision_date")
    wS = w["SPX"].reindex(idx, method="ffill").fillna(1.0).to_numpy(float)

    mret = monthly_spx()
    per = mret.index
    f_map = {}
    model = None
    last_jan = None
    for d in w.index:
        p = pd.Period(d, freq="M")
        if p not in per:
            prior = [q for q in per if q < p]
            p_use = prior[-1]
        else:
            p_use = p
        jan = p.year
        if model is None or jan != last_jan:
            train = mret.loc[: (pd.Period("%d-12" % (jan - 1), freq="M") if jan > 2004 else p_use)]
            X = train.to_numpy()
            model = fit_one(X, seed=SEED)
            last_jan = jan
        X_all = mret.loc[:p_use].to_numpy()
        post = model.predict_proba(X_all.reshape(-1, 1))[-1]
        good = model.means_.ravel() > 0
        f_map[d] = float(post[good].sum())
    fs = pd.Series(f_map)
    f = fs.reindex(idx, method="ffill").fillna(0.5).to_numpy(float)

    mb = metrics(r_lb1)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    out = {"window": [LO, HI], "days": int(len(idx)), "f_mean": round(float(f.mean()), 3),
           "wS_mean": round(float(wS.mean()), 3), "n_dec": int(len(fs)),
           "base": {"cagr": round(mb[0], 2), "mdd": round(mb[1], 2), "calmar": round(mb[2], 3)}, "cells": {}}
    for nm, w_new in (("A_filter", wS * f), ("B_only", f)):
        rC0n = w_new * rS + (1.0 - w_new) * rB
        r_new = r_lb1 + 0.5 * (rC0n - r_c0)
        m = metrics(r_new)
        p = boot_p(r_new, r_lb1, idx)
        h1 = metrics(r_new[i1])[2] - metrics(r_lb1[i1])[2]
        h2 = metrics(r_new[i2])[2] - metrics(r_lb1[i2])[2]
        dcal = m[2] - mb[2]
        ok = (dcal >= THR) and (m[1] >= mb[1]) and (p <= ALPHA) and (h1 > 0) and (h2 > 0)
        out["cells"][nm] = {"wS_new_mean": round(float(w_new.mean()), 3),
                            "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
                            "dcalmar": round(dcal, 3), "dmdd": round(m[1] - mb[1], 2),
                            "p": round(p, 4), "h1": round(h1, 3), "h2": round(h2, 3), "pass": bool(ok)}
    out["verdict"] = "채택" if any(v["pass"] for v in out["cells"].values()) else "미달"
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
