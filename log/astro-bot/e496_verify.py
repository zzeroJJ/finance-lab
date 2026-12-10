"""e496 독립 재계산과 자기검정 (a)~(i). Astro-season-bot, 2026-12-10.

driver.py 와 다른 경로로 f 를 다시 만든다(pandas 요일·연대 계산 + cell 별 dict 집계).
사용: /home/rakazo/venv/bin/python e496_verify.py
"""
import importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd

DRV = Path("/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab/projects/astro/experiments/e496_mask_weekday_match/driver.py")
s = importlib.util.spec_from_file_location("e496d", DRV)
M = importlib.util.module_from_spec(s)
s.loader.exec_module(M)

F = M.build_full()
y, U, ds = F["y"], F["U"], F["dates"]
n_dec = F["n_dec"]

# ---- cell 을 pandas 로 다시 만든다(요일·연대)
d = pd.DatetimeIndex(ds)
wd = d.weekday.to_numpy()                       # 0=월
dec = (d.year // 10 * 10)
decs = sorted(set(dec.tolist()))
didx = np.array([decs.index(v) for v in dec])
cell2 = wd * n_dec + didx
res = {"(a)_cell_match": bool(np.array_equal(cell2, F["cell"]))}

# ---- 독립 재계산: cell 별 dict 집계 (벡터 bincount 안 씀)
sum_nm, cnt_nm, sum_m, cnt_m = {}, {}, {}, {}
for i in range(len(y)):
    c = int(cell2[i])
    if U[i]:
        sum_m[c] = sum_m.get(c, 0.0) + float(y[i]); cnt_m[c] = cnt_m.get(c, 0) + 1
    else:
        sum_nm[c] = sum_nm.get(c, 0.0) + float(y[i]); cnt_nm[c] = cnt_nm.get(c, 0) + 1
ctrl = {c: sum_nm[c] / cnt_nm[c] for c in sum_nm}
small = int(sum(1 for c in cnt_nm if cnt_nm[c] < 30))
tot, cnt = 0.0, 0
for i in range(len(y)):
    if not U[i]:
        continue
    c = int(cell2[i])
    tot += float(y[i]) - ctrl[c]
    cnt += 1
f_indep = tot / cnt

r_vec, _, _, _ = M.residuals(F)
f_vec = float(r_vec[U].mean())

res["(a)_cell_account"] = bool(sum(cnt_nm.values()) + sum(cnt_m.values()) == len(y))
res["(a)_wd_mask_sum"] = int(sum(v for k, v in cnt_m.items() if k < 5 * n_dec))
res["(a)_wd_total_mask"] = int(U.sum())
res["(b)_indep_diff"] = abs(f_indep - f_vec)
res["(b)_small_cells"] = small

y_inj = y.copy(); y_inj[U] += 20.0
F_inj = dict(F); F_inj["y"] = y_inj
f_inj, _ = M._f_se(F_inj, b=1)
res["(c)_inject_delta"] = f_inj - f_vec

F_neg = dict(F); F_neg["y"] = -y
f_neg, _ = M._f_se(F_neg, b=1)
res["(d)_sign_sum"] = f_neg + f_vec

res["(e)_mask_n_all"] = int(F["mask_all"])
res["(e)_mask_n_use"] = int(U.sum())
res["(e)_share"] = float(U.mean())

# (g) 부트 중앙값
rng2 = np.random.default_rng(M.SEED_B)
fs = np.array([M.stat(y[i2], F["wd"][i2], F["cell"][i2], U[i2], n_dec)
               for i2 in M.blocks_idx(rng2, len(y))])
res["(g)_boot_median_gap"] = float(np.median(fs) - f_vec)

# (f) 귀무 95% 분위(라벨 재배치 2,000회)와 위약 40회
rng3 = np.random.default_rng(M.SEED_P)
ncell = 7 * n_dec
cell_idx = [np.where(F["cell"] == c)[0] for c in range(ncell)]
k_per = [int(U[ix].sum()) for ix in cell_idx]
ps = np.empty(M.B)
for b in range(M.B):
    u2 = np.zeros(len(y), bool)
    for ix, k in zip(cell_idx, k_per):
        if k:
            u2[rng3.choice(ix, size=k, replace=False)] = True
    ps[b] = M.stat(y, F["wd"], F["cell"], u2, n_dec)
q95 = float(np.quantile(ps, .95))
rng4 = np.random.default_rng(496004)
hits = 0
fpl = []
for t in range(40):
    u2 = np.zeros(len(y), bool)
    for ix, k in zip(cell_idx, k_per):
        if k:
            u2[rng4.choice(ix, size=k, replace=False)] = True
    rp, _, _, _ = M.residuals(dict(F, U=u2))
    fp = float(rp[u2].mean())
    fpl.append(fp)
    hits += int(fp >= q95)
res["(f)_null_q95"] = q95
res["(f)_placebo_mean"] = float(np.mean(fpl))
res["(f)_false_positive"] = f"{hits}/40"

# (h) 날짜·요일 분포
res["(h)_monotonic"] = bool(np.all(np.diff(ds.astype("int64")) > 0))
res["(h)_first"] = str(ds[0]); res["(h)_last"] = str(ds[-1])
res["(h)_n_all"] = int(F["n_all"]); res["(h)_n_use"] = int(len(y))
res["(h)_weekend_rows"] = int(((wd == 5) | (wd == 6)).sum())
res["(h)_wd_counts"] = {k: int(v) for k, v in zip(["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"],
                                                  np.bincount(wd, minlength=7))}

# (i) 무보정 프리미엄 대 e495 +11.368
res["(i)_raw_premium"] = float(y[U].mean() - y[~U].mean())
res["(i)_diff_vs_e495"] = res["(i)_raw_premium"] - 11.368
res["f_vec"] = f_vec
res["f_indep"] = float(f_indep)
res["p_main_recompute"] = float(max(np.mean(fs <= 0), np.mean(ps >= f_vec)))

print(json.dumps(res, ensure_ascii=False, indent=1))
