"""q055 부기: 측정 창(2010-01~2026-08)에서 정적 후보들의 성과. 판정에 쓰지 않는다."""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import run as R  # noqa: E402

tb = R.S.tb_month()
c0, g, t, rp = R.cards(tb)
mx = R.mix(c0, g, t, rp)

cands = {}
for L in (1.0, 1.5, 3.0):
    cands[f"C0_L{L:g}"] = R.lev(c0, L, tb)
for L in (1.0, 1.5, 2.086, 3.0):
    cands[f"EQ3T_L{L:g}"] = R.lev(mx["EQ3T"], L, tb)
for L in (1.0, 1.5, 2.086, 3.0):
    cands[f"LB1_L{L:g}"] = R.lev(mx["LB1"], L, tb)
cands["RP_L1.5"] = R.lev(mx["RP"], 1.5, tb)

wlo, whi = pd.Period("2010-01", "M"), pd.Period("2026-08", "M")
rows = []
for k, v in cands.items():
    w = v[(v.index >= wlo) & (v.index <= whi)].dropna()
    s = R.stats(w, tb)
    rows.append((k, s.get("cagr"), s.get("mdd"), s.get("sharpe"), s.get("vol")))
rows.sort(key=lambda x: -(x[3] or -9))

print("정적 후보 (2010-01~2026-08, 200개월, 끝 2026-08-31)")
for r in rows:
    print(f"{r[0]:>10}  CAGR {r[1]:>6}  MDD {r[2]:>7}  Sharpe {r[3]:>6}  vol {r[4]}")
