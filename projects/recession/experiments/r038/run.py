"""공격 다리를 러셀2000으로 (소형주 순환)

사전등록 projects/recession/prereg.md ## r038.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
시장 다리를 SPY에서 러셀2000으로 바꾼다. 방어 다리는 XLP.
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
rm = C.ret_of(os.path.join(C.RAW, "russell2000_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds)
out = C.evaluate(idx, ym, rma, rds, p, C.linear())
out["extra"] = {"market": "russell2000"}
C.save("r038", out)
