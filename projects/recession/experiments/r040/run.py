"""신호 지평 3개월

사전등록 projects/recession/prereg.md ## r040.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
y를 향후 3개월 최대낙폭으로 바꾼다. r033의 6개월보다 짧다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402

month, q = C.q_series(3)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds)
out = C.evaluate(idx, ym, rma, rds, p, C.linear())
out["extra"] = {"horizon": 3}
C.save("r040", out)
