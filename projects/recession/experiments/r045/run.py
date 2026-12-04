"""r045: 방어 교체 가중치의 위양성 자기검정 (12개월 블록 재배치 300회).

사전등록 projects/recession/prereg.md ## r045.
공통 규약은 projects/recession/code/rcore.py.
r041 가중치의 시점 정보만 지운 세상 300개에서 ΔSR>0이고 p<.05인 비율을 센다.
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
BLOCK_SHUF = 12
SEED = 450045

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rds = [C.ret_of(os.path.join(C.SECT, "XLP.csv")), C.ret_of(os.path.join(C.SECT, "XLV.csv"))]
idx, ym, rma, rds = C.window(month, p, rm, rds, start_k=C.START_K)
rd = np.mean(np.vstack(rds), axis=0)
w = C.weights(idx, p, C.linear(), lag=1)
n = len(w)
rng = np.random.default_rng(SEED)

hit = 0
fake = []
for rep in range(REPS_SELF):
    nb = int(np.ceil(n / BLOCK_SHUF))
    st = rng.integers(0, n - BLOCK_SHUF + 1, nb)
    ii = np.concatenate([np.arange(a, a + BLOCK_SHUF) for a in st])[:n]
    ws = w[ii]
    r_rule, r_cs, _ = C.accounts(ws, rma, rd)
    dsr = C.sr(r_rule) - C.sr(r_cs)
    pv, _ = C.block_p(r_rule - r_cs, n, 60, REPS_BOOT, SEED + rep)
    fake.append(dsr)
    if dsr > 0 and pv < .05:
        hit += 1

rate = hit / REPS_SELF
fake = np.array(fake)
if rate > .08:
    verdict = "실패 (위양성 과다)"
elif rate < .02:
    verdict = "통과 (보수적)"
else:
    verdict = "통과"
out = {
    "window_start": "%04d-%02d" % ym[0],
    "window_end": "%04d-%02d" % ym[-1],
    "n_months": int(n),
    "observed_dsr": float(C.sr(C.accounts(w, rma, rd)[0]) - C.sr(C.accounts(w, rma, rd)[1])),
    "reps_self": REPS_SELF,
    "reps_boot_each": REPS_BOOT,
    "shuffle_block": BLOCK_SHUF,
    "false_positive_rate": float(rate),
    "fake_dsr_mean": float(fake.mean()),
    "fake_dsr_q95": float(np.quantile(fake, .95)),
    "fake_dsr_q99": float(np.quantile(fake, .99)),
    "conditions": {"rate_02_08": bool(.02 <= rate <= .08)},
    "verdict": verdict,
    "grade": "없음 (자기검정)",
}
C.save("r045", out)
