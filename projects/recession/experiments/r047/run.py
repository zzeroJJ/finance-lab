"""r047: 위기 3구간을 뺀 달만으로 r041 계좌 재계산.

사전등록 projects/recession/prereg.md ## r047.
공통 규약은 projects/recession/code/rcore.py.
뺄 구간은 결과 보기 전에 고정: 2001-03~2001-11, 2008-09~2009-12, 2020-02~2020-04.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402



DROP = [((2001, 3), (2001, 11)), ((2008, 9), (2009, 12)), ((2020, 2), (2020, 4))]

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds, start_k=C.START_K)

sel = []
for k, y in enumerate(ym):
    ky = y[0] * 12 + y[1]
    bad = False
    for (a1, b1), (a2, b2) in DROP:
        if a1 * 12 + b1 <= ky <= a2 * 12 + b2:
            bad = True
    if not bad:
        sel.append(k)
sel = np.array(sel)
out = C.evaluate(idx[sel], [ym[k] for k in sel], rma[sel], [r[sel] for r in rds], p,
                 C.linear(), block=36, seed=470047)
out["dropped_months"] = int(len(idx) - len(sel))
out["drop_ranges"] = ["2001-03~2001-11", "2008-09~2009-12", "2020-02~2020-04"]
C.save("r047", out)
