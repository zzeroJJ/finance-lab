"""방어 다리를 XLP와 XLV 평균으로

사전등록 projects/recession/prereg.md ## r041.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
한 업종 선택 편향을 줄이려고 두 다리를 같은 비중으로 섞는다.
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
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds)
out = C.evaluate(idx, ym, rma, rds, p, C.linear())
out["extra"] = {"legs": ["XLP", "XLV"]}
C.save("r041", out)
