"""신호에 VIX를 더한 판본 (증분 확인)

사전등록 projects/recession/prereg.md ## r039.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
q̂에 VIX 수준을 특징으로 더한다. 같은 계좌 규칙으로 비교한다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402

month, q = C.q_series(12, with_vix=True)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds)
out = C.evaluate(idx, ym, rma, rds, p, C.linear())
out["extra"] = {"signal": "base + vix"}
C.save("r039", out)
