"""e504 독립 재계산 — 주 통계량을 pandas 경로로 다시 낸다.

같은 라벨(에피소드 구간)을 쓰되 합산·월별 중위·f 계산을 다른 코드로 한다.
"""
import importlib.util
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "projects/astro/experiments/e504_spread_gate/driver.py"
s = importlib.util.spec_from_file_location("d504", D)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)

G, eps, pi, ce, starts, lens = m.prep()

# 1) SPY CS 반스프레드를 pandas로 벡터화해 다시 계산
spy = pd.read_csv(ROOT / "data/raw/spy_yahoo_1d.csv", parse_dates=["date"]).set_index("date")
spy = spy.loc["1993-01-29":"2026-10-22"]

h, l, c = spy["high"], spy["low"], spy["close"]
lp = np.log(h / l)
beta = lp**2 + lp.shift(1) ** 2
gam = np.log(np.maximum(h, h.shift(1)) / np.minimum(l, l.shift(1))) ** 2
k = 3 - 2 * np.sqrt(2)
alpha = (np.sqrt(2 * beta) - np.sqrt(beta)) / k - np.sqrt(gam / k)
sp = (2 * (np.exp(alpha.clip(lower=0)) - 1) / (1 + np.exp(alpha.clip(lower=0)))) * 1e4
sp = sp.where(alpha > 0, 0.0)
ratio = c / c.shift(1)
sp = sp.where((ratio > 0.6) & (ratio < 1.6))
sp = sp.dropna()
monthly = sp.groupby(sp.index.to_period("M")).median()

# 2) S&P 수익
spx = pd.read_csv(ROOT / "data/raw/sp500_yahoo_1d_20261022.csv", parse_dates=["Date"]).set_index("Date")
r = (np.log(spx["Close"]).diff().dropna() * 1e4).loc["1993-01-29":"2026-10-22"]
dates = r.index.values.astype("datetime64[D]")

# 3) 라벨은 driver와 공유(마스크 정의는 입력), 산술은 pandas로
mask_dates = G["dates"][G["U"]]
rser = pd.Series(r.values, index=r.index)
pi2 = np.array([rser.iloc[a:b + 1].sum() for a, b in eps])
ce2 = np.array([2 * monthly.get(pd.Period(str(G["dates"][a])[:7]), np.nan) + m.FEE for a, _ in eps])
ok = np.isfinite(pi2) & np.isfinite(ce2)
f2 = pi2[ok].mean() - ce2[ok].mean()

out = {
    "driver_f": round(float(pi.mean() - ce.mean()), 10),
    "verify_f": round(float(f2), 10),
    "diff": float(abs((pi.mean() - ce.mean()) - f2)),
    "diff_pi_max": float(np.max(np.abs(pi - pi2[ok]))),
    "diff_ce_max": float(np.max(np.abs(ce - ce2[ok]))),
    "n_ep": int(ok.sum()),
    "monthly_median_2015_06": float(monthly.get(pd.Period("2015-06"), np.nan)),
}
print(json.dumps(out, ensure_ascii=False))
