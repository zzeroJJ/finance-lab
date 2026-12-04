"""r046: r041 규칙의 검출력 자기검정 (관측 효과를 담은 세상 300회).

사전등록 projects/recession/prereg.md ## r046.
공통 규약은 projects/recession/code/rcore.py.
월별 (r_mkt, r_def, w)를 60개월 블록으로 재표집하고, 그 세상에서 p<.05가 나오는 비율을 센다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402



REPS_SELF = 300
REPS_BOOT = 500
SEED = 460046

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds, start_k=C.START_K)
rd = np.mean(np.vstack(rds), axis=0)
w = C.weights(idx, p, C.linear(), lag=1)
n = len(w)
obs = C.sr(C.accounts(w, rma, rd)[0]) - C.sr(C.accounts(w, rma, rd)[1])
rng = np.random.default_rng(SEED)

hit = 0
fakes = []
for rep in range(REPS_SELF):
    nb = int(np.ceil(n / 60))
    st = rng.integers(0, n - 60 + 1, nb)
    ii = np.concatenate([np.arange(a, a + 60) for a in st])[:n]
    r_rule, r_cs, _ = C.accounts(w[ii], rma[ii], rd[ii])
    dsr = C.sr(r_rule) - C.sr(r_cs)
    pv, _ = C.block_p(r_rule - r_cs, n, 60, REPS_BOOT, SEED + rep)
    fakes.append(dsr)
    if pv < .05 and dsr > 0:
        hit += 1
power = hit / REPS_SELF
out = {
    "window_start": "%04d-%02d" % ym[0],
    "window_end": "%04d-%02d" % ym[-1],
    "n_months": int(n),
    "observed_dsr": float(obs),
    "reps_self": REPS_SELF,
    "reps_boot_each": REPS_BOOT,
    "power": float(power),
    "fake_dsr_mean": float(np.mean(fakes)),
    "conditions": {"power_ge_80": bool(power >= .80)},
    "verdict": "관측 효과를 잡는다" if power >= .80 else "배제하지 못한다",
    "grade": "없음 (자기검정)",
}
C.save("r046", out)
