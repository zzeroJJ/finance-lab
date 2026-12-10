"""e505 자기검정 (a)~(i) — 독립 재계산·주입·위약.

사전등록 §7. 판정은 driver.py main 결과로만 하고, 이 스크립트는 자기검정만 한다.
실행: /home/rakazo/venv/bin/python log/astro-bot/e505_verify.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np

ROOT = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab")
D = ROOT / "projects/astro/experiments/e505_vol_regime"
s = importlib.util.spec_from_file_location("d505", D / "driver.py")
drv = importlib.util.module_from_spec(s)
s.loader.exec_module(drv)

SEED_S = 505004
F = drv.build()
y, wd, cell, U, ds = F["y"], F["wd"], F["cell"], F["U"], F["dates"]
wmap = drv.wd_of_cell_map(F)

r, ctrl, cnt_nm, good = drv.residuals(F)
f_vec = float(r[U].mean())

# (b) 독립 재계산: cell 별 dict 집계
agg = {}
for i in range(len(y)):
    c = int(cell[i])
    d = agg.setdefault(c, {"sm": 0.0, "cm": 0, "sn": 0.0, "cn": 0})
    if U[i]:
        d["sm"] += y[i]; d["cm"] += 1
    else:
        d["sn"] += y[i]; d["cn"] += 1
# cell -> 요일 풀
wd_pool = {}
for c, d in agg.items():
    wd_pool.setdefault(int(wmap[c]), {"sn": 0.0, "cn": 0})
for c, d in agg.items():
    p = wd_pool[int(wmap[c])]
    p["sn"] += d["sn"]; p["cn"] += d["cn"]
tot = 0.0; cnt = 0
for i in range(len(y)):
    c = int(cell[i])
    d = agg[c]
    if d["cn"] >= drv.MIN_CELL:
        m0 = d["sn"] / d["cn"]
    else:
        p = wd_pool[int(wmap[c])]
        m0 = (p["sn"] - d["sn"]) / max(p["cn"] - d["cn"], 1)
    if U[i]:
        tot += y[i] - m0; cnt += 1
f_loop = tot / cnt
test_b = abs(f_loop - f_vec) <= 1e-9

# (a) 회계 항등
cnt_ok = sum(d["cm"] + d["cn"] for d in agg.values()) == len(y)
mask_ok = sum(d["cm"] for d in agg.values()) == int(U.sum())
wd_ok = sum(int((wd == w).sum()) for w in range(5)) == len(y)
bin_ok = sum(int((F["vbin"] == b).sum()) for b in range(drv.BINS)) == len(y)
test_a = bool(cnt_ok and mask_ok and wd_ok and bin_ok)

# (c) 주입 +20bp
y_inj = y.copy(); y_inj[U] += 20.0
F_inj = dict(F); F_inj["y"] = y_inj
r_inj, _, _, _ = drv.residuals(F_inj)
f_inj = float(r_inj[U].mean())
test_c = abs((f_inj - f_vec) - 20.0) <= 1e-9

# (d) 부호 반전
F_neg = dict(F); F_neg["y"] = -y
r_neg, _, _, _ = drv.residuals(F_neg)
f_neg = float(r_neg[U].mean())
test_d = abs(f_neg + f_vec) <= 1e-9

# (g) 부트스트랩 중앙값 (main 과 같은 시드)
rng = np.random.default_rng(drv.SEED_B)
fs = np.array([drv.stat(y[ix], wd[ix], cell[ix], F["vbin"][ix], U[ix], F["ncell"], wmap)
               for ix in drv.blocks_idx(rng, len(y))])
boot_med = float(np.median(fs))
test_g = abs(boot_med - f_vec) <= 1.0

# (h) 날짜·결측
dif = np.diff(ds.astype("int64"))
test_h = bool((dif > 0).all() and str(ds[0]) == "1928-02-01" and str(ds[-1]) == "2026-10-22"
              and int((wd >= 5).sum()) == 0 and np.isfinite(y).all())

# (i) 분위 균등성: 연대별 5분위 비율 20%±2%p, 첫 유효 날짜
bad = []
for dec in np.unique(drv.years(ds)):
    k = (drv.years(ds) == dec)
    for b in range(drv.BINS):
        sh = float(((F["vbin"] == b) & k).sum() / k.sum())
        if not (0.18 <= sh <= 0.22):
            bad.append((int(dec), b, round(sh, 4)))
test_i = len(bad) == 0

# (f) 위약 오검출: 같은 요일·분위 구성으로 날짜 무작위 40회
rng2 = np.random.default_rng(SEED_S)
cell_idx = [np.where(cell == c)[0] for c in range(F["ncell"])]
k_per = [int(U[ix].sum()) for ix in cell_idx]
null_f = []
for _ in range(40):
    u2 = np.zeros(len(y), bool)
    for ix, k in zip(cell_idx, k_per):
        if k:
            u2[rng2.choice(ix, size=k, replace=False)] = True
    null_f.append(drv.stat(y, wd, cell, F["vbin"], u2, F["ncell"], wmap))
null_f = np.array(null_f)
thr = float(np.quantile(null_f, .95))
fp = float(np.mean(null_f >= f_vec))
test_f = fp <= 0.10

# (e) e496 재현: 요일×연대, 변동성 필터 없이 전체 표본
dates0, r0, m0, rfb0, sha0, miss0 = drv.E.build()
y0 = r0 - rfb0
ds0 = dates0.astype("datetime64[D]")
U0 = drv.E.union(m0, drv.NAMES6)
wd0 = drv.weekday(ds0)
decs = sorted(set(((drv.years(ds0) // 10) * 10).tolist()))
di = np.searchsorted(np.array(decs), (drv.years(ds0) // 10) * 10)
cell0 = wd0 * len(decs) + di
ncell0 = 7 * len(decs)
ok0 = np.isfinite(y0)
idx0 = np.where(ok0)[0]
wmap0 = np.zeros(ncell0, int)
for c in np.unique(cell0[idx0]):
    wmap0[c] = wd0[idx0][cell0[idx0] == c][0]
f496 = drv.stat(y0[idx0], wd0[idx0], cell0[idx0], None, U0[idx0], ncell0, wmap0)
test_e = abs(f496 - 10.5148) <= 0.01

out = dict(
    f_vec=f_vec, f_loop=f_loop, diff_loop=abs(f_loop - f_vec),
    f_inj_minus=f_inj - f_vec, f_neg=f_neg,
    boot_med=boot_med, fp_rate=fp, null_q95=thr, null_mean=float(null_f.mean()),
    f496_repro=f496,
    bad_bins=bad,
    a=bool(test_a), b=bool(test_b), c=bool(test_c), d=bool(test_d), e=bool(test_e),
    f=bool(test_f), g=bool(test_g), h=bool(test_h), i=bool(test_i),
    n_selftest=int(sum([test_a, test_b, test_c, test_d, test_e, test_f, test_g, test_h, test_i])),
    seed=SEED_S,
)
print(json.dumps(out, ensure_ascii=False, indent=1))
