"""e465 자기검정 — 사전등록 §7 (a)~(h). 판정 자체는 driver.py가 낸다.

사용: /home/rakazo/venv/bin/python selftest.py > selftest_out.txt
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
sys.path.insert(0, str(D))
spec = importlib.util.spec_from_file_location("e465d", D / "driver.py")
E = importlib.util.module_from_spec(spec)
spec.loader.exec_module(E)

out = {}
B458, F = E.B458, E.F


def load():
    dates, r, m9, rfb, sha, miss = B458.build()
    r0 = r / 1e4
    U = E.universe(dates, r0)
    names = E.pool_names(U)
    M = np.stack([U[n][0] for n in names])
    cumr, cann, Stot = E.prep(names, M, r)
    return dates, r, m9, rfb, U, names, M, cumr, cann, Stot


dates_i, r, m9, rfb, U, names, M, cumr, cann, Stot = load()
d64 = dates_i.astype("datetime64[D]")
yb, yr = E.year_bounds(d64, E.Y0, E.Y1)
start_idx = int(np.flatnonzero(d64 >= np.datetime64("1990-01-01", "D"))[0])

Ub, picks = E.build_book(d64, r, U, names, M, cumr, cann, Stot, yb, start_idx)
win = d64 >= np.datetime64("1990-01-01", "D")
u_w, r_w, rfb_w = Ub[win], r[win], rfb[win]
d_w = d64[win]
yrs = E.yrs_of(d_w)
g_b, _ = B458.gross(r_w, u_w, rfb_w, E.COST)
cg_b = E.cagr(g_b, yrs)

# (a) 누수: 1995년 이후 수익을 난수로 바꿔도 1990~1994 선택이 같다
r2 = r.copy()
mask95 = d64 >= np.datetime64("1995-01-01", "D")
rng = np.random.default_rng(99)
r2[mask95] = rng.normal(0, 100, size=int(mask95.sum()))
cumr2, cann2, Stot2 = E.prep(names, M, r2)
same = True
for y in range(1990, 1995):
    a = yb[y][0]
    p1, _ = E.select_at(a, names, cumr, cann, Stot)
    p2, _ = E.select_at(a, names, cumr2, cann2, Stot2)
    same &= [x[0] for x in p1] == [x[0] for x in p2]
out["a_leak"] = bool(same)

# (b) 항등: 해별 로그수익 합 = 전체
yr_win = yr[win]
tot = float(np.sum(g_b / 1e4))
part = sum(float(np.sum(g_b[yr_win == y] / 1e4)) for y in sorted(set(yr_win)))
out["b_identity_rel"] = abs(part / tot - 1.0)

# (c) 파이프라인: A9 고정 북 전 표본 CAGR = e461 9.786%
u9 = B458.union(m9, E.A9_NAMES)
g9, _ = B458.gross(r, u9, rfb, E.COST)
c9_full = E.cagr(g9, E.yrs_of(d64))
out["c_a9_cagr_full"] = c9_full
out["c_diff"] = abs(c9_full - 0.09786)

# (d) 주입: 북 날 +100bp
r3 = r.copy()
r3[Ub] += 100.0
book_by_year = {y: int(((yr_win == y) & u_w).sum()) for y in yb}
outs = {y: np.flatnonzero((yr_win == y) & ~u_w) for y in yb}
B = 500


def placebo_f(rr, seed, B):
    rngp = np.random.default_rng(seed)
    cg = np.empty(B)
    for b in range(B):
        pm = np.zeros(len(d_w), bool)
        for y in yb:
            k = book_by_year[y]
            if k:
                pm[rngp.choice(outs[y], size=k, replace=False)] = True
        cg[b] = E.cagr(B458.gross(rr[win], pm, rfb_w, E.COST)[0], yrs)
    cb = E.cagr(B458.gross(rr[win], u_w, rfb_w, E.COST)[0], yrs)
    return (cb - float(np.median(cg))) * 100.0, float(np.mean(cg >= cb))


f0, p0 = placebo_f(r, E.SEED_I, B)
f3, p3 = placebo_f(r3, E.SEED_I, B)
out["d_inject"] = dict(f=f3, baseline=f0, rise=f3 - f0, p=p3)

# (e) 귀무 보정: 무작위 9마스크 가짜 선택 20개 (비천문 후보 안에서만)
rngn = np.random.default_rng(E.SEED_N)
ps = []
for _ in range(20):
    fake = {y: list(rngn.choice(names, size=E.K, replace=False)) for y in yb}
    Uf, _ = E.build_book(d64, r, U, names, M, cumr, cann, Stot, yb, start_idx, sel_override=fake)
    uf_w = Uf[win]
    cf = E.cagr(B458.gross(r_w, uf_w, rfb_w, E.COST)[0], yrs)
    # 위약도 본 실행과 같은 해별 추출로 만든다(전 창 한 번에 뽑으면 고노출 가짜 북에서
    # pool < kf가 되어 뽑을 수 없다. 판정 전에 고친 구현 오류).
    cgp = np.empty(200)
    rngf = np.random.default_rng(E.SEED_N + 1)
    bk = {y: int(((yr_win == y) & uf_w).sum()) for y in yb}
    outs_f = {y: np.flatnonzero((yr_win == y) & ~uf_w) for y in yb}
    for b in range(200):
        pm = np.zeros(len(d_w), bool)
        for y in yb:
            k = min(bk[y], len(outs_f[y]))   # 가짜 북이 그 해를 다 덮으면(예: DOW 5개) 뽑을 날이 없다
            if k:
                pm[rngf.choice(outs_f[y], size=k, replace=False)] = True
        cgp[b] = E.cagr(B458.gross(r_w, pm, rfb_w, E.COST)[0], yrs)
    ps.append(float(np.mean(cgp >= cf)))
out["e_null_p_mean"] = float(np.mean(ps))
out["e_null_p"] = ps

# (f) 시드 교체
cg_alt = np.empty(2000)
rngs = np.random.default_rng(E.SEED_S)
for b in range(2000):
    pm = np.zeros(len(d_w), bool)
    for y in yb:
        k = book_by_year[y]
        if k:
            pm[rngs.choice(outs[y], size=k, replace=False)] = True
    cg_alt[b] = E.cagr(B458.gross(r_w, pm, rfb_w, E.COST)[0], yrs)
f_alt = (cg_b - float(np.median(cg_alt))) * 100.0
p_alt = float(np.mean(cg_alt >= cg_b))
out["f_seed_swap"] = dict(f=f_alt, p=p_alt)

# (g) 재현: 같은 시드로 두 번 뽑아 같다
def placebo_cg(seed, B=2000):
    rngr = np.random.default_rng(seed)
    cg = np.empty(B)
    for b in range(B):
        pm = np.zeros(len(d_w), bool)
        for y in yb:
            k = book_by_year[y]
            if k:
                pm[rngr.choice(outs[y], size=k, replace=False)] = True
        cg[b] = E.cagr(B458.gross(r_w, pm, rfb_w, E.COST)[0], yrs)
    return cg


cg_a = placebo_cg(E.SEED_B)
cg_b2 = placebo_cg(E.SEED_B)
out["g_repeat_diff"] = float(np.max(np.abs(cg_a - cg_b2)))
out["g_f_main"] = (cg_b - float(np.median(cg_a))) * 100.0
out["g_f_swap"] = (cg_b - float(np.median(cg_alt))) * 100.0

# (h) 후보 집합 무결성: 천문 0개, 비천문 수, 북에 천문 픽 0개
astro_in_pool = [n for n in names if U[n][1] in E.ASTRO_FAM]
astro_in_book = [n for v in picks.values() for n in v if U[n][1] in E.ASTRO_FAM]
out["h_pool"] = dict(n_names=len(names), n_universe=len(U),
                     astro_in_pool=astro_in_pool, astro_in_book_count=len(astro_in_book))

print(json.dumps(out, indent=1, ensure_ascii=False))
(D / "selftest.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
