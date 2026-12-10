"""e516 자기검정 (a)~(i). 판정 수치는 driver.py가 낸다."""
import datetime as dt
import numpy as np
import pandas as pd
import sys

sys.path.insert(0, "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e516_refunding_eve")
from driver import load_yield, load_events, build_mask, boot_f, f_stat, placebo_f, SEED_BOOT, SEED_PLACEBO, SEED_SELFTEST, SPLIT

ok = []

# (a) 손계산 장난감
y_toy = np.array([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0])
m_toy = np.array([0, 1, 0, 0, 1, 0, 0, 0, 1, 0], dtype=np.int8)
hand = (2 + 5 + 9) / 3 - (1 + 3 + 4 + 6 + 7 + 8 + 10) / 7
got = f_stat(y_toy, m_toy)
ok.append(("a 손계산", abs(got - hand) < 1e-12, f"{got:.12f} vs {hand:.12f}"))

df = load_yield()
dates = list(df["date"])
y = df["y"].to_numpy(float)
events = load_events()
m, idx = build_mask(dates, events)
n = len(y)

# (b) 백색잡음
rng = np.random.default_rng(SEED_SELFTEST)
k = int(m.sum())
passes = 0
for _ in range(200):
    mm = np.zeros(n, dtype=np.int8)
    mm[rng.choice(n, size=k, replace=False)] = 1
    a, b = y[mm == 1], y[mm == 0]
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    if abs(f_stat(y, mm)) <= 3 * se:
        passes += 1
ok.append(("b 백색잡음", 0.95 <= passes / 200 <= 1.0, f"{passes}/200"))

# (c) 주입
y_inj = y.copy()
y_inj[m == 1] += 10.0
ok.append(("c 주입", abs(f_stat(y_inj, m) - f_stat(y, m) - 10.0) < 1e-9,
           f"{f_stat(y_inj, m) - f_stat(y, m):.12f}"))

# (d) 결정성
b1 = boot_f(y, m, 21, 200, SEED_BOOT)
b2 = boot_f(y, m, 21, 200, SEED_BOOT)
ok.append(("d 결정성", bool(np.array_equal(b1, b2)), "같음" if np.array_equal(b1, b2) else "다름"))

# (e) 구조
obs = set(dates)
bad = []
for e in events:
    prev = [d for d in dates if d < e]
    if not prev or prev[-1] not in obs:
        bad.append(str(e.date()))
dup = len(idx) != len(set(idx))
allmask = all(dates[i] in obs for i in idx)
ok.append(("e 구조", (len(bad) == 0) and (not dup) and allmask,
           f"공고 {len(events)} 발동일 {len(idx)} 이상 {len(bad)} 중복 {dup}"))

# (f) 마스크 비중
frac = float(m.mean())
ok.append(("f 비중", 0.003 <= frac <= 0.015, f"{frac:.6f}"))

# (g) 위약 분포
f_obs = f_stat(y, m)
pl = placebo_f(y, m, 200, SEED_PLACEBO)
ok.append(("g 위약", (abs(np.median(pl)) <= 0.2 * abs(f_obs)) and (pl.std(ddof=1) > 0),
           f"중앙 {np.median(pl):.4f} SD {pl.std(ddof=1):.4f} f {f_obs:.4f}"))

# (h) 독립 재계산 (최소제곱)
X = np.column_stack([np.ones(n), m.astype(float)])
coef, *_ = np.linalg.lstsq(X, y, rcond=None)
ok.append(("h 독립 재계산", abs(coef[1] - f_obs) < 1e-6, f"{coef[1]:.12f} vs {f_obs:.12f}"))

# (i) 반쪽
h1 = int(((m == 1) & (df["date"] < SPLIT)).sum())
h2 = int(((m == 1) & (df["date"] >= SPLIT)).sum())
c1 = int(((m == 0) & (df["date"] < SPLIT)).sum())
c2 = int(((m == 0) & (df["date"] >= SPLIT)).sum())
ok.append(("i 반쪽", (h1 + h2 + c1 + c2) == n, f"{h1}+{h2}+{c1}+{c2}={n}"))

# (j) 지속성 점검(판정 아님)
rho = float(pd.Series(y).autocorr(1))
ok.append(("j rho1(참고)", True, f"{rho:.4f}"))

for name, good, note in ok:
    print(("OK  " if good else "FAIL"), name, note)
print("통과", sum(1 for _, g, _ in ok if g), "/", len(ok))
