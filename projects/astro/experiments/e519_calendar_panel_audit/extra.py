"""e519 보조 계산(판정 밖): p_boot·반쪽·시장별 f·참고 통계. 사용: python extra.py"""
import importlib.util, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
spec = importlib.util.spec_from_file_location("drv", D / "driver.py")
drv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drv)

dat = drv.build()
M, names = drv.mask_matrix(dat)
tabs = drv.per_market_tables(dat, M)
C, S, N, T, keeps = drv.eligible(tabs, M, M.shape[0])
f, nmk, _ = drv.weighted_obs(tabs, M, keeps)
idx = {n: i for i, n in enumerate(names)}

# 부트 표본(p_boot) — 같은 시드 400회
rng = np.random.default_rng(drv.SEED_B)
n = dat["n"]; nb = n // drv.BLOCKD + 1
pre = {}
for s in dat["syms"]:
    t = tabs[s]
    blk = t["pos"] // drv.BLOCKD
    order = np.argsort(blk, kind="stable")
    Mm = t["Mm"][order]; ys = t["y"][order]; bs = blk[order]
    starts = np.r_[0, np.where(np.diff(bs) != 0)[0] + 1]
    cnt = np.add.reduceat(Mm, starts, axis=0)
    sm = np.add.reduceat(Mm * ys[:, None], starts, axis=0)
    rows = np.add.reduceat(np.ones(len(ys)), starts)
    yb = np.add.reduceat(ys, starts)
    Cb = np.zeros((nb, M.shape[0])); Sb = np.zeros((nb, M.shape[0]))
    Rb = np.zeros(nb); Yb = np.zeros(nb)
    ids = bs[starts]
    Cb[ids] = cnt; Sb[ids] = sm; Rb[ids] = rows; Yb[ids] = yb
    pre[s] = (Cb, Sb, Rb, Yb)
draws = np.empty((400, M.shape[0]))
for i in range(400):
    pick = rng.integers(0, nb, nb)
    Cs, Ss, Ns, Ts = [], [], [], []
    for s in dat["syms"]:
        Cb, Sb, Rb, Yb = pre[s]
        Cs.append(Cb[pick].sum(0)); Ss.append(Sb[pick].sum(0))
        Ns.append(np.full(M.shape[0], Rb[pick].sum())); Ts.append(np.full(M.shape[0], Yb[pick].sum()))
    kk = np.array([keeps[dat["syms"].index(s)] for s in dat["syms"]])
    fb, _ = drv.f_from_counts(np.where(kk, np.array(Cs), 0), np.where(kk, np.array(Ss), 0),
                              np.where(kk, np.array(Ns), 0), np.where(kk, np.array(Ts), 0))
    draws[i] = fb
se = np.nanstd(draws, axis=0, ddof=1)
p_boot = np.array([np.mean(np.abs(draws[:, j] - f[j]) >= abs(f[j])) if np.isfinite(f[j]) else 1.0
                   for j in range(M.shape[0])])

h1 = drv.half_f(dat, tabs, M, keeps, 0)
h2 = drv.half_f(dat, tabs, M, keeps, 1)

rows = []
for j, nm in enumerate(names):
    rows.append(dict(mask=nm, f=None if not np.isfinite(f[j]) else round(float(f[j]), 4),
                     se=round(float(se[j]), 4), mde=round(2.8 * float(se[j]), 4),
                     p_boot=round(float(p_boot[j]), 4),
                     h1=round(float(h1[j]), 4), h2=round(float(h2[j]), 4),
                     n_mask=int(C[:, j].max())))
rows.sort(key=lambda r: (r["p_boot"] if r["p_boot"] is not None else 1))
for r in rows[:15]:
    print(f"{r['mask']:>14s} f {r['f']:8.4f} se {r['se']:7.4f} mde {r['mde']:8.4f} "
          f"p_boot {r['p_boot']:.4f} halves {r['h1']:8.4f}/{r['h2']:8.4f}")

# 시장별 f (핵심 칸)
key = ["DOW-M", "WOM-1", "TOM+0", "TOM+1", "HAL-11to4", "MON-09", "WOM4xDOWM", "DOW-F"]
per_market = {}
for k in key:
    j = idx[k]
    d = {}
    for s in dat["syms"]:
        t = tabs[s]
        kk = keeps[dat["syms"].index(s)][j]
        if not kk:
            continue
        c = t["Mm"][:, j].sum(); nn = len(t["y"])
        a = t["Mm"][:, j] @ t["y"] / c
        b = (t["y"].sum() - t["Mm"][:, j] @ t["y"]) / (nn - c)
        d[s] = round(float(a - b), 3)
    per_market[k] = d

# 참고: 같은 창 S&P 사고보유
d, y = drv.load_market(drv.BUNDLE / "gspc.csv")
sel = (d >= np.datetime64(drv.START, "D").astype("int64")) & (d <= np.datetime64(drv.END, "D").astype("int64"))
dd, yy = d[sel], y[sel]
px = np.exp(np.r_[0, np.cumsum(yy)] / 1e4) * 1.0
cagr = 100 * ((px[-1] / px[0]) ** (252 / len(yy)) - 1)
peak = np.maximum.accumulate(px)
mdd = 100 * float(np.min(px / peak - 1))
sp = dict(n=int(len(yy)), start=str(np.datetime64(int(dd[0]), "D")), end=str(np.datetime64(int(dd[-1]), "D")),
          multiple=round(float(px[-1] / px[0]), 4), cagr=round(float(cagr), 4), mdd=round(mdd, 4))
print("S&P 사고보유", sp)

out = dict(rows=rows, p_boot=[round(float(x), 5) for x in p_boot],
           per_market=per_market, sp=sp,
           counts=dict(holm_lt05=int(0), mde_le5=int((2.8 * se <= 5).sum()), mde_le8=int((2.8 * se <= 8).sum())))
main = json.loads((D / "main.json").read_text())
out["counts"]["holm_lt05"] = int(sum(1 for x in main["holm"] if x < 0.05))
(D / "extra.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print("counts", out["counts"])
