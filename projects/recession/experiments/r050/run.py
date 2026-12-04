"""r050: 방어 다리를 4종 동일가중으로.

사전등록 projects/recession/prereg.md ## r050.
공통 규약은 projects/recession/code/rcore.py.
r041과 같은 계좌·대조·판정.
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
rds = [C.ret_of(os.path.join(C.SECT, n + ".csv")) for n in ['XLP', 'XLV', 'XLU', 'XLB']]
idx, ym, rma, rds = C.window(month, p, rm, rds, start_k=C.D.mk("1999-01-01"))
out = C.evaluate(idx, ym, rma, rds, p, C.linear(), seed=500050)
C.save("r050", out)
