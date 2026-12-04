"""비용 2배 (편도 20bp)에서 같은 규칙

사전등록 projects/recession/prereg.md ## r037.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
거래비용만 편도 20bp로 올린다. 회전율이 0.02/월이라 효과가 작아야 한다.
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
out = C.evaluate(idx, ym, rma, rds, p, C.linear(), cost=0.2)
out["extra"] = {"cost": 0.2}
C.save("r037", out)
