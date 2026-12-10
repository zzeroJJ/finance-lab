"""e514 자기검정 (a)~(i). prereg.md §7."""
import numpy as np, pandas as pd
from driver import (build, f_stat, boot, mask_from_dates, p_null, halves,
                    SEED_B, SEED_P, SEED_S, WINTER)

rng = np.random.default_rng(SEED_S)
res = {}

# (a) 손계산 장난감: 시장 2개 x 3행
y = np.array([10., 20., 30., 40., 50., 60.])
m = np.array([True, False, False, True, False, False])
g = np.array([0, 0, 0, 1, 1, 1])
# a0=(10+30)/2=20, b0=20 -> 0 ; a1=(40+60)/2=50, b1=50 -> 0
toy = f_stat(y, m, g, 2)
res['a_toy'] = dict(f=round(toy, 12), expect=0.0, ok=abs(toy) < 1e-9)
# 두번째 장난감: 비대칭
y2 = np.array([10., 20., 30., 40., 50., 60.])
m2 = np.array([True, False, False, False, False, False])
g2 = np.array([0, 0, 0, 1, 1, 1])
# a0=10,b0=25 ; a1 없음 -> 제외 -> f = 10-25 = -15
toy2 = f_stat(y2, m2, g2, 2)
res['a_toy2'] = dict(f=round(toy2, 12), expect=-15.0, ok=abs(toy2 + 15) < 1e-9)

dat = build()
y, m, g = dat["y"], dat["m"], dat["g"]
bd = boot(dat)
se = float(np.nanstd(bd, ddof=1))
f0 = f_stat(y, m, g, dat["nm"])

# (b) 백색잡음: 무작위 마스크 같은 비중 200회
ok = np.isfinite(y)
share = (m & ok).sum() / ok.sum()
hits = 0
B2 = 200
for i in range(B2):
    mr = np.zeros(len(y), bool)
    idx = rng.choice(len(y), int(share * len(y)), replace=False)
    mr[idx] = True
    fr = f_stat(y, mr, g, dat["nm"])
    hits += abs(fr) <= 3 * se
res['b_white'] = dict(share=round(100 * share, 3), within_3se=int(hits), of=B2,
                      rate=round(hits / B2, 3), ok=hits / B2 >= 0.95)

# (c) 주입
y_inj = y.copy()
y_inj[m] += 20.0
f_inj = f_stat(y_inj, m, g, dat["nm"])
res['c_inject'] = dict(f=round(f_inj, 9), diff=round(f_inj - f0, 9),
                       ok=abs((f_inj - f0) - 20.0) < 1e-9)

# (d) 결정성
b1 = boot(dat); b2 = boot(dat)
res['d_det'] = dict(ok=bool(np.array_equal(b1, b2)))

# (e) 마스크 구조
mo = pd.DatetimeIndex(dat["t"].astype("datetime64[D]")).month.values
mask_months = set(np.unique(mo[m]))
res['e_struct'] = dict(mask_months=sorted(int(x) for x in mask_months),
                       all_winter=mask_months.issubset(set(WINTER)),
                       markets_with_mask=int(len({int(x) for x in g[m]})),
                       ok=mask_months.issubset(set(WINTER)) and len({int(x) for x in g[m]}) == dat["nm"])

# (f) 비중
w = 100 * (m & ok).sum() / ok.sum()
res['f_share'] = dict(w=round(float(w), 3), ok=28.0 <= w <= 36.0)

# (g) 위약 분포 200회
nd = p_null(dat, Bn=200, seed=SEED_P + 7)
nd = nd[np.isfinite(nd)]
med = float(np.median(nd))
res['g_placebo'] = dict(median=round(med, 4), sd=round(float(np.std(nd, ddof=1)), 4),
                        tol=round(0.2 * abs(f0), 4),
                        ok=bool(abs(med) <= 0.2 * abs(f0) and np.std(nd, ddof=1) > 0))

# (h) 독립 재계산: 더미 최소제곱
X = np.column_stack([(g == k).astype(float) for k in range(dat["nm"])] + [m.astype(float)])
yy = y.copy()
beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
res['h_lstsq'] = dict(f=round(float(beta[-1]), 9), diff=round(abs(float(beta[-1]) - f0), 12),
                      ok=abs(float(beta[-1]) - f0) < 1e-6)

# (i) 반쪽
h1, h2, r1, r2 = halves(dat)
res['i_halves'] = dict(r1=r1, r2=r2, total=int(len(y)), ok=(r1 + r2 == len(y)))

npass = sum(1 for v in res.values() if v["ok"])
print(pd.Series({k: bool(v['ok']) for k, v in res.items()}).to_string())
print()
for k, v in res.items():
    print(k, {kk: vv for kk, vv in v.items() if kk != 'ok'})
print()
print(f"{npass}/{len(res)}")
