"""e509 보조 진단(판정 밖): 자기검정 (e) 정정판, 잔차 지속성 rho1, 시장별 부트 p."""
import json
import numpy as np
import pandas as pd
import importlib.util
from pathlib import Path

D = Path(__file__).parent
spec = importlib.util.spec_from_file_location("d", D / "driver.py")
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

out = {}
dat = m.build()
y, mm, g, nm = dat["y"], dat["m"], dat["g"], dat["nm"]
ok = np.isfinite(y)

# (e) 정정판: 전체 연도(1월 1일 이후 시작, 12월 31일 이전 종료)만, 시장-연도당 거래일 기준 분기 초 날짜 수
cnt = []
for k in range(nm):
    sel = g == k
    t = dat["t"][sel]
    dd = pd.DatetimeIndex(t.astype("datetime64[D]"))
    yr = dd.year.values
    mk = mm[sel]
    for y0 in np.unique(yr):
        sub = yr == y0
        first, last = dd[sub].min(), dd[sub].max()
        if first.month != 1 or first.day > 7 or last.month != 12 or last.day < 24:
            continue
        cnt.append(int(len(np.unique(t[sub & mk]))))
cnt = np.array(cnt)
out["e_full_year_counts"] = dict(n=int(cnt.size), min=int(cnt.min()), max=int(cnt.max()),
                                 median=float(np.median(cnt)),
                                 frac_in_30_44=round(float(((cnt >= 30) & (cnt <= 44)).mean()), 4))

# 지속성: 날짜별 패널 평균 수익의 1차 자기상관
dates = np.unique(dat["t"])
idx = np.searchsorted(dates, dat["t"])
s = np.bincount(idx, weights=np.where(ok, y, 0.0), minlength=dates.size)
c = np.bincount(idx, minlength=dates.size).astype(float)
dmean = s / c
x = dmean[1:] - dmean[1:].mean()
x0 = dmean[:-1] - dmean[:-1].mean()
out["rho1_daily_panel_mean"] = round(float((x * x0).sum() / np.sqrt((x * x).sum() * (x0 * x0).sum())), 4)

# 시장별 부트 p(보고만): 블록 부트 2,000
rng = np.random.default_rng(m.SEED_B + 9)
nb = dat["nblk"]
parts = [np.where(dat["blk"] == b)[0] for b in range(nb)]
per = {}
for k in range(nm):
    sel = g == k
    f0 = m.f_stat(y[sel], mm[sel], g[sel], nm)
    draws = np.empty(400)
    for i in range(400):
        pick = rng.integers(0, nb, nb)
        ix = np.concatenate([parts[p] for p in pick])
        ix = ix[g[ix] == k]
        draws[i] = m.f_stat(y[ix], mm[ix], g[ix], nm)
    per[dat["syms"][k]] = dict(f=round(f0, 4), p_boot=round(m.p_boot(draws, f0), 4))
out["market_boot_p"] = per

print(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item()))
(D / "extra.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item()), encoding="utf-8")
