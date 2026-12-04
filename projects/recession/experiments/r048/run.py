"""r048: q̂ 백분위가 다음 달 SPY−XLP 프리미엄의 90분위를 예측하는가.

사전등록 projects/recession/prereg.md ## r048.
공통 규약은 projects/recession/code/rcore.py.
핀볼 손실 τ=.90, 판정량 f = 1 - PL1/PL0.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402



TAU = .90
BLOCK = 60
REPS = 2000
SEED = 480048
MIN_TRAIN = 240


def pin(y, qv):
    u = y - qv
    return np.where(u >= 0, TAU * u, (TAU - 1.0) * u)


month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds, start_k=C.START_K)
yy = np.concatenate((rma[1:] - np.mean(np.vstack(rds), axis=0)[1:], [np.nan]))
xx = p[idx - 1]
ok = np.isfinite(yy) & np.isfinite(xx)
yy, xx = yy[ok], xx[ok]
ym = [ym[k] for k in np.flatnonzero(ok)]
n = len(yy)
X = np.column_stack([np.ones(n), xx])

L0, L1, qq = [], [], []
for i in range(n):
    if i < MIN_TRAIN:
        continue
    tr = slice(0, i)
    b = np.linalg.lstsq(X[tr], yy[tr], rcond=None)[0]
    e = float(np.quantile(yy[tr] - X[tr] @ b, TAU))
    qh = float(X[i] @ b) + e
    q0 = float(np.quantile(yy[tr], TAU))
    L0.append(float(pin(yy[i], q0)))
    L1.append(float(pin(yy[i], qh)))
    qq.append(qh)
L0, L1 = np.array(L0), np.array(L1)
f = 1.0 - L1.mean() / L0.mean()
m = len(L1)
d = L0 - L1
rng = np.random.default_rng(SEED)
nb = int(np.ceil(m / BLOCK))
bs = np.empty(REPS)
for k in range(REPS):
    st = rng.integers(0, m - BLOCK + 1, nb)
    ii = np.concatenate([np.arange(a, a + BLOCK) for a in st])[:m]
    bs[k] = -d[ii].mean() / L0[ii].mean()
pb = float((1 + int((bs <= 0).sum())) / (REPS + 1))
h = m // 2
f1 = 1.0 - L1[:h].mean() / L0[:h].mean()
f2 = 1.0 - L1[h:].mean() / L0[h:].mean()
cond = {"f_positive": bool(f > 0), "boot_p_below_05": bool(pb < .05),
        "halves_positive": bool(f1 > 0 and f2 > 0)}
verdict = "정보 있음" if all(cond.values()) else ("미확정" if cond["f_positive"] and cond["halves_positive"] else "정보 없음")
out = {
    "window_start": "%04d-%02d" % ym[MIN_TRAIN], "window_end": "%04d-%02d" % ym[-1],
    "n_months": int(m), "dep": "r_SPY - mean(r_XLP, r_XLV)",
    "pinball_const": float(L0.mean()), "pinball_model": float(L1.mean()),
    "f": float(f), "boot": {"block": BLOCK, "reps": REPS, "seed": SEED, "p": pb,
                            "q05": float(np.quantile(bs, .05))},
    "halves_f": [float(f1), float(f2)], "conditions": cond, "verdict": verdict,
    "grade": "없음 (기제 진단)",
}
C.save("r048", out)
