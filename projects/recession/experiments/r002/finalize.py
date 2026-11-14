"""r002 결과 마무리: 최대낙폭 구간과 등급 블록을 result.json에 더한다(값에서 계산)."""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_rule as R

HERE = os.path.dirname(os.path.abspath(__file__))

closes = R.load_month_close()
days = R.Days()
avail = set(int(x) for x in days.month)
months = [m for m in range(R.EVAL_START - 12, R.EVAL_END + 1) if m in avail]
mask = R.build_mask(R.drawdown_series(closes, months, 12), months)

p = days.daily_path(months, mask, R.EVAL_START, R.EVAL_END)
dates = [days.dates[j] for j, m in enumerate(days.month) if R.EVAL_START <= m <= R.EVAL_END]
eq = np.exp(np.cumsum(p))
ddser = eq / np.maximum.accumulate(eq) - 1.0
i_tr = int(np.argmin(ddser))
i_pk = int(np.argmax(eq[:i_tr + 1]))
bh = np.asarray([days.log_in[j] for j, m in enumerate(days.month) if R.EVAL_START <= m <= R.EVAL_END])
eqb = np.exp(np.cumsum(bh))
ddb = eqb / np.maximum.accumulate(eqb) - 1.0
j_tr = int(np.argmin(ddb))
j_pk = int(np.argmax(eqb[:j_tr + 1]))

res = json.load(open(os.path.join(HERE, 'result.json')))
pri = res['primary']
res['mdd_detail'] = {
    'strategy': {'peak': dates[i_pk], 'trough': dates[i_tr], 'mdd': round(float(ddser[i_tr]), 4)},
    'benchmark': {'peak': dates[j_pk], 'trough': dates[j_tr], 'mdd': round(float(ddb[j_tr]), 4)},
}
d_star = 1.5
mde = pri['mde']
a1 = pri['p_a1']
a2 = pri['delta']
ratio = abs(pri['mdd']) / abs(pri['mdd_bh'])
diff_pp = (abs(pri['mdd_bh']) - abs(pri['mdd'])) * 100
res['gate_eval'] = {
    'a1_pass': a1 < 0.05, 'a1': f'p_a1 {a1:.4f} (기준 <.05)',
    'a2_pass': a2 >= 0, 'a2': f'Δ {a2:+.4f}%p (기준 Δ≥0, 즉 수익 감소 0 이하)',
    'b_pass': bool(ratio <= 0.70 and diff_pp >= 15), 'b': f'비율 {ratio:.3f} (기준 ≤0.70), 차이 {diff_pp:.2f}%p (기준 ≥15)',
    'c_pass': pri['tr_diff'] >= -1.5, 'c': f'비용 후 연율 총수익 {pri["tr_diff"]:+.4f}%p (기준 ≥-1.5)',
    'mde_b': mde, 'delta_star_b': d_star, 'power_ok': mde <= d_star,
}
res['grade'] = {
    'grade': '미확정',
    'reason': f'MDE_B {mde:.4f} > δ*_B {d_star}. 검정력 부족이라 FAIL 요건(MDE ≤ δ*)을 못 채운다. '
              f'(a-1) p {a1:.4f}와 (a-2) Δ {a2:+.4f}%p도 둘 다 불통과.',
    'a2_note': '사전등록 §4 (a-2) 줄의 기호가 Δ≤0으로 적혔으나 같은 줄 문구(연율 순수익 감소 0 이하)와 '
               'd003 표는 Δ≥0을 뜻한다. 기호를 문자 그대로 읽으면 -0.74%p 손실이 본전이 되어 '
               '문구와 모순되므로 문구를 따랐다. 어느 쪽으로 읽어도 등급은 미확정이다.',
    'if_delta_star_3_5': f'FAIL (p {a1:.4f} > .10, MDE {mde:.4f} ≤ 3.5)',
    'gate_A': f"FAIL (p_boot {res['gate_a']['p_boot']} > .10, MDE {res['gate_a']['mde']*100:.2f}%p ≤ δ* 11), 부호 반대, 서술용",
    'pass': '닫힘 (YJK 2026-11-14 전진 HOLD 철회, grading.md §3)',
}
json.dump(res, open(os.path.join(HERE, 'result.json'), 'w'), ensure_ascii=False, indent=1)
print(json.dumps({'mdd_detail': res['mdd_detail'], 'gate_eval': res['gate_eval'],
                  'grade': res['grade']}, ensure_ascii=False, indent=1))
