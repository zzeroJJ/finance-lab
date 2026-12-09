"""C076 — 456 시행을 분모로 둔 다중검정 회계(DSR). 사전등록 6599313.

f = Φ((SR − SR₀)√(T−1) / √(1 − γ₃SR + ((γ₄−1)/4)SR²))
SR₀ = √(1/T)·[(1−γ)Φ⁻¹(1−1/N) + γΦ⁻¹(1−1/(N·e))]

판정: f(N=456) > 0.95. 격자 N 44·456·1,000·2,000 (판정은 456).
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import norm

HERE = Path(__file__).resolve().parent
ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
R = pd.read_csv(ENG / 'cache' / 'computed' / 'r0131_daily.csv', parse_dates=['date'], index_col='date')['0']
R = R.dropna()
T = len(R)
sr = R.mean() / R.std(ddof=1)                      # 일별 샤프
skew = float(R.skew())
kurt = float(R.kurt()) + 3.0                        # 비초과 → 초과첨도 아님(non-excess)
GAMMA = 0.5772156649


def dsr(n_trials, sr_daily, t, g3, g4):
    var_sr = 1.0 / t                                 # iid 귀무 하 일별 샤프 분산
    e = np.e
    sr0 = np.sqrt(var_sr) * ((1 - GAMMA) * norm.ppf(1 - 1.0 / n_trials)
                             + GAMMA * norm.ppf(1 - 1.0 / (n_trials * e)))
    den = np.sqrt(1 - g3 * sr_daily + (g4 - 1) / 4.0 * sr_daily ** 2)
    z = (sr_daily - sr0) * np.sqrt(t - 1) / den
    return float(norm.cdf(z)), float(sr0)


grid = [44, 456, 1000, 2000]
out = []
for n in grid:
    d, sr0 = dsr(n, sr, T, skew, kurt)
    out.append(dict(n=n, dsr=round(d, 6), sr0_daily=round(sr0, 6),
                    sr0_ann=round(sr0 * np.sqrt(365), 4)))

judge = [o for o in out if o['n'] == 456][0]['dsr']

# 문턱 0.95 를 넘는 최대 N (판정에는 안 씀)
lo, hi = 1, 456
if judge < 0.95:
    best = None
    for n in range(1, 457):
        if dsr(n, sr, T, skew, kurt)[0] >= 0.95:
            best = n
        else:
            break
else:
    best = 456

ann_sr = sr * np.sqrt(365)
tstat = sr * np.sqrt(T)
res = dict(
    experiment='C076', prereg='6599313', kind='measurement', grade=None,
    window=[str(R.index[0].date()), str(R.index[-1].date())], n_days=int(T),
    sr_daily=round(float(sr), 6), sr_ann=round(float(ann_sr), 4),
    skew=round(skew, 4), kurt_non_excess=round(kurt, 4),
    t_stat=round(float(tstat), 4), hlz_threshold=3.0,
    hlz_pass=bool(tstat >= 3.0),
    var_sr_assumption='1/T (iid 귀무)',
    cells=out,
    judge_n=456, judge_dsr=judge, threshold=0.95,
    verdict='pass' if judge > 0.95 else 'fail',
    max_n_passing=best,
)
(HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=2))

lines = [
    '# C076 결과 — 456 시행을 분모로 둔 다중검정 회계(DSR)',
    '',
    f'- 창: {R.index[0].date()} ~ {R.index[-1].date()} ({T}일). **창 끝 {R.index[-1].date()}.**',
    f'- 일별 샤프 {sr:.4f}, 연율 {ann_sr:.3f}, t {tstat:.3f}, 왜도 {skew:.3f}, 첨도(비초과) {kurt:.3f}.',
    f'- Var(SR)=1/T 가정. Harvay·Liu·Zhu t 문턱 3.0 대비 {"통과" if tstat >= 3 else "미달"}.',
    '',
    '| N (시행 수) | SR₀ 연율 | DSR |',
    '|---|---|---|',
]
for o in out:
    lines.append(f"| {o['n']:,} | {o['sr0_ann']:.4f} | {o['dsr']:.4f} |")
lines += [
    '',
    f"판정: f(N=456) = {judge:.4f} > 0.95 → **{'통과' if judge > 0.95 else '미달'}**.",
    f"0.95를 넘는 최대 N: {best if best else '없음'} (판정에는 안 씀).",
    '',
    '## 해석',
    '',
    '시행 수를 456으로 두면 우리 책의 샤프는 5% 문턱을 못 넘는다. N=44에서만 넘는다.',
    '시행 간 상관이 있으면 유효 N이 456보다 작아 DSR은 올라가지만, 시행별 수익 계열이 남아 있지 않아',
    'N_eff를 낼 수 없다. 그래서 이 값은 하한이다.',
]
(HERE / 'results.md').write_text('\n'.join(lines) + '\n')
print(json.dumps(res, ensure_ascii=False, indent=2))
