"""r053: 백분위 대신 확장창 z 표준화.

사전등록 projects/recession/prereg.md ## r053.
공통 규약은 projects/recession/code/rcore.py.
z = (q - 평균)/표준편차, w = clip(0.5 + 0.25 z, 0.1, 0.9).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402



month, q = C.q_series(12)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
hist = []
z = np.full(len(q), np.nan)
for i in range(len(q)):
    if np.isfinite(q[i]) and len(hist) >= 60:
        a = np.array(hist)
        sd = a.std(ddof=1)
        if sd > 0:
            z[i] = (q[i] - a.mean()) / sd
    if np.isfinite(q[i]):
        hist.append(q[i])

def wf(x):
    return np.clip(0.5 + 0.25 * x, 0.1, 0.9)

rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, z, rm, rds, start_k=C.START_K)
out = C.evaluate(idx, ym, rma, rds, z, wf, seed=530053)
out["signal"] = "expanding z of q_hat"
C.save("r053", out)
