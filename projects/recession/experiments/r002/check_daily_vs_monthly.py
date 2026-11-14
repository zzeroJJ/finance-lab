"""일별 파일과 월별 파일의 누적 로그수익 대조. 불일치 구간을 찾는다."""
import csv
import math
import sys

import numpy as np
sys.path.insert(0, 'projects/recession/experiments/r002')
import run_rule as R

days = R.Days()
# 일별: 월별 합
mon_d = {}
for j, m in enumerate(days.month):
    mon_d[int(m)] = mon_d.get(int(m), 0.0) + float(days.log_in[j])

# 월별 파일
mon_m = {}
with open(f'{R.RAW}/F-F_Research_Data_Factors.csv', newline='') as f:
    for row in csv.reader(f):
        if not row:
            continue
        k = row[0].strip()
        if len(k) == 6 and k.isdigit():
            m = int(k[:4]) * 12 + int(k[4:]) - 1
            mon_m[m] = math.log1p(float(row[1]) / 100 + float(row[4]) / 100)

ks = sorted(set(mon_d) & set(mon_m))
print('공통 개월', len(ks), R.ym_str(ks[0]), R.ym_str(ks[-1]))
print('전체  일별합 %.4f  월별합 %.4f  차 %.4f' % (sum(mon_d[k] for k in ks), sum(mon_m[k] for k in ks),
                                            sum(mon_d[k] - mon_m[k] for k in ks)))
for a, b in [(1929, 1949), (1950, 1969), (1970, 1989), (1990, 2009), (2010, 2026)]:
    sub = [k for k in ks if a * 12 <= k <= b * 12 + 11]
    d = sum(mon_d[k] for k in sub)
    m = sum(mon_m[k] for k in sub)
    print(f'{a}-{b}  일별 {d:8.4f}  월별 {m:8.4f}  차 {d - m:8.4f}  개월 {len(sub)}')
# 불일치가 큰 달 열 개
pairs = sorted(ks, key=lambda k: -abs(mon_d[k] - mon_m[k]))[:10]
for k in pairs:
    print(R.ym_str(k), '일별 %.5f 월별 %.5f 차 %.5f' % (mon_d[k], mon_m[k], mon_d[k] - mon_m[k]))
# 일별 행 수와 연도별 분포
import collections
cnt = collections.Counter(d[:4] for d in days.dates)
print('연도별 행수 예시', {y: cnt[y] for y in ('1929', '1935', '1950', '1970', '1990', '2010', '2025', '2026')})
