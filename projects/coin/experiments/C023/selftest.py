"""C023 자기검정 — 위양성, 검출력, 토큰 무변동일 비중."""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path('/home/rakazo/bots/cmwc4bbtasl46f3m545nv0wfc/finance-lab/'
            'projects/coin/experiments/C023')
sys.path.insert(0, str(HERE))
import run as R  # noqa: E402

N = 161
REPS = 300
out = {}
rng = np.random.default_rng(20261122)

# 실제 자료 구조 확인: 토큰 스팟의 무변동일 비중
names = R.load()
p0 = R.build(names)
flat_spot = float((p0['sret'] == 0).mean())
flat_perp = float((p0['pret'] == 0).mean())
out['flat_day_share'] = dict(spot=flat_spot, perp=flat_perp)

sd = float(p0.assign(x=p0['sret'] - p0['pret'])['x'].std())

fp = 0
for i in range(REPS):
    r = pd.Series(rng.normal(0, sd * 0.1, N))
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(R.ANN))
    pb = float((R.boot_sr(r.values, seed=i, b=1000) >= sr).mean())
    fp += pb < 0.05
out['fp_rate'] = fp / REPS

hit = 0
for i in range(REPS):
    r = pd.Series(rng.normal(0.08 / R.ANN, sd * 0.1, N))
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(R.ANN))
    pb = float((R.boot_sr(r.values, seed=i + 5000, b=1000) >= sr).mean())
    hit += pb < 0.05
out['power_8pct'] = hit / REPS
out['mde_iid_at_N'] = 2.8 * np.sqrt(1 / (N / R.ANN))
out['note'] = ('검출력은 표본 161일에서 8% 연율 펀딩을 잡는 비율. MDE가 4를 넘어 원리적으로 낮다.')

(HERE / 'selftest.txt').write_text(json.dumps(out, indent=1, ensure_ascii=False))
print(json.dumps(out, indent=1, ensure_ascii=False))
