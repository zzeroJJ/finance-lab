"""방어 비중 매핑을 3단 계단으로 (비선형성)

사전등록 projects/recession/prereg.md ## r036.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
p<.40 이면 .15, .40~.70 이면 .50, .70 이상이면 .85. 연속 비례 대신 계단.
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
out = C.evaluate(idx, ym, rma, rds, p, C.step())
out["extra"] = {"mapping": "step .15/.50/.85 at .40/.70"}
C.save("r036", out)
