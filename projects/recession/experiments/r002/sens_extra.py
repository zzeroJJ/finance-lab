"""r002 사전등록 §5에 적은 민감도 중 나머지 두 개.

(1) 신호를 총수익 지수의 낙폭으로 (배당이 들어가 낙폭이 얕아지는 쪽).
(2) 수익률을 월별 파일(F-F_Research_Data_Factors)로 낸 Δ. r001과 같은 계열.
"""
import csv
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_rule as R

HERE = os.path.dirname(os.path.abspath(__file__))

days = R.Days()
avail = set(int(x) for x in days.month)
months = [m for m in range(R.EVAL_START - 12, R.EVAL_END + 1) if m in avail]
sel = [i for i, m in enumerate(months) if R.EVAL_START <= m <= R.EVAL_END]
s_in, s_out = days.monthly_sums(months)
s_in2, s_out2 = s_in[sel], s_out[sel]
years = (R.EVAL_END - R.EVAL_START + 1) / 12.0


def eval_mask(mask_full, s_in2, s_out2, years, seed=R.SEED_NULL):
    m2 = mask_full[sel]
    tot = R.total_log(m2, s_in2, s_out2)
    bh = float(s_in2.sum())
    a_obs = tot / years * 100
    a_bh = bh / years * 100
    nulls = R.null_totals(m2, s_in2, s_out2, n_null=R.B_NULL, seed=seed, years=years) - a_bh
    return dict(delta=round(a_obs - a_bh, 4), p_a1=round(float(np.mean(nulls >= a_obs - a_bh)), 5),
                null_sd=round(float(np.std(nulls, ddof=1)), 4),
                mde=round(2.8 * float(np.std(nulls, ddof=1)), 4),
                out_share=round(float(np.mean(m2 == 0)), 4), switches=R.switches(m2),
                ann_log=round(a_obs, 4), ann_log_bh=round(a_bh, 4))


out = {}

# (1) 총수익 지수 낙폭 신호
tr = np.cumsum(days.log_in)
cl_tr = {}
for j, m in enumerate(days.month):
    cl_tr.setdefault(int(m), []).append(float(tr[j]))
cl_tr = {m: v[-1] for m, v in cl_tr.items()}
dd_tr = R.drawdown_series(cl_tr, months, 12)
mask_tr = R.build_mask(dd_tr, months)
out['신호: 총수익 지수 낙폭'] = eval_mask(mask_tr, s_in2, s_out2, years)

# (2) 월별 파일 수익
mlog_in, mlog_out = {}, {}
with open(f'{R.RAW}/F-F_Research_Data_Factors.csv', newline='') as f:
    rows = list(csv.reader(f))
started = False
for row in rows:
    if not row:
        continue
    key = row[0].strip()
    if len(key) == 6 and key.isdigit():
        m = int(key[:4]) * 12 + int(key[4:]) - 1
        mkt = float(row[1]) / 100
        rf = float(row[4]) / 100
        mlog_in[m] = math.log1p(mkt + rf)
        mlog_out[m] = math.log1p(rf)
mi = np.array([mlog_in.get(m, 0.0) for m in months])
mo = np.array([mlog_out.get(m, 0.0) for m in months])
mask12 = R.build_mask(R.drawdown_series(R.load_month_close(), months, 12), months)
out['수익: 월별 파일'] = eval_mask(mask12, mi[sel], mo[sel], years)

print(json.dumps(out, ensure_ascii=False, indent=1))
p = os.path.join(HERE, 'result.json')
res = json.load(open(p))
res['sens_extra'] = out
json.dump(res, open(p, 'w'), ensure_ascii=False, indent=1)
