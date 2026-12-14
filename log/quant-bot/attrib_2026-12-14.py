#!/usr/bin/env python3
"""점검 — 2배 상한 사양(LB1 1.47)의 낙폭이 어디서 오는가.

새 실험이 아니라 진단이다. 보드 곡선에서 낙폭 구간을 뽑고, 그 구간의
자산별 기여(w×r)를 일별로 합산해 가장 큰 조각을 찾는다.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "projects/quant/code/c0_lib.py").exists())
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ.setdefault("C0_END", "2026-11-30")
import c0_lib as A  # noqa: E402

BOARD = REPO / "projects/quant/knowledge/board"
cal = pd.DatetimeIndex(A.CAL)
eq = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")["LB1"]
w = pd.read_csv(BOARD / "weights_monthly.csv", parse_dates=["decision_date"])
w = w[w.book == "LB1"].set_index("decision_date")
ASSETS = ["SPX", "B10", "GOLD", "COM", "USD"]
import sleeves as S
_g = pd.Series(np.asarray(A.gold_d, float), index=cal).pct_change()
_c = S.price("spgsci_yahoo_1d.csv").reindex(cal).pct_change()
_u = S.price("dxy_yahoo_1d.csv").reindex(cal).pct_change()
R = pd.DataFrame({"SPX": pd.Series(np.asarray(A.R_SPX, float), index=cal),
                  "B10": pd.Series(np.asarray(A.R_B10, float), index=cal),
                  "GOLD": _g, "COM": _c, "USD": _u}).fillna(0.0)

# 낙폭 상위 다섯 구간
e = eq / eq.cummax() - 1
tr = e.idxmin()
# 구간 경계: 최대낙폭 다섯 개를 서로 겹치지 않게 뽑는다
episodes = []
tmp = e.copy()
for _ in range(5):
    t = tmp.idxmin()
    pk = eq.loc[:t].idxmax()
    episodes.append((str(pk.date()), str(t.date()), round(float(tmp.min()) * 100, 2)))
    tmp.loc[pk:t] = 0.0
    tmp = tmp[tmp < 0]

out = {"troughs": episodes, "contrib": {}}
for pk, t, dd in episodes:
    wi = w.reindex(pd.DatetimeIndex([pd.Timestamp(pk)]), method="ffill").iloc[0]
    seg = R.loc[pk:t]
    # 구간 시작 장부 고정으로 본 기여(근사). 일별 리밸런스가 아니므로 방향 파악용.
    contrib = {a: round(float(wi[a] * ((1 + seg[a]).prod() - 1) * 100), 2) for a in ASSETS}
    cash = round(float(wi["CASH"] * (((1 + pd.Series(0.0, index=seg.index)).prod() - 1)) * 100), 2)
    out["contrib"]["%s~%s (%.2f%%)" % (pk, t, dd)] = {"weights": {a: round(float(wi[a]), 3) for a in ASSETS},
                                                     "contrib_pct": contrib, "sum": round(sum(contrib.values()), 2)}

# 연도별 기여
yr = {}
for y, g in eq.groupby(eq.index.year):
    if len(g) < 100:
        continue
    wi = w.reindex(pd.DatetimeIndex([g.index[0]]), method="ffill").iloc[0]
    seg = R.loc[g.index[0]:g.index[-1]]
    tot = float((1 + eq.loc[g.index]).prod() ** (1) - 1) * 100 if False else (float((1 + eq.loc[g.index]).prod() - 1) * 100)
    yr[str(y)] = {"book": round(tot, 1),
                  **{a: round(float(wi[a] * ((1 + seg[a]).prod() - 1) * 100), 1) for a in ASSETS}}
out["by_year"] = yr

(HERE / "attrib_lb1.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out["troughs"], ensure_ascii=False))
for k, v in out["contrib"].items():
    print(k, v["weights"], v["contrib_pct"], "합", v["sum"])
print("2015:", yr.get("2015"), "2020:", yr.get("2020"), "2022:", yr.get("2022"))
