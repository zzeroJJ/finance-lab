"""방어 비중 상한 0.50 (보수 판본)

사전등록 projects/recession/prereg.md ## r042.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
w = clip(0.25 + 0.5*(p-0.5), 0.05, 0.50). 절반까지만 방어로 돌린다.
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
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds)
out = C.evaluate(idx, ym, rma, rds, p, C.linear(center=0.25, slope=0.5, lo=0.05, hi=0.50))
out["extra"] = {"cap": 0.50}
C.save("r042", out)
