"""r051: 방어 다리를 TLT로 (채권 대피, 주식 노출 축소 없음).

사전등록 projects/recession/prereg.md ## r051.
공통 규약은 projects/recession/code/rcore.py.
방어 다리 TLT 조정종가, 공격 다리 SPY. 창은 TLT 시작에 맞춘다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402



month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.RAW, "tlt_yahoo_1d.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds, start_k=C.D.mk("2003-01-01"))
out = C.evaluate(idx, ym, rma, rds, p, C.linear(), seed=510051)
out["leg"] = "TLT"
C.save("r051", out)
