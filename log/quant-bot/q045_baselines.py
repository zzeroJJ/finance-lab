"""q045 부표 — 같은 창(1993-02~2026-08)의 B0·B1 기준선."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent.parent / "projects/quant"
sys.path.insert(0, str(EXP / "code"))
sys.path.insert(0, str(EXP / "lib"))
sys.path.insert(0, str(EXP / "experiments/q045_intraday_reversion"))

import c0_books as Q6B  # noqa: E402
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402
import run as Q45  # noqa: E402

A.COST_BPS = 5.0
tb = S.tb_month()
b = Q6B.monthly_books(0)
D0 = pd.DatetimeIndex(b["m"]["D"])
out = {}
for nm, w in (("B0", {"SPX": 1.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
    tgt = pd.DataFrame(w, index=D0).fillna(0.0)
    r = A.simulate(Q6B.ASSETS[list(w)], tgt, fin_mode="tb")["r"]
    r = S.mret_daily(r)
    if isinstance(r.index, pd.PeriodIndex):
        r = r.copy()
        r.index = r.index.to_timestamp()
    out[nm] = Q45.metrics_m(r, tb)
    print(nm, out[nm], flush=True)

p = HERE / "q045_baselines.json"
p.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved", p)
