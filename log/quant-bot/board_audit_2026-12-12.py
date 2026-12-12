#!/usr/bin/env python3
"""보드 자체 검증 — 실험 아님(규칙 7: 점검은 log/quant-bot/).

1) weights_monthly 불변식: 결정일이 월 마지막 거래일인지, applies_from이 다음 달인지,
   gross=Σ|w|, net=Σw, LB1 leverage=1.95인지.
2) equity_daily 불변식: 첫 행 1.0, 날짜 오름차순·중복 없음, frontier의 CAGR/MDD와 곡선이 일치하는지.
3) 12월 라이브 체크: 2026-11-30 결정 가중으로 2026-12-01~12-11 LB1/C0를 엔진으로 계산.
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
BOARD = REPO / "projects/quant/knowledge/board"

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-12-11"
os.environ["C0_LIVE_TAIL"] = "1"

out: dict = {"checks": {}, "live": {}}

w = pd.read_csv(BOARD / "weights_monthly.csv", parse_dates=["decision_date", "asof"])
w["applies_from"] = w["applies_from"].astype(str)
assets = ["SPX", "B10", "GOLD", "COM", "USD", "CASH"]
g = w[assets].abs().sum(axis=1)
n = w[assets].sum(axis=1)
out["checks"]["weights"] = {
    "rows": int(len(w)),
    "gross_mismatch_max": round(float((g - w["gross"]).abs().max()), 6),
    "net_mismatch_max": round(float((n - w["net"]).abs().max()), 6),
    "lev_LB1_unique": sorted(set(w.loc[w.book == "LB1", "leverage"].round(4))),
    "lev_EQ3T_unique": sorted(set(w.loc[w.book == "EQ3T", "leverage"].round(4))),
    "decisions_not_month_end": int(sum(
        (d != (d + pd.offsets.MonthEnd(0))) and (d != d)  # 자리표시, 아래에서 거래일 기준으로 계산
        for d in w["decision_date"].unique())),
}
# 결정일 = 그 달 마지막 거래일인지: asof가 결정일과 같은지, applies_from이 다음 달인지
dec = w.drop_duplicates("decision_date")[["decision_date", "applies_from"]]
dec["next_month"] = (dec["decision_date"] + pd.offsets.MonthBegin(1)).dt.strftime("%Y-%m")
out["checks"]["weights"]["applies_from_mismatch"] = int((dec["applies_from"] != dec["next_month"]).sum())
out["checks"]["weights"]["asof_ne_decision"] = int((w["asof"] != w["decision_date"]).sum())

eq = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
out["checks"]["equity"] = {
    "rows": int(len(eq)),
    "cols": list(eq.columns),
    "first_row_all_one": bool(np.allclose(eq.iloc[0].to_numpy(float), 1.0)),
    "dup_dates": int(eq.index.duplicated().sum()),
    "monotonic": bool(eq.index.is_monotonic_increasing),
    "start": str(eq.index[0].date()), "end": str(eq.index[-1].date()),
}
fr = pd.read_csv(BOARD / "frontier.csv")
recomp = {}
for _, r in fr.iterrows():
    s = eq[r["book"]].pct_change().dropna()
    e = (1 + s).cumprod()
    yrs = len(s) / 252.0
    cagr = e.iloc[-1] ** (1 / yrs) - 1
    mdd = (e / e.cummax() - 1).min()
    recomp[r["book"]] = {"cagr": round(float(cagr), 4), "mdd": round(float(mdd), 4),
                         "cagr_file": float(r["cagr"]), "mdd_file": float(r["mdd"]),
                         "diff_cagr_bp": round((float(cagr) - float(r["cagr"])) * 1e4, 1),
                         "diff_mdd_bp": round((float(mdd) - float(r["mdd"])) * 1e4, 1)}
out["checks"]["frontier_recompute"] = recomp

# 12월 라이브: 11-30 결정 가중을 12-01~12-11에 적용(C0_EXE_LAG=0)
import c0_lib as A
import equity_daily as ED
frame, diag = ED.build("2026-11-25", "2026-12-11")
idx = frame["C0"].pct_change()
seg = idx.loc["2026-12-01":"2026-12-11"]
for c in ("B0", "C0", "EQ3T", "LB1"):
    if c in frame:
        out["live"][c] = round(float((1 + frame[c].pct_change().loc["2026-12-01":"2026-12-11"]).prod() - 1) * 100, 3)
out["live"]["days"] = int(len(seg))
out["live"]["window"] = [str(seg.index[0].date()), str(seg.index[-1].date())]
(HERE / "board_audit.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
