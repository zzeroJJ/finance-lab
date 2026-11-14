"""자기검정 검출 항목 재확인: 월 집계 경로가 아니라 일별 경로로 직접 낸 값과 대조."""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_rule as R

closes = R.load_month_close()
days = R.Days()
avail = set(int(x) for x in days.month)
months = [m for m in range(R.EVAL_START - 12, R.EVAL_END + 1) if m in avail]
sel = [i for i, m in enumerate(months) if R.EVAL_START <= m <= R.EVAL_END]
s_in, s_out = days.monthly_sums(months)
s_in2, s_out2 = s_in[sel], s_out[sel]
years = (R.EVAL_END - R.EVAL_START + 1) / 12.0

eps = R.nber_episodes(R.load_usrec())
mask_full = np.ones(len(months), dtype=np.int8)
for s, e in eps:
    for i, m in enumerate(months):
        if s - 1 <= m <= e:
            mask_full[i] = 0
mask = mask_full[sel]

tot = R.total_log(mask, s_in2, s_out2)
bh = float(s_in2.sum())
print('월 집계  A =', round(tot / years * 100, 4), 'BH =', round(bh / years * 100, 4),
      'delta =', round((tot - bh) / years * 100, 4))

p = days.daily_path(months, mask_full, R.EVAL_START, R.EVAL_END)
bh_daily = np.asarray([days.log_in[j] for j, m in enumerate(days.month)
                       if R.EVAL_START <= m <= R.EVAL_END])
yrs = len(p) / 252.0
print('일별 경로  A =', round(p.sum() / yrs * 100, 4), 'BH =', round(bh_daily.sum() / yrs * 100, 4),
      '연수', round(yrs, 3), '월집계 연수', round(years, 3))
print('청산 개월', int((mask == 0).sum()), '체결', R.switches(mask))
