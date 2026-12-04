"""r054: 신호를 t-2월 말로 늦춘 판본.

사전등록 projects/recession/prereg.md ## r054.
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
rds = [C.ret_of(os.path.join(C.SECT, n + ".csv")) for n in ['XLP', 'XLV']]
idx, ym, rma, rds = C.window(month, p, rm, rds, lag=2, start_k=C.D.mk("1999-01-01"))
out = C.evaluate(idx, ym, rma, rds, p, C.linear(), lag=2, seed=540054)
C.save("r054", out)
