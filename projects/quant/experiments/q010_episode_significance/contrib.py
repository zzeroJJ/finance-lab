"""q010 부속4 — 정의에 덜 휘둘리는 귀속: 월별 기여 그 자체와 회전 비중 f.

'average book'은 11개 오프셋의 평균이라 '발동月'을 0/1로 자르면 정의에 따라
값이 흔들린다. 대신 (1) 월별 로그 기여를 그대로 쓰고, (2) 그 달 평균 회전
비중 f(주식 축소 비율)로 나눠 더한다.

실행: /home/rakazo/venv/bin/python contrib.py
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

c0s, cus, fr = [], [], []
for k in KS:
    books = Q6RUN.monthly_books(k)
    D = pd.DatetimeIndex(books["C0"].index)
    sn = [Q8R.state_new(pd.Timestamp(d)) for d in D]
    w = Q8R.cut(books["C0"], sn, BAD)
    s0 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], books["C0"], fin_mode="tb")["r"]
    s1 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], w, fin_mode="tb")["r"]
    c0s.append(s0.loc[HOLD[0]:HOLD[1]])
    cus.append(s1.loc[HOLD[0]:HOLD[1]])
    red = (books["C0"]["SPX"] - w["SPX"]) / books["C0"]["SPX"].replace(0, np.nan)
    fr.append(pd.Series(red.to_numpy(), index=D))

c0 = pd.concat(c0s, axis=1).mean(axis=1).fillna(0.0)
cu = pd.concat(cus, axis=1).mean(axis=1).fillna(0.0)
m0 = (1 + c0).resample("ME").prod() - 1
m1 = (1 + cu).resample("ME").prod() - 1
d = (np.log1p(m1) - np.log1p(m0)) * 100.0
d.index = d.index.to_period("M")

# 월별 평균 회전 비중(일별 가중 평균)
F = pd.concat(fr, axis=1).mean(axis=1)
fmon = F.groupby(F.index.to_period("M")).mean().reindex(d.index).fillna(0.0)

tot = float(d.sum())
top = d.sort_values(ascending=False).head(10)
out = {
    "months": int(len(d)),
    "total_log_pct": round(tot, 2),
    "top10": [{"month": str(i), "log_pct": round(float(v), 2), "f": round(float(fmon[i]), 3)}
              for i, v in top.items()],
    "top3_sum": round(float(top.head(3).sum()), 2),
    "top3_share_pct": round(100 * float(top.head(3).sum()) / tot, 1),
    "top10_share_pct": round(100 * float(top.sum()) / tot, 1),
    "share_of_months_f_gt0": round(100 * float((fmon > 0.02).mean()), 1),
    "splits": {},
}
for lab, m in (("f>=0.45", fmon >= 0.45), ("0.02<f<0.45", (fmon > 0.02) & (fmon < 0.45)), ("f<=0.02", fmon <= 0.02)):
    out["splits"][lab] = {"months": int(m.sum()), "sum_log_pct": round(float(d[m].sum()), 2),
                          "share_pct": round(100 * float(d[m].sum()) / tot, 1)}

# 발동月 평균 수익: f>0.5 인 달만
cut_m = fmon >= 0.45
out["strict"] = {
    "months": int(cut_m.sum()),
    "share_pct": round(100 * float(cut_m.mean()), 2),
    "c0_avg_pct": round(float(m0[m0.index.to_period("M").isin(d.index[cut_m])].mean() * 100), 3),
    "cut_avg_pct": round(float(m1[m1.index.to_period("M").isin(d.index[cut_m])].mean() * 100), 3),
    "c0_avg_nocut_pct": round(float(m0[m0.index.to_period("M").isin(d.index[~cut_m])].mean() * 100), 3),
    "cut_avg_nocut_pct": round(float(m1[m1.index.to_period("M").isin(d.index[~cut_m])].mean() * 100), 3),
}
(HERE / "contrib.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
print(json.dumps(out, ensure_ascii=False, indent=2))
