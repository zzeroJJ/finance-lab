"""r049: r019 이평선 신호로 같은 방어 교체 계좌 (신호 독립성).

사전등록 projects/recession/prereg.md ## r049.
공통 규약은 projects/recession/code/rcore.py.
w = clip(0.5 - f/20, 0.1, 0.9), f = 100*ln(P/SMA10).
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402



MA = 10

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))

# SPY 조정종가 월말 → f = 100*ln(P/SMA10)
last = {}
with open(os.path.join(C.RAW, "spy_yahoo_1d.csv"), encoding="utf-8") as fh:
    next(fh)
    for line in fh:
        c = line.strip().split(",")
        if len(c) < 6:
            continue
        last[C.D.mk(c[0])] = float(c[5])
kk = sorted(last)
px = np.array([last[k] for k in kk])
sma = np.convolve(px, np.ones(MA) / MA, mode="full")[:len(px)]
f = np.full(len(px), np.nan)
for i in range(MA - 1, len(px)):
    f[i] = 100.0 * np.log(px[i] / sma[i])
fk = {kk[i]: f[i] for i in range(len(kk))}

p_ma = np.full(len(month), np.nan)
for i, m in enumerate(month):
    if m in fk:
        p_ma[i] = fk[m]

def wf(x):
    return np.clip(0.5 - x / 20.0, 0.1, 0.9)

rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, p_ma, rm, rds, start_k=C.START_K)
out = C.evaluate(idx, ym, rma, rds, p_ma, wf, seed=490049)
out["signal"] = "MA10: f = 100*ln(P/SMA10)"
out["f_stats"] = {"share_below_ma": float(np.mean(p_ma[idx - 1] < 0))}
C.save("r049", out)
