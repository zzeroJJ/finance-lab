"""C011 사전 점검 — 구조 통계만. 수익률 평균은 계산도 출력도 하지 않는다."""
import numpy as np
import pandas as pd

import data as D
import run as R

P = D.build()
C, Q, F = P["close"], P["qv"], P["fund"]
uni = R.build_universe(C, Q, F)
W, days = R.make_weights(C, F, uni)
bk = R.book(C, F, W)

print("panel", C.shape, C.index.min().date(), C.index.max().date(), "symbols", P["meta"]["symbols"])
print("universe months", len(uni), "first", pd.Timestamp(min(uni)).date(),
      "names mean", round(np.mean([len(v) for v in uni.values()]), 1),
      "min", min(len(v) for v in uni.values()))
print("book days", len(bk["net"]), bk["net"].index[0].date(), bk["net"].index[-1].date())
print("rebalances", bk["rebals"], "turn mean", round(float(bk["turn"].mean()), 3))
cost_path = float(bk["cost"].sum() * R.ANN / len(bk["net"]))
print("cost drag per year", round(cost_path, 4))
print("gross mean", round(bk["gross"], 4), "net exp mean", round(bk["netexp"], 6))
print("weight-days missing price", bk["miss"])

# 신호 쪽 통계: 펀딩 캐리 수준과 횡단면 폭 (수익 아님)
car = R.carry_signal(F, R.K_MAIN)
me = sorted(uni)[-1]
c = car.loc[me, uni[me]].dropna()
print("last rebalance carry (annualized): p10", round(float(c.quantile(.1)), 3),
      "median", round(float(c.median()), 3), "p90", round(float(c.quantile(.9)), 3))
spread = []
for k in sorted(uni):
    s = car.loc[k, uni[k]].dropna()
    if len(s) >= 40:
        spread.append(float(s.nlargest(20).mean() - s.nsmallest(20).mean()))
print("carry spread top20-bottom20, median", round(float(np.median(spread)), 3),
      "p10", round(float(np.quantile(spread, .1)), 3),
      "p90", round(float(np.quantile(spread, .9)), 3))

# 잡음 크기(MDE 계산용) — 평균은 안 본다
sd = float(bk["price"].std(ddof=1))
n = len(bk["net"])
T = n / R.ANN
se = float(np.sqrt(1 / T))
print("price-leg sd bp/day", round(sd * 1e4, 2), "-> ann", round(sd * np.sqrt(R.ANN) * 100, 2), "%")
print("n", n, "T", round(T, 3), "se_sr(approx)", round(se, 3), "mde", round(2.8 * se, 2),
      "delta_star", R.DELTA_STAR)
print("funding leg sd bp/day", round(float(bk["fund"].std(ddof=1)) * 1e4, 2))
print("cost sd bp/day", round(float(bk["cost"].std(ddof=1)) * 1e4, 2))
