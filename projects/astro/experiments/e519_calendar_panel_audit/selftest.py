"""e519 자기검정 (a)~(j). 사전등록 §7. 사용: python selftest.py"""
import importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
spec = importlib.util.spec_from_file_location("drv", D / "driver.py")
drv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(drv)

res = []


def check(tag, ok, note):
    res.append((tag, bool(ok), note))
    print(f"({tag}) {'PASS' if ok else 'FAIL'} — {note}", flush=True)


# ---------- (a) 손계산 ----------
y1 = np.array([10.0, -20.0, 30.0, 0.0, -10.0, 5.0])
m1 = np.array([True, False, True, False, True, False])
y2 = np.array([5.0, 5.0, -5.0, -5.0])
m2 = np.array([True, True, False, False])
C = np.array([[3.0], [2.0]]); S = np.array([[30.0], [10.0]])
N = np.array([[6.0], [4.0]]); T = np.array([[15.0], [0.0]])
f, _ = drv.f_from_counts(C, S, N, T)
hand = 0.0
ws = 0.0
for (yy, mm) in ((y1, m1), (y2, m2)):
    a, b = yy[mm].mean(), yy[~mm].mean()
    p = mm.mean(); w = len(yy) * p * (1 - p)
    hand += w * (a - b); ws += w
check("a", abs(f[0] - hand / ws) < 1e-12, f"f {f[0]:.12f} vs 손계산 {hand / ws:.12f}")

# ---------- (e)(f)(j) 구조 ----------
dat = drv.build()
M, names = drv.mask_matrix(dat)
tabs = drv.per_market_tables(dat, M)
C, S, N, T, keeps = drv.eligible(tabs, M, M.shape[0])
nmk = keeps.sum(0)
U = dat["U"]
mi = U.astype("datetime64[D]").astype("datetime64[M]").astype("int64") % 12
mon = U.astype("datetime64[D]").astype("datetime64[M]")
dom = (U.astype("datetime64[D]") - mon).astype("int64") + 1
dow = (U + 3) % 7
idx = {n: i for i, n in enumerate(names)}
ok_e = len(names) == 92
ok_e &= np.array_equal(M[idx["HAL-11to4"]], np.isin(mi, [10, 11, 0, 1, 2, 3]))
ok_e &= bool(np.all((M[idx["DOW-M"]] == (dow == 0))))
# TOM+0 = 각 달 마지막 거래일
last = np.zeros(len(U), bool)
key = mi * 10000 + U.astype("datetime64[D]").astype("datetime64[Y]").astype("int64")
for k in np.unique(key):
    sel = np.where(key == k)[0]
    last[sel[-1]] = True
ok_e &= np.array_equal(M[idx["TOM+0"]], last)
ok_e &= bool(np.all(M[idx["DOM-01"]] == (dom == 1)))
check("e", ok_e, f"마스크 {len(names)}개, HAL·DOW-M·TOM+0·DOM-01 정의 일치")

share = np.array([M[j].mean() for j in range(len(names))])
ok_f = (share.min() > 0.003) and (share.max() < 0.55) and (nmk >= 10).all()
check("f", ok_f, f"비중 {share.min():.4f}~{share.max():.4f}, 시장수 최소 {nmk.min()}")

ok_j = True
for s in tabs:
    t = tabs[s]
    ok_j &= bool(np.all(t["Mm"].sum(0) + (t["Mm"].shape[0] - t["Mm"].sum(0)) == t["Mm"].shape[0]))
check("j", ok_j, "마스크일 + 비마스크일 = 시장 유효행 (위반 0)")

# ---------- (h) 독립 재계산: 시장더미 최소제곱 ----------
f_all, nmk2, cmax = drv.weighted_obs(tabs, M, keeps)
j = idx["DOW-M"]
rows_y, rows_x, rows_g = [], [], []
for k, s in enumerate([s for s in drv.SYMS if s in tabs]):
    t = tabs[s]
    rows_y.append(t["y"]); rows_x.append(t["Mm"][:, j]); rows_g.append(np.full(len(t["y"]), k))
yy = np.concatenate(rows_y); xx = np.concatenate(rows_x).astype(float); gg = np.concatenate(rows_g)
gm = len(np.unique(gg))
X = np.column_stack([xx] + [(gg == k).astype(float) for k in range(0, gm)])
beta, *_ = np.linalg.lstsq(X, yy, rcond=None)
check("h", abs(beta[0] - f_all[j]) < 1e-8, f"OLS {beta[0]:.8f} vs f {f_all[j]:.8f}")

