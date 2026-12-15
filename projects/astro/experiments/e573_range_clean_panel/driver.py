"""e573 — 고저 오염(H==L>5%) 시장을 뺀 10지수에서 세 축의 고저 범위를 다시 잰다.

e571 감사에서 H==L 비율이 높은 시장을 뺐다: axjo 21.7%, n225 17.8%, gdaxi 15.2%, sti 11.4%, hsi 5.8%.
남은 10시장: aex·bsesn·bvsp·fchi·ftse·gsptse·ibex·ks11·ssmi·twii.

y = 100*ln(High/Low) (%), 시장×연도 고정효과 회귀의 mask 계수 f.
mask_reopen ⟺ 직전 관측까지 간격 2일 또는 4~10일
mask_eve    ⟺ 다음 관측까지 간격 2일 또는 4~10일
mask_fomc   ⟺ 결정일 d 가 (직전 관측일, date_t]

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력하고 f 점값을 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data/raw/e307_idx15_20261113"
FOMC = ROOT / "data/raw/fomc_dates_1936_2026_20261119/fomc_dates.csv"

SYMS = ["aex", "bsesn", "bvsp", "fchi", "ftse", "gsptse", "ibex", "ks11", "ssmi", "twii"]
EXCLUDED = ["axjo", "gdaxi", "hsi", "n225", "sti"]
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
DELTA = 0.1000
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 573001
GAP_LO, GAP_HI = 4, 10


def decisions():
    d = pd.read_csv(FOMC)
    col = "date" if "date" in d.columns else d.columns[0]
    d["d"] = pd.to_datetime(d[col])
    if "kind" in d.columns:
        d = d[d["kind"].astype(str).str.lower().str.startswith("sched")]
    return np.sort(d["d"].to_numpy(dtype="datetime64[D]").astype(np.int64))


def load(sym):
    d = pd.read_csv(BUNDLE / f"{sym}.csv", parse_dates=["Date"])[["Date", "High", "Low"]].dropna()
    d = d.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    x = d["Date"].to_numpy(dtype="datetime64[D]").astype(np.int64)
    hi, lo = d["High"].to_numpy(float), d["Low"].to_numpy(float)
    y = 100.0 * np.log(hi / lo)
    gap = np.full(len(x), 9999, int)
    gap[1:] = np.diff(x)
    nd = np.full(len(x), 9999, int)
    nd[:-1] = np.diff(x)
    reopen = (gap == 2) | ((gap >= GAP_LO) & (gap <= GAP_HI))
    eve = (nd == 2) | ((nd >= GAP_LO) & (nd <= GAP_HI))
    k = (d["Date"] >= START) & (d["Date"] <= END) & np.isfinite(y) & (hi > 0) & (lo > 0)
    return d["Date"].to_numpy(), y, reopen, eve, x, k


def build():
    dec = decisions()
    rows = []
    for s in SYMS:
        dt, y, ro, ev, x, k = load(s)
        idx = np.searchsorted(dec, x - 1, side="right")
        hit = idx < len(dec)
        fm = np.zeros(len(x), bool)
        fm[hit] = dec[idx[hit]] <= x[hit]
        rows.append(pd.DataFrame({"sym": s, "date": dt, "y": y, "reopen": ro, "eve": ev, "fomc": fm})[k])
    P = pd.concat(rows, ignore_index=True)
    P["cell"] = P["sym"] + "_" + pd.to_datetime(P["date"]).dt.year.astype(str)
    P["y"] = P["y"] - P.groupby("cell")["y"].transform("mean")
    return P


def f_stat(P, col):
    a = P.loc[P[col], "y"].to_numpy()
    b = P.loc[~P[col], "y"].to_numpy()
    return float(a.mean() - b.mean()), len(a), len(b)


def boot(P, col, Bn, seed, block=BLOCK):
    dates = P["date"].to_numpy()
    uq = np.unique(dates)
    nD = len(uq)
    idxs = {d: np.where(dates == d)[0] for d in uq}
    y = P["y"].to_numpy()
    m = P[col].to_numpy(bool)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(nD / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, nD, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % nD).ravel()[:nD]
        sel = np.concatenate([idxs[uq[j]] for j in ii])
        yy, mm = y[sel], m[sel]
        out[i] = yy[mm].mean() - yy[~mm].mean() if mm.sum() > 1 and (~mm).sum() > 1 else np.nan
    return out[~np.isnan(out)]


def main(mode="main"):
    P = build()
    res = {"experiment": "e573_range_clean_panel", "markets": SYMS, "excluded": EXCLUDED,
           "window": [START, END], "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "cells_total": int(P["cell"].nunique())}
    cells = {}
    for nm, col in (("REOPEN", "reopen"), ("EVE", "eve"), ("FOMC", "fomc")):
        f, n1, n0 = f_stat(P, col)
        v = boot(P, col, 400 if mode == "power" else B, SEED_B)
        se = float(v.std(ddof=1))
        c = {"mask_rows": n1, "share": round(n1 / len(P), 4), "se": round(se, 4),
             "mde": round(K_MDE * se, 4), "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}
        if mode != "power":
            p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
            pre, post = P[P["date"] < np.datetime64(HALF)], P[P["date"] >= np.datetime64(HALF)]
            c.update({"f": round(f, 4), "p_boot": p,
                      "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
                      "half1": round(f_stat(pre, col)[0], 4), "half2": round(f_stat(post, col)[0], 4)})
        cells[nm] = c
    res["cells"] = cells
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def sens():
    P = build()
    out = {}
    for nm, col in (("REOPEN", "reopen"), ("EVE", "eve"), ("FOMC", "fomc")):
        out[nm] = {"2010plus": round(f_stat(P[P["date"] >= np.datetime64("2010-01-01")], col)[0], 4),
                   "per_market": {s: round(f_stat(P[P["sym"] == s], col)[0], 4) for s in SYMS}}
    return out


def selftest():
    P = build()
    out = {"rows": int(len(P)), "cells": int(P["cell"].nunique())}
    out["a_center"] = float(P.groupby("cell")["y"].mean().abs().max())
    out["b_masks"] = {c: int(P[c].sum()) for c in ("reopen", "eve", "fomc")}
    Q = P.copy()
    Q.loc[Q["fomc"], "y"] += 0.5
    out["c_inject"] = round(f_stat(Q, "fomc")[0] - f_stat(P, "fomc")[0], 6)
    out["d_bit"] = bool(np.array_equal(boot(P, "fomc", 5, SEED_B), boot(P, "fomc", 5, SEED_B)))
    out["e_nan"] = int(P["y"].isna().sum())
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": lambda: main("power"), "sens": lambda: print(json.dumps(sens(), indent=1, ensure_ascii=False)),
     "selftest": selftest, "main": main}[mode]()
