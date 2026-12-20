#!/usr/bin/env python3
"""q226 — 은행 대출기준 긴축 강도(SLOOS DRTSCILM 확장창 z)가 높을 때 LB1A 노출을 연속 축소하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q226_bank_standards_gate (커밋 dfb278f8).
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
KAPPAS = (0.25, 0.50)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
MIN_Q = 8
LAG_DAYS = 135
BOARD = REPO / "projects/quant/knowledge/board"
RAW = REPO / "data/raw"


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


def main():
    eqd = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    eqd = eqd.loc[LO:HI]
    idx = pd.DatetimeIndex(eqd.index)
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_lb1a)

    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = eqd[c].pct_change().fillna(0.0).to_numpy(float)
        m = metrics(rr)
        board[c] = [round(m[0], 2), round(m[1], 2)]

    # DRTSCILM 분기 관측값
    d = pd.read_csv(RAW / "drtscilm_fred_q.csv", parse_dates=["observation_date"])
    d = d.dropna(subset=["DRTSCILM"]).sort_values("observation_date").reset_index(drop=True)
    x = d["DRTSCILM"].to_numpy(float)
    obs = pd.DatetimeIndex(d["observation_date"])

    # 확장창 표준화: q 이전 분기만(최소 8개)
    z = np.full(len(x), np.nan)
    for i in range(MIN_Q, len(x)):
        prev = x[:i]
        sd = float(np.std(prev, ddof=1))
        if sd > 0:
            z[i] = (x[i] - float(np.mean(prev))) / sd
    f_q = np.clip(z, 0.0, 2.0) / 2.0
    avail = obs + pd.Timedelta(days=LAG_DAYS)

    # 일별 f: 결정일 t에 t까지 쓸 수 있는 최신 분기 값
    fdec = pd.Series(np.nan, index=idx)
    av = avail.to_numpy()
    for i, dt in enumerate(idx):
        j = int(np.searchsorted(av, np.datetime64(dt), side="right")) - 1
        if j >= 0 and np.isfinite(f_q[j]):
            fdec.iloc[i] = float(f_q[j])
    fdec = fdec.ffill().fillna(0.0)
    # 적용은 다음 거래일부터: f_prev[t] = fdec[t-1]
    f_prev = fdec.shift(1).fillna(0.0).to_numpy(float)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_lb1a[i1]), metrics(r_lb1a[i2])

    variants = {}
    any_pass = False
    for k in KAPPAS:
        e = 1.0 - k * f_prev
        r_var = r_lb1a * e
        v = metrics(r_var)
        v1, v2 = metrics(r_var[i1]), metrics(r_var[i2])
        d1 = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2 = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)
        ok2 = bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        # 5bp 감독: 노출 변화 |Δe|에 5bp
        de = np.abs(np.diff(e, prepend=e[0]))
        cost = np.zeros_like(r_var)
        cost[1:] = de[:-1] * COST_BP / 1e4
        mc = metrics(r_var - cost)

        yrs = idx.year.to_numpy()
        yearly = {}
        for y in (2008, 2015, 2020, 2022, 2023):
            mk = yrs == y
            yearly[str(y)] = [round(float(np.prod(1.0 + r_var[mk]) - 1.0) * 100.0, 2),
                              round(float(np.prod(1.0 + r_lb1a[mk]) - 1.0) * 100.0, 2)]

        variants[f"kappa_{k:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "mdd_span": mdd_span(r_var, idx),
            "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
            "turn_per_yr": round(float(de.mean() * 252), 2),
            "mean_exposure": round(float(e.mean()), 4),
            "min_exposure": round(float(e.min()), 4),
            "yearly_cand_minus_base": yearly,
            "pass": ok,
        }

    # 자기검정: kappa=0
    self_maxdiff = float(np.max(np.abs(r_lb1a * (1.0 - 0.0 * f_prev) - r_lb1a)))

    # 진단: 일별 f 분포, 월말 결정값, 에피소드
    me_mask = pd.Series(idx, index=idx).groupby([idx.year, idx.month]).transform("max").to_numpy()
    me_mask = (idx.to_numpy() == me_mask)
    f_me = fdec.to_numpy()[me_mask]
    f_arr = fdec.to_numpy()
    episodes = int(np.sum((f_arr > 1e-12) & (np.concatenate([[0.0], f_arr[:-1]]) <= 1e-12)))
    key_dates = ["2008-10-15", "2015-08-24", "2020-03-23", "2022-10-12", "2023-07-03"]
    at = {}
    for kd in key_dates:
        ts = pd.Timestamp(kd)
        j = int(idx.searchsorted(ts, side="right")) - 1
        at[kd] = {"f_dec": round(float(fdec.iloc[j]), 3), "f_prev": round(float(f_prev[j]), 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_lb1a, idx)},
        "f_stats_daily": {"mean": round(float(f_arr.mean()), 3),
                          "share_gt0": round(float((f_arr > 1e-12).mean()), 3),
                          "max": round(float(f_arr.max()), 3)},
        "f_stats_month_end": {"n": int(len(f_me)), "mean": round(float(np.nanmean(f_me)), 3),
                              "share_gt0": round(float((f_me > 1e-12).mean()), 3),
                              "max": round(float(np.nanmax(f_me)), 3)},
        "episodes": episodes,
        "z_max": round(float(np.nanmax(z)), 3),
        "key_dates": at,
        "self_test_max_diff": self_maxdiff,
        "variants": variants,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