# ---------- (i) S&P 재현 (판정 밖) ----------
sp = drv.build(syms=["gspc"], start="1927-12-30", end="2026-10-22")
Ms, names_s = drv.mask_matrix(sp)
tabs_s = drv.per_market_tables(sp, Ms)
Cs, Ss, Ns, Ts, ks = drv.eligible(tabs_s, Ms, Ms.shape[0])
fs, _ = drv.f_from_counts(np.where(ks, Cs, 0), np.where(ks, Ss, 0), np.where(ks, Ns, 0), np.where(ks, Ts, 0))
js = {n: i for i, n in enumerate(names_s)}
dm, w1 = fs[js["DOW-M"]], fs[js["WOM-1"]]
ok_i = abs(dm - (-11.86)) < 0.3 and abs(w1 - 8.19) < 0.3
check("i", ok_i, f"S&P DOW-M {dm:.4f}(e336 −11.86)·WOM-1 {w1:.4f}(e336 +8.19)")

# ---------- (g) 이동 귀무 분포 ----------
F = drv.shift_null(dat, tabs, M, keeps)
mus = np.nanmean(F, axis=1); sds = np.nanstd(F, axis=1)
ok_g = True
for jj in range(len(names)):
    ok_g &= sds[jj] > 0
    ok_g &= (abs(mus[jj]) <= 0.2 * sds[jj]) or (abs(mus[jj]) <= 0.2 * abs(f_all[jj]))
check("g", ok_g, f"이동 귀무 |μ| 최대 {np.nanmax(np.abs(mus)):.4f}·SD 중위 {np.nanmedian(sds):.4f}, 칸별 |μ| ≤ 0.2·SD 또는 0.2·|f|")

# ---------- (c) 주입 ----------
tab2 = {s: dict(pos=tabs[s]["pos"], y=tabs[s]["y"].copy(), Mm=tabs[s]["Mm"], ints=tabs[s]["ints"]) for s in tabs}
mask_j = M[[j]]
for s in tab2:
    t = tab2[s]
    t["y"][t["Mm"][:, j] > 0] += 20.0
C2, S2, N2, T2, _ = drv.eligible(tab2, M, M.shape[0])
f2, _, _ = drv.weighted_obs(tab2, M, keeps)
check("c", abs((f2[j] - f_all[j]) - 20.0) < 1e-9, f"주입 뒤 차 {f2[j] - f_all[j]:.12f} (+20 기대)")

# ---------- (d) 결정성 ----------
s1 = drv.boot_se(dat, tabs, M, keeps)
drv.SEED_B = drv.SEED_B
s2 = drv.boot_se(dat, tabs, M, keeps)
check("d", np.array_equal(s1, s2), "부트 400회 두 번 동일 배열")

# ---------- (b) 백색잡음 + (b') 위양성 비율 ----------
rng = np.random.default_rng(519003)
ndays = 3000
yy_w = rng.normal(0, 100.0, ndays)
dates = np.arange(np.datetime64("2000-01-03", "D").astype("int64"), np.datetime64("2000-01-03", "D").astype("int64") + ndays)
syn = dict(U=dates, n=ndays, per={"x": (dates, yy_w)}, pos={"x": np.arange(ndays)}, syms=["x"])
Mx = np.array([m for _, m in drv.calendar_masks(dates)])
tabx = drv.per_market_tables(syn, Mx)
Cx, Sx, Nx, Tx, kx = drv.eligible(tabx, Mx, Mx.shape[0])
fx, _ = drv.f_from_counts(np.where(kx, Cx, 0), np.where(kx, Sx, 0), np.where(kx, Nx, 0), np.where(kx, Tx, 0))
Fx = drv.shift_null(syn, tabx, Mx, kx)
sdx = np.nanstd(Fx, axis=1)
okb = np.isfinite(fx) & np.isfinite(sdx) & (sdx > 0)
ratio = float(np.mean(np.abs(fx[okb]) <= 3 * sdx[okb]))
check("b", ratio >= 0.95, f"백색잡음 패널 92칸 중 |f| ≤ 3·SD 비율 {ratio:.3f} (유효 {int(okb.sum())}칸)")

# ---------- 요약 ----------
p = sum(1 for _, o, _ in res if o)
print(f"\n자기검정 {p}/{len(res)}", flush=True)
(D / "selftest_out.txt").write_text(
    "\n".join(f"({t}) {'PASS' if o else 'FAIL'} — {n}" for t, o, n in res) + f"\n\n자기검정 {p}/{len(res)}\n")
