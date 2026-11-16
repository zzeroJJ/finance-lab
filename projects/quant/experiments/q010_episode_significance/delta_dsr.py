"""q010 부속2 — 발동月 정의 재확인(가중치 기준) + ΔSharpe 시계열 DSR.

발동月을 '결정일이 속한 달'이 아니라 '가중치가 실제로 잘린 달'로 센다.
DSR은 수준 Sharpe가 아니라 차분(Δ) 계열에 건다. 수준은 C0 자체가 표본 내
미국 주식이라 무의미하게 1.0이 나온다.

실행: /home/rakazo/venv/bin/python delta_dsr.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from math import erf, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
Q8 = HERE.parent / "q008_asof_splice_repair"
spec = importlib.util.spec_from_file_location("q8run", Q8 / "run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)  # type: ignore[union-attr]
A, Q6RUN, HOLD, BAD = Q8R.A, Q8R.Q6RUN, Q8R.HOLD, Q8R.BAD
KS = A.KS


def Phi(z: float) -> float:
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))


def PhiInv(p: float) -> float:
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if Phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


cut_months, diffs, diff_trials = set(), [], []
for k in KS:
    books = Q6RUN.monthly_books(k)
    D = pd.DatetimeIndex(books["C0"].index)
    sn = [Q8R.state_new(pd.Timestamp(d)) for d in D]
    w = Q8R.cut(books["C0"], sn, BAD)
    # 가중치가 실제로 바뀐 행 = 그 노출 달
    chg = (w["SPX"] - books["C0"]["SPX"]).abs() > 1e-12
    for d in D[chg.to_numpy()]:
        cut_months.add(str(pd.Timestamp(d).to_period("M")))
    tb = A.R_TB.loc[HOLD[0]:HOLD[1]]
    e0 = ((1 + A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], books["C0"], fin_mode="tb")["r"]
           .loc[HOLD[0]:HOLD[1]]).resample("ME").prod() - 1.0)
    e1 = ((1 + A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"]
           .loc[HOLD[0]:HOLD[1]]).resample("ME").prod() - 1.0)
    tbm = tb.resample("ME").sum().reindex(e0.index).fillna(0.0)
    d = (e1 - tbm) - (e0 - tbm)
    diffs.append(d)
    diff_trials.append(float(d.mean() / d.std() * np.sqrt(12)))

dd = pd.concat(diffs, axis=1).mean(axis=1).dropna()
sr = float(dd.mean() / dd.std())
g3, g4 = float(dd.skew()), float(dd.kurtosis() + 3.0)
T = len(dd)
var_sr = float(np.var(diff_trials, ddof=1))
gam = 0.5772156649
dsr = {}
for N in (1, 11, 25, 100):
    z = (1 - gam) * PhiInv(1 - 1.0 / N) + gam * PhiInv(1 - 1.0 / (N * np.e))
    sr0 = sqrt(var_sr) * z if N > 1 else 0.0
    den = sqrt(max(1e-12, 1 - g3 * sr + (g4 - 1) / 4 * sr ** 2))
    dsr[f"N{N}"] = round(Phi((sr - sr0) * sqrt(T - 1) / den), 3)

m_all = sorted(cut_months)
in_win = [m for m in m_all if "1990-01" <= m <= "2026-08"]
out = {
    "cut_months_window": len(in_win),
    "cut_months_all": len(m_all),
    "window_months": 440,
    "cut_share_pct": round(100 * len(in_win) / 440, 2),
    "first_cut_month": m_all[0] if m_all else None,
    "pre_1990_months": [m for m in m_all if m < "1990-01"],
    "delta": {"sr_ann": round(sr * np.sqrt(12), 3), "months": T, "skew": round(g3, 3),
              "kurt": round(g4, 3), "trial_sd_ann": round(sqrt(var_sr), 4),
              "trials": [round(x, 3) for x in diff_trials], "dsr_by_N": dsr},
}
(HERE / "delta_dsr.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
