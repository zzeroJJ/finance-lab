"""C010 사전 점검 — 구조 통계만. 수익률 평균은 계산도 출력도 하지 않는다."""
import numpy as np
import pandas as pd
import run as R

P = R.load_panel()
C = P["close"]
uni = R.build_universe(C, P["qv"])
keys = sorted(uni)
print("panel", C.shape, C.index.min().date(), C.index.max().date())
print("universe months", len(uni), "first", pd.Timestamp(keys[0]).date(),
      "names mean", round(np.mean([len(v) for v in uni.values()]), 1))

G = R.gap(C, R.K_MAIN)
Wd, _ = R.make_weights(C, uni)
live = Wd.index[Wd.abs().sum(1).gt(0)]
print("signal days", len(live), live[0].date(), live[-1].date())
print("rebals", int((Wd.diff().abs().sum(1) > 0).sum()))
turn = Wd.diff().abs().sum(1)
print("turn mean", round(float(turn[turn > 0].mean()), 4))
print("cost drag per year", round(float((turn * R.FEE).sum() / (len(live) / 365)), 4))

# 신호 폭과 커버리지 (수익률 아님)
t = live[-1]
g = G.loc[t, uni[[k for k in keys if k <= t][-1]]].dropna()
print("last gap n", len(g), "abs gross", round(float(Wd.loc[t].abs().sum()), 4),
      "net exp", round(float(Wd.loc[t].sum()), 6))
zc = [float(((G.loc[x, uni[[k for k in keys if k <= x][-1]]].dropna()
             - G.loc[x, uni[[k for k in keys if k <= x][-1]]].dropna().mean())
            / G.loc[x, uni[[k for k in keys if k <= x][-1]]].dropna().std(ddof=1)).clip(-3, 3).abs().mean())
      for x in live[::40]]
print("mean |f| clip", round(float(np.mean(zc)), 3))

n = int(len(live))
T = n / 365
print("n signals", n, "T years", round(T, 2),
      "se_sr", round(float(np.sqrt(1 / T)), 3), "mde", round(float(2.8 * np.sqrt(1 / T)), 2),
      "delta_star", R.DELTA_STAR)

# 베타 분포
B = R.betas(C).loc[live[-1], uni[keys[-1]]].dropna()
print("beta median", round(float(B.median()), 3), "p10", round(float(B.quantile(.1)), 3),
      "p90", round(float(B.quantile(.9)), 3))
