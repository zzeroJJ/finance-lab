"""q010 부속3 — 귀속 문서(2026-11-16) 수치 재계산.

앞 문서는 '발동月'을 결정일이 든 달로 센 것으로 보이고 그 값(77개월)이
가중치 기준(95개월)과도, 결정일 기준(52개월)과도 맞지 않는다. 여기서는
'가중치가 실제로 잘린 달'을 발동月로 고정하고 §2 수치를 다시 낸다.

실행: /home/rakazo/venv/bin/python attr_recount.py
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
A, Q6RUN, HOLD, BAD = Q8R.A, Q6RUN if False else Q8R.Q6RUN, Q8R.HOLD, Q8R.BAD
KS = A.KS

spx, tb, c0r, cur, flags = [], [], [], [], None
for k in KS:
    books = Q6RUN.monthly_books(k)
    D = pd.DatetimeIndex(books["C0"].index)
    sn = [Q8R.state_new(pd.Timestamp(d)) for d in D]
    w = Q8R.cut(books["C0"], sn, BAD)
    chg = ((w["SPX"] - books["C0"]["SPX"]).abs() > 1e-12).to_numpy()
    # 결정일 D 의 가중치는 D+1 에 실행되므로 노출 달은 다음 달이다
    nxt_m = pd.PeriodIndex(pd.DatetimeIndex(D) + pd.Timedelta(days=1), freq="M")
    m = pd.Series(chg, index=nxt_m).groupby(nxt_m).max()
    flags = m.astype(int) if flags is None else flags.add(m.astype(int), fill_value=0)
    c0r.append(A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], books["C0"], fin_mode="tb")["r"])
    cur.append(A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"])

c0 = pd.concat(c0r, axis=1).mean(axis=1).fillna(0.0).loc[HOLD[0]:HOLD[1]]
cu = pd.concat(cur, axis=1).mean(axis=1).fillna(0.0).loc[HOLD[0]:HOLD[1]]
m0 = (1 + c0).resample("ME").prod() - 1
m1 = (1 + cu).resample("ME").prod() - 1
diff = np.log1p(m1) - np.log1p(m0)
ms = m1.index.to_period("M")
diff.index = ms
f = (flags.reindex(ms).fillna(0) >= 6)

tb_m = ((1 + A.R_TB.loc[HOLD[0]:HOLD[1]]).resample("ME").prod() - 1)
sb = ((1 + A.R_SPX.loc[HOLD[0]:HOLD[1]]).resample("ME").prod() - 1)

inw = (ms >= pd.Period("1990-01", "M")) & (ms <= pd.Period("2026-08", "M"))
fb = f[inw]
res = {
    "months": int(inw.sum()),
    "cut_months": int(fb.sum()),
    "cut_share_pct": round(100 * fb.sum() / inw.sum(), 2),
    "cut_avg_c0_pct": round(float(m0[(ms >= pd.Period("1990-01", "M"))][fb.values].mean() * 100), 3),
    "cut_avg_cut_pct": round(float(m1[(ms >= pd.Period("1990-01", "M"))][fb.values].mean() * 100), 3),
    "nocut_avg_c0_pct": round(float(m0[(ms >= pd.Period("1990-01", "M"))][~fb.values].mean() * 100), 3),
    "nocut_avg_cut_pct": round(float(m1[(ms >= pd.Period("1990-01", "M"))][~fb.values].mean() * 100), 3),
    "sum_log_diff_pct": round(float(diff[inw].sum() * 100), 2),
}
if sb is not None:
    sbi = sb[(ms >= pd.Period("1990-01", "M"))]
    hit = (tb_m.reindex(sbi.index).fillna(0) > sbi).to_numpy()
    res["bond_beats_stock_cut_pct"] = round(100 * float(hit[fb.values].mean()), 1)
    res["bond_beats_stock_nocut_pct"] = round(100 * float(hit[~fb.values].mean()), 1)
    res["exc_cut_pct_per_month"] = round(float((tb_m.reindex(sbi.index) - sbi)[fb.values].mean() * 100), 2)
    res["exc_nocut_pct_per_month"] = round(float((tb_m.reindex(sbi.index) - sbi)[~fb.values].mean() * 100), 2)

# 발동 구간(연속 런) 수와 상위 기여
runs, cur_run = [], []
for per, fl in zip(ms, f):
    if fl:
        cur_run.append(per)
    elif cur_run:
        runs.append(cur_run)
        cur_run = []
if cur_run:
    runs.append(cur_run)
ep = []
for run in runs:
    ep.append({"from": str(run[0]), "to": str(run[-1]), "months": len(run),
               "log_pct": round(float(diff.reindex(run).sum() * 100), 2)})
ep.sort(key=lambda x: -x["log_pct"])
res["episodes"] = len(runs)
res["top"] = ep[:8]
res["top8_sum"] = round(sum(e["log_pct"] for e in ep[:8]), 2)
res["top8_share_of_total_pct"] = round(100 * res["top8_sum"] / res["sum_log_diff_pct"], 1)

(HERE / "attr_recount.json").write_text(json.dumps(res, ensure_ascii=False, indent=2))
print(json.dumps(res, ensure_ascii=False, indent=2))
