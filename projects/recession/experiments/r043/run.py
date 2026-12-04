"""r043: q̂ 백분위가 다음 달 방어 프리미엄(XLP - SPY)을 예측하는가 (기제 확인).

사전등록 projects/recession/prereg.md ## r043.
r034의 계좌 판정은 규칙 성과다. 여기서는 그 성과가 어디서 오는지 본다.
y_t = r_XLP,t - r_SPY,t (%p), x = p_{t-1}. OLS + Newey-West(6) 단측 검정.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402

HAC = 6

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rd = C.ret_of(os.path.join(C.SECT, "XLP.csv"))

idx, ym, rma, rds = C.window(month, p, rm, [rd])
prem = rds[0] - rma
x = p[idx - 1]
X = np.column_stack([np.ones(len(x)), x])
b = np.linalg.lstsq(X, prem, rcond=None)[0]
e = prem - X @ b
n = len(prem)
XtX = np.linalg.inv(X.T @ X)
S = (X * e[:, None]).T @ (X * e[:, None])
for L in range(1, HAC + 1):
    w = 1.0 - L / (HAC + 1.0)
    G = (X[L:] * e[L:, None]).T @ (X[:-L] * e[:-L, None])
    S = S + w * (G + G.T)
V = XtX @ S @ XtX
se = np.sqrt(np.diag(V))
t_stat = float(b[1] / se[1])
ss_tot = float(((prem - prem.mean()) ** 2).sum())
ss_res = float((e ** 2).sum())
r2 = 1.0 - ss_res / ss_tot

half = n // 2
b1 = np.linalg.lstsq(X[:half], prem[:half], rcond=None)[0][1]
b2 = np.linalg.lstsq(X[half:], prem[half:], rcond=None)[0][1]

cond = {"slope_positive": bool(b[1] > 0),
        "t_above_1_645": bool(t_stat > 1.645),
        "halves_both_positive": bool(b1 > 0 and b2 > 0)}
if all(cond.values()):
    verdict = "정보 있음"
elif cond["slope_positive"] and cond["t_above_1_645"]:
    verdict = "미확정"
else:
    verdict = "정보 없음"

out = {
    "experiment": "r043",
    "window_start": "%04d-%02d" % ym[0],
    "window_end": "%04d-%02d" % ym[-1],
    "n_months": int(n),
    "dep": "XLP - SPY 월수익 (%p)",
    "slope": float(b[1]),
    "intercept": float(b[0]),
    "hac_lag": HAC,
    "t_hac": t_stat,
    "r2": float(r2),
    "halves_slope": [float(b1), float(b2)],
    "half_split_month": "%04d-%02d" % ym[half - 1],
    "premium_mean": float(prem.mean()),
    "conditions": cond,
    "verdict": verdict,
    "grade": "없음 (기제 진단)",
}
C.save("r043", out)
