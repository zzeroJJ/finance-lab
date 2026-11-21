"""C022 자기검정 — 위양성, 검출력, 부호 뒤집기."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/'
            'projects/coin/experiments/C022')
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

N = 2488
REPS = 300
out = {}
rng = np.random.default_rng(20261122)

# 1) 위양성 / 2) 검출력 — 헤지 후 잔차 구조(공통 인자 + 작은 개별 잡음)
def synth(fund_ann=0.0, seed=0):
    g = np.random.default_rng(seed)
    mkt = g.normal(0, 0.030, N)
    sret = mkt + g.normal(0, 0.0012, N)
    pret = mkt + g.normal(0, 0.0012, N)
    return 0.9 * (sret - pret + fund_ann / R.ANN)


fp = 0
for i in range(REPS):
    r = synth(0.0, i)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(R.ANN))
    pb = float((R.boot_sr(r, seed=i, b=1000) <= 0).mean())
    fp += pb < 0.05
out['fp_rate'] = fp / REPS

hit = 0
for i in range(REPS):
    r = synth(0.08, i + 9000)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(R.ANN))
    pb = float((R.boot_sr(r, seed=i + 5000, b=1000) <= 0).mean())
    hit += pb < 0.05
out['power_8pct'] = hit / REPS

# 3) 부호 뒤집기: 실제 계열에서 f를 반대로
d = R.load()
f = R.weights(d)
r, _, _ = R.book(d, f)
r_neg, _, _ = R.book(d, -f)
cagr_cash = float((1 + d.cash_ann / R.ANN).prod() ** (R.ANN / len(d)) - 1)
out['real'] = dict(
    cagr=float(R.perf(r)['cagr']), cagr_neg=float(R.perf(r_neg)['cagr']),
    cash=float(cagr_cash),
    excess=float((1 + R.perf(r)['cagr']) / (1 + cagr_cash) - 1),
    excess_neg=float((1 + R.perf(r_neg)['cagr']) / (1 + cagr_cash) - 1))

(HERE / 'selftest.txt').write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
