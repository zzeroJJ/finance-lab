"""q010 부속 — 월별 TB 초과 Sharpe 기준 DSR( q008 정의와 같은 척도) + 월 창 재확인.

실행: /home/rakazo/venv/bin/python dsr_monthly.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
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


def m_sharpe(r: pd.Series, tb: pd.Series) -> tuple[float, int]:
    mr = (1.0 + r).resample("ME").prod() - 1.0
    tbm = tb.resample("ME").sum()
    ex = (mr - tbm.reindex(mr.index).fillna(0.0)).dropna()
    return float(ex.mean() / ex.std() * np.sqrt(12)), int(len(ex))


c0s, cus, sr_trials = [], [], []
bad_months = None
for k in KS:
    books = Q6RUN.monthly_books(k)
    D = pd.DatetimeIndex(books["C0"].index)
    sn = [Q8R.state_new(pd.Timestamp(d)) for d in D]
    w = Q8R.cut(books["C0"], sn, BAD)
    s0 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], books["C0"], fin_mode="tb")["r"].loc[HOLD[0]:HOLD[1]]
    s1 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"].loc[HOLD[0]:HOLD[1]]
    c0s.append(s0)
    cus.append(s1)
    sr_trials.append(m_sharpe(s1, A.R_TB.loc[HOLD[0]:HOLD[1]])[0])
    st = [Q8R.state_new(pd.Timestamp(d)) for d in D]
    df = pd.DataFrame({"bad": [s in BAD if s is not None else False for s in st]}, index=D)
    bm = df["bad"].groupby(df.index.to_period("M")).max()
    bad_months = bm if bad_months is None else bad_months + bm
    if k == KS[0]:
        mon_idx = bm.index

c0 = pd.concat(c0s, axis=1).mean(axis=1).fillna(0.0)
cu = pd.concat(cus, axis=1).mean(axis=1).fillna(0.0)
sr_c, n_m = m_sharpe(cu, A.R_TB.loc[HOLD[0]:HOLD[1]])
sr_0, _ = m_sharpe(c0, A.R_TB.loc[HOLD[0]:HOLD[1]])

# 월 창: 1990-01~2026-08 로 제한해 다시 센다
mb = (bad_months >= (len(KS) / 2))
sel = [i for i in mon_idx if "1990-01" <= str(i) <= "2026-08"]
nb = int(sum(bool(mb[i]) for i in sel))
win = {"months_window": len(sel), "bad_months_window": nb,
       "bad_share_pct": round(100 * nb / len(sel), 2),
       "months_all": int(len(mon_idx)), "bad_months_all": int(mb.sum())}

from math import erf, sqrt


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


ex = ((1.0 + cu).resample("ME").prod() - 1.0) - A.R_TB.loc[HOLD[0]:HOLD[1]].resample("ME").sum().reindex(
    ((1.0 + cu).resample("ME").prod() - 1.0).index).fillna(0.0)
ex = ex.dropna()
sr_d = float(ex.mean() / ex.std())
g3 = float(ex.skew())
g4 = float(ex.kurtosis() + 3.0)
var_sr = float(np.var(sr_trials, ddof=1))
T = len(ex)
gam = 0.5772156649
dsr = {}
for N in (1, 11, 25, 100):
    z = (1 - gam) * PhiInv(1 - 1.0 / N) + gam * PhiInv(1 - 1.0 / (N * np.e))
    sr0 = sqrt(var_sr) * z if N > 1 else 0.0
    den = sqrt(max(1e-12, 1 - g3 * sr_d + (g4 - 1) / 4 * sr_d ** 2))
    dsr[f"N{N}"] = round(Phi((sr_d - sr0) * sqrt(T - 1) / den), 3)

out = {"window_recount": win, "sharpe_monthly_excess": {"c0": round(sr_0, 3), "cut": round(sr_c, 3)},
       "trials_ann_sr": [round(s, 3) for s in sr_trials], "trial_sd": round(sqrt(var_sr), 4),
       "months": T, "skew": round(g3, 3), "kurt": round(g4, 3), "dsr_by_N": dsr}
(HERE / "dsr_monthly.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
