"""C079 — 알트 횡단면 모멘텀 프리미엄의 시간 감쇠. 사전등록 6599313.

f_m = 슬리브 롱숏 기초 수익(역변동 가중, 배율·비용 전)의 월별 합.
f_m 을 월 번호에 OLS, Newey·West(6) 표준오차.
판정: b < 0 이고 p < 0.10.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ENG = Path('/home/rakazo/tmp/cf_v8/coin-frontier')
sys.path.insert(0, str(ENG))
import sleeve as S          # noqa: E402

HERE = Path(__file__).resolve().parent

P = S.panels()
close, qv = P['close'], P['qv']
ret = close.pct_change(fill_method=None)
age = close.notna().cumsum()
qv30 = qv.rolling(30, min_periods=20).mean()
vol30 = np.log(close).diff().rolling(30, min_periods=20).std()
mom = close / close.shift(28) - 1
n = 4
days = close.index[(close.index >= pd.Timestamp('2020-01-01')) & (close.index.day_of_week == 6)]

W = {}
for t in days:
    ok = (age.loc[t] >= 60) & close.loc[t].notna()
    liq = qv30.loc[t][ok].dropna().nlargest(50).index
    sc = mom.loc[t].reindex(liq).dropna()
    if len(sc) < 2 * n:
        continue
    sc = sc.sort_values()
    lo, hi = sc.index[:n], sc.index[-n:]
    w = pd.Series(0.0, index=close.columns)
    iv = 1 / vol30.loc[t, hi]
    w[hi] = iv / iv.sum()
    iv = 1 / vol30.loc[t, lo]
    w[lo] = -iv / iv.sum()
    W[t] = w

Wd = pd.DataFrame(W).T.reindex(close.index).ffill().fillna(0.0)
base = (Wd.shift() * ret.fillna(0)).sum(axis=1).dropna()
m = (1 + base).resample('ME').prod() - 1
m = m[m.index >= '2020-02-01']
x = np.arange(len(m), dtype=float)

X = np.column_stack([np.ones(len(x)), x])
beta, *_ = np.linalg.lstsq(X, m.values, rcond=None)
e = m.values - X @ beta
nw_lag = 6
XtX_inv = np.linalg.inv(X.T @ X)
Sxx = np.zeros((2, 2))
for i in range(nw_lag + 1):
    wgt = 1.0 if i == 0 else 1 - i / (nw_lag + 1)
    if i == 0:
        Sxx += (X * e[:, None]).T @ (X * e[:, None])
    else:
        A = (X[i:] * e[i:, None])
        B = (X[:-i] * e[:-i, None])
        Sxx += wgt * (A.T @ B + B.T @ A)
V = XtX_inv @ Sxx @ XtX_inv
se = np.sqrt(np.diag(V))
tstat = beta / se
from scipy.stats import t as tdist
pval = 2 * (1 - tdist.cdf(np.abs(tstat), df=len(x) - 2))

slope, slope_se, slope_t, slope_p = float(beta[1]), float(se[1]), float(tstat[1]), float(pval[1])
first, second = m.iloc[: len(m) // 2], m.iloc[len(m) // 2:]
verdict = 'decay' if (slope < 0 and slope_p < 0.10) else 'no_evidence'

res = dict(experiment='C079', prereg='6599313', kind='measurement', grade=None,
           window=[str(m.index[0].year) + '-' + str(m.index[0].month).zfill(2),
                   str(base.index[-1].date())], n_months=int(len(m)),
           monthly_mean=round(float(m.mean()), 6), monthly_std=round(float(m.std()), 6),
           slope_per_month=round(slope, 8), slope_se=round(slope_se, 8),
           slope_t=round(slope_t, 4), slope_p=round(slope_p, 4), nw_lag=nw_lag,
           annualized_slope=round(slope * 12, 6),
           half_means=[round(float(first.mean()), 6), round(float(second.mean()), 6)],
           total_cum=round(float((1 + base).prod() - 1), 6),
           verdict=verdict, trials_from=461, trials_to=462)
(HERE / 'result.json').write_text(json.dumps(res, ensure_ascii=False, indent=2))

lines = [
    '# C079 결과 — 알트 횡단면 모멘텀 프리미엄의 시간 감쇠',
    '',
    f"- 창: {m.index[0].year}-{m.index[0].month:02d} ~ {base.index[-1].date()} ({len(m)}개월, 마지막 달은 12-08까지 부분). **창 끝 {base.index[-1].date()}.**",
    f"- 월평균 프리미엄 {m.mean()*100:+.3f}%, 월 표준편차 {m.std()*100:.3f}%, 누적 {(1+base).prod()-1:+.2f}.",
    f"- 기울기 {slope*100:+.4f}%p/월 (연 {slope*12*100:+.4f}%p), NW(6) SE {slope_se*100:.4f}, t {slope_t:.3f}, p {slope_p:.4f}.",
    f"- 반쪽 평균: 앞 {first.mean()*100:+.3f}% 대 뒤 {second.mean()*100:+.3f}%.",
    '',
    f"판정: {'감쇠 있음' if verdict == 'decay' else '감쇠 근거 없음'}. 시행 461 → 462.",
]
(HERE / 'results.md').write_text('\n'.join(lines) + '\n')
print('\n'.join(lines))
