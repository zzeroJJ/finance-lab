"""q011 진단 — 조건화 판이 CUT50을 이기는지(사전등록 판정 대상 아님), 2022 이후 구간 확인.

실행: /home/rakazo/venv/bin/python diag.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
import c0_books as BOOKS  # noqa: E402

spec = importlib.util.spec_from_file_location("q8run", REPO / "projects/quant/experiments/q008_asof_splice_repair/run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)
A, KS, HOLD, BAD = Q8R.A, Q8R.KS, Q8R.HOLD, Q8R.BAD

spec2 = importlib.util.spec_from_file_location("q11run", HERE / "run.py")
R = importlib.util.module_from_spec(spec2)
sys.modules["q11run"] = R
spec2.loader.exec_module(R)

W = 24
per_k = {"c0": {}, "cut": {}, "cond": {}}
for k in KS:
    b = BOOKS.monthly_books(k)
    D = pd.DatetimeIndex(b["C0"].index)
    st = [Q8R.state_new(pd.Timestamp(d)) for d in D]
    corr = R.corr_series(b["m"], W, D)
    w, _, _ = R.cut_gated(b["C0"], st, corr)
    per_k["c0"][k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
    per_k["cut"][k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], Q8R.cut(b["C0"], st, BAD), fin_mode="tb")["r"]
    per_k["cond"][k] = A.simulate(BOOKS.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"]

s = {t: R.avg_series(per_k[t]) for t in per_k}
x0 = s["c0"].loc[HOLD[0]:HOLD[1]].fillna(0.0)
xc = s["cut"].loc[HOLD[0]:HOLD[1]].fillna(0.0)
xd = s["cond"].loc[HOLD[0]:HOLD[1]].fillna(0.0)

# ---- 부트스트랩: 조건화 대 CUT50
rng = np.random.default_rng(R.SEED)
T = len(xc)
B = 2000
res = {}
for L in (21, 63, 126, 252):
    nblk = int(np.ceil(T / L))
    dC = np.empty(B)
    dM = np.empty(B)
    a = xc.to_numpy()
    bb = xd.to_numpy()
    for i in range(B):
        st0 = rng.integers(0, T - L + 1, nblk)
        idx = np.concatenate([np.arange(t, t + L) for t in st0])[:T]
        dC[i] = R.cagr_of(bb[idx]) - R.cagr_of(a[idx])
        dM[i] = R.mdd_of(bb[idx]) - R.mdd_of(a[idx])
    res[f"L{L}"] = {"p_dcagr_le0": round(float((dC <= 0).mean()), 4),
                    "p_dmdd_le0": round(float((dM <= 0).mean()), 4),
                    "d_cagr_mean": round(float(dC.mean()), 3),
                    "d_cagr_sd": round(float(dC.std(ddof=1)), 3),
                    "ci90": [round(float(np.percentile(dC, 5)), 3), round(float(np.percentile(dC, 95)), 3)]}

# ---- 연도별
yr = {}
for y in range(2008, 2027):
    row = {}
    for t in ("c0", "cut", "cond"):
        x = s[t][(s[t].index >= f"{y}-01-01") & (s[t].index <= f"{y}-12-31")].fillna(0.0)
        row[t] = round(float(np.prod(1.0 + x) - 1.0) * 100, 2) if len(x) else None
    yr[str(y)] = row

out = {"W": W, "cond_vs_cut_bootstrap": res,
       "cagr": {t: R.metrics(s[t])["cagr"] for t in s},
       "mdd": {t: R.metrics(s[t])["mdd"] for t in s},
       "yearly_pct": yr}
(HERE / "diag.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
