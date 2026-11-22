"""q054 §4 확인용 점검 — 규약 B에서 고정 배율 1.5와 2.086 비교(혼합 비용 0).

새 실험 아님. q053의 기준선과 같은 조건에서 배율만 바꾼 값.
"""
import sys
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q053_recount_q050"))

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402
import q050_mod as Q50  # noqa: E402
import run as Q53  # noqa: E402

A.COST_BPS = 0.0
tb = S.tb_month()
M = Q53.mix_eq3t_b(tb)
M = M[(M.index >= pd.Period("2004-01", "M")) & (M.index <= pd.Period("2026-08", "M"))]

for L in (1.0, 1.25, 1.5, 1.75, 2.0, 2.086):
    r = Q50.lev_ret(M, pd.Series(float(L), index=M.index), tb)
    s = Q50.stats(r, tb)
    print(L, s["cagr"], s["mdd"], s["sharpe"])
