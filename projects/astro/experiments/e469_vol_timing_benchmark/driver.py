"""e469 — A9 달력 선택 대 변동성 타이밍 반증 시험. prereg.md §e469_vol_timing_benchmark.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_B, SEED_R, SEED_I, SEED_S = 469001, 469002, 469003, 469004
B = 2000
BLOCK = 21
WIN = 20
DELTA = 1.00      # δ* %p/년
NOEFF = 0.30      # '증분 없음' 상한 문턱 %p
COST = 2.0
E461_A9_CAGR = 9.786
TR_PATH = Path(__file__).resolve().parents[4] / "data" / "raw" / "sp500_tr_yahoo_1d.csv"
SELFTEST_ROWS = [
    "(a) 노출 일수 항등",
    "(b) x_t 창이 t-1까지만 쓴다",
    "(c) 주입 검출과 무주입 불변",
    "(d) 귀무 위양성 20회",
    "(e) e461 A9 CAGR 재현",
    "(f) 같은 시드 재실행",
    "(g) 시드 교체 판정 일치",
]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
build_base, union, gross, cagr, mdd, years_of = (
    E.build, E.union, E.gross, E.cagr, E.mdd, E.years_of)
episodes = E.episodes


def vol_x(r, win=WIN):
    """x_t = r[t-win:t] 의 표준편차(bp). t 시점 값은 t-1까지만 쓴다. 앞 win일은 nan."""
    n = len(r)
    x = np.full(n, np.nan)
    for t in range(win, n):
        x[t] = float(np.std(r[t - win:t], ddof=1))
    return x


def top_set(x, valid, k):
    """valid 안에서 x 상위 k일."""
    idx = np.where(valid)[0]
    order = idx[np.argsort(-x[idx], kind="stable")]
    out = np.zeros(len(x), bool)
    out[order[:k]] = True
    return out


def boot_f(gA, gV, yrs, block=BLOCK, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    n = len(gA)
    nb = int(np.ceil(n / block))
    fb = np.empty(Bn)
    for b in range(Bn):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()[:n]
        fb[b] = (cagr(gA[idx], yrs) - cagr(gV[idx], yrs)) * 100.0
    p = 2.0 * min(float(np.mean(fb <= 0.0)), float(np.mean(fb >= 0.0)))
    return min(p, 1.0), float(fb.std(ddof=1)), fb


def judge(f, p, se, h1, h2):
    up = f + 1.96 * se
    if f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        return "달력 증분 있음"
    if f <= NOEFF and up < DELTA:
        return "달력 증분 없음(변동성 타이밍으로 설명)"
    if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        return "변동성 타이밍 우위"
    return "판별 불가"


def rho1(d):
    d = d - d.mean()
    return float(np.sum(d[1:] * d[:-1]) / np.sum(d * d))


def hac_ratio(d, L=30):
    d = d - d.mean()
    n = len(d)
    g0 = float(np.sum(d * d)) / n
    s = g0
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        gl = float(np.sum(d[l:] * d[:-l])) / n
        s += 2.0 * w * gl
    se_iid = np.sqrt(g0 / n)
    return float(np.sqrt(max(s, 0.0) / n) / se_iid)


def load_tr():
    import csv
    dts, cl = [], []
    with open(TR_PATH) as f:
        rd = csv.DictReader(f)
        for row in rd:
            v = float(row["close"])
            if v <= 0:
                continue
            dts.append(int(np.datetime64(row["date"], "D").astype(int)))
            cl.append(v)
    dt = np.array(dts)
    lp = np.log(np.array(cl))
    return dt[1:], np.diff(lp)


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build_base()
    n = len(r)
    x = vol_x(r)
    valid = ~np.isnan(x)

    U9_all = union(m, NAMES9)
    U9 = U9_all & valid
    NV = int(U9.sum())
    nv = int(valid.sum())
    V = top_set(x, valid, NV)

    yrs = years_of(dates[valid])
    gA, eA = gross(r, U9, rfb, COST)
    gV, eV = gross(r, V, rfb, COST)
    # 두 북 모두 같은 유효일 위에서만 잰다
    gA, gV = gA[valid], gV[valid]
    rv = r[valid]
    rfbv = rfb[valid]
    dts_v = dates[valid]
    xv = x[valid]

    cA, cV = cagr(gA, yrs), cagr(gV, yrs)
    f = (cA - cV) * 100.0
    p, sd, fb = boot_f(gA, gV, yrs)
    mde = 2.8 * sd

    split = np.datetime64(SPLIT, "D").astype(int)
    h1 = dts_v <= split
    h2 = ~h1
    f1 = (cagr(gA[h1], years_of(dts_v[h1])) - cagr(gV[h1], years_of(dts_v[h1]))) * 100.0
    f2 = (cagr(gA[h2], years_of(dts_v[h2])) - cagr(gV[h2], years_of(dts_v[h2]))) * 100.0
    rec = dts_v >= np.datetime64(RECENT, "D").astype(int)
    fR = (cagr(gA[rec], years_of(dts_v[rec])) - cagr(gV[rec], years_of(dts_v[rec]))) * 100.0

    d = gA - gV
    rh1, hc = rho1(d), hac_ratio(d)
    overlap = int((U9 & V).sum())

    bh = float(np.exp(np.sum(rv / 1e4) / yrs) - 1.0)
    out = dict(
        id="e469_vol_timing_benchmark",
        title="A9 달력 선택은 변동성 타이밍보다 나은가",
        window="%s~%s" % (str(np.datetime64(int(dts_v[0]), "D")), str(np.datetime64(int(dts_v[-1]), "D"))),
        n=int(len(dts_v)), n_valid=nv,
        mask_days=NV, vol_days=int(V.sum()),
        exposure_mask=float(U9.mean()), exposure_vol=float(V.mean()),
        overlap_days=overlap, overlap_share=float(overlap / max(NV, 1)),
        vol_win=WIN, block=BLOCK, B=B, seeds=[SEED_B, SEED_S],
        cagr_mask=cA * 100.0, cagr_vol=cV * 100.0, cagr_bh=bh * 100.0,
        mdd_mask=mdd(gA) * 100.0, mdd_vol=mdd(gV) * 100.0, mdd_bh=mdd(rv) * 100.0,
        ep_mask=episodes(U9[valid]), ep_vol=episodes(V[valid]),
        f_pct=f, p_boot=p, p_holm=min(1.0, p * 1.0), se=sd, mde=mde,
        f_h1=f1, f_h2=f2, split=SPLIT, f_recent=fR, recent=RECENT,
        mean_vol_day=xv[V[valid]].mean(), mean_mask_day=xv[U9[valid]].mean(),
        rho1=rh1, hac_se_ratio=hc,
        selftest={},
    )
    out["judge"] = judge(f, p, sd, f1, f2)

    # 강건성 (Holm 밖)
    p63, sd63, _ = boot_f(gA, gV, yrs, block=63, Bn=B, seed=SEED_R)
    out["sens"] = dict(
        block63_f=f, block63_se=sd63, block63_p=p63,
        recent_f=fR,
    )

    # 인과적 규칙: 과거 250일 분위 안에서 상위 26.59%
    q = NV / nv
    Vc = np.zeros(n, bool)
    xs = x
    for t in range(n):
        if not valid[t]:
            continue
        lo = max(WIN, t - 250)
        w = xs[lo:t]
        w = w[~np.isnan(w)]
        if len(w) < 60:
            continue
        rank = float(np.mean(w <= xs[t]))
        Vc[t] = rank >= (1.0 - q)
    Vc = Vc & valid
    gC, _ = gross(r, Vc, rfb, COST)
    gCl = gC[valid]
    cC = cagr(gCl, yrs)
    fC = (cA - cC) * 100.0
    out["sens"].update(causal_days=int(Vc.sum()), causal_share=float(Vc.mean()),
                       causal_f=fC, causal_cagr=cC * 100.0)

    # 겹침일 제외
    onlyA = U9 & ~V
    onlyV = V & ~U9
    sA = np.where(onlyA[valid])[0]
    sV = np.where(onlyV[valid])[0]
    out["sens"].update(
        only_mask_days=int(onlyA.sum()), only_vol_days=int(onlyV.sum()),
        only_mask_mean=float(rv[sA].mean()), only_vol_mean=float(rv[sV].mean()),
    )

    # 총수익 판본 (1988-01-04~, 강건성)
    try:
        tdt, tr = load_tr()
        tr = tr * 1e4
        end = int(np.datetime64("2026-10-22", "D").astype(int))
        k = tdt <= end
        tdt, tr = tdt[k], tr[k]
        MU = E.F.unit_masks(tdt, tr / 1e4)
        M36 = E.F.e336_masks(tdt)
        xm = tdt.astype("datetime64[D]")
        mo = xm.astype("datetime64[M]").astype(int) % 12 + 1
        dom = (xm - xm.astype("datetime64[M]")).astype(int) + 1
        mt = {
            "PH_PRE": MU["PH_PRE"], "T7": (mo == 7) & (dom <= 5), "SANTA": MU["SANTA"],
            "TOM": MU["TOM"], "WOM1xDOWF": M36["WOM1xDOWF"][0],
            "WOM1xDOWW": M36["WOM1xDOWW"][0], "WOM5xDOWW": M36["WOM5xDOWW"][0],
            "REBOUND": MU["REBOUND"], "FOMC": E.F.fomc_mask(tdt),
        }
        xt = vol_x(tr)
        vt = ~np.isnan(xt)
        Ut = union(mt, NAMES9) & vt
        Nt = int(Ut.sum())
        Vt = top_set(xt, vt, Nt)
        rfbt, misst = E.G.rf_daily(tdt, E.G.rf_table())
        yt = years_of(tdt[vt])
        gtA, _ = gross(tr, Ut, rfbt, COST)
        gtV, _ = gross(tr, Vt, rfbt, COST)
        cbA, cbV = cagr(gtA[vt], yt), cagr(gtV[vt], yt)
        out["sens"].update(total_return_window="%s~%s" % (str(np.datetime64(int(tdt[vt][0]), "D")), str(np.datetime64(int(tdt[vt][-1]), "D"))),
                           tr_cagr_mask=cbA * 100.0, tr_cagr_vol=cbV * 100.0,
                           tr_cagr_bh=float(np.exp(np.sum(tr[vt] / 1e4) / yt) - 1.0) * 100.0,
                           tr_f=(cbA - cbV) * 100.0, tr_days=int(Nt))
    except Exception as e:  # 자료가 없으면 서술만
        out["sens"]["total_return_error"] = repr(e)

    if selftest:
        out["selftest"] = run_selftest(dates, r, rfb, m, U9, V, valid, x, NV, rv, gA, gV,
                                       yrs, f, dts_v)

    return out


def run_selftest(dates, r, rfb, m, U9, V, valid, x, NV, rv, gA, gV, yrs, f, dts_v):
    st = {}
    st["a_count"] = dict(mask_days=int(U9.sum()), vol_days=int(V.sum()), NV=NV,
                         ok=bool(int(U9.sum()) == int(V.sum()) == NV))
    rng = np.random.default_rng(SEED_I)
    idx = np.where(valid)[0]
    pick = rng.choice(idx[200:], 200, replace=False)
    ok_b = True
    for t in pick:
        v = float(np.std(r[t - WIN:t], ddof=1))
        if abs(v - x[t]) > 1e-9:
            ok_b = False
            break
    v_with_t = float(np.std(r[pick[0] - WIN + 1:pick[0] + 1], ddof=1))
    st["b_window"] = dict(ok=ok_b, diff_with_t=float(v_with_t - x[pick[0]]))
    gA2 = gA.copy()
    inj = U9[valid]
    gA2[inj] += 30.0
    f_inj = (cagr(gA2, yrs) - cagr(gV, yrs)) * 100.0
    st["c_inject"] = dict(f=f, f_injected=f_inj, delta=float(f_inj - f), ok=bool(f_inj - f > 25.0))
    fp = []
    nv = int(valid.sum())
    for s in range(20):
        rng2 = np.random.default_rng(SEED_I + 100 + s)
        Vs = np.zeros(len(x), bool)
        Vs[rng2.choice(np.where(valid)[0], NV, replace=False)] = True
        gS, _ = gross(r, Vs, rfb, COST)
        fs = (cagr(gA, yrs) - cagr(gS[valid], yrs)) * 100.0
        pp, _, _ = boot_f(gA, gS[valid], yrs, Bn=400, seed=SEED_I + s)
        fp.append((fs, pp))
    st["d_null"] = dict(trials=len(fp), false_pos=int(sum(1 for a, b in fp if abs(a) >= DELTA and b < .05)),
                        max_abs=float(max(abs(a) for a, _ in fp)))
    cA_all = cagr(gross(r, union(m, NAMES9), rfb, COST)[0], years_of(dates))
    st["e_e461"] = dict(cagr_full=float(cA_all * 100), target=E461_A9_CAGR,
                        ok=bool(abs(cA_all * 100 - E461_A9_CAGR) < 0.01))
    p1, _, fb1 = boot_f(gA, gV, yrs, seed=SEED_B, Bn=200)
    p2, _, fb2 = boot_f(gA, gV, yrs, seed=SEED_B, Bn=200)
    st["f_seed"] = dict(max_abs_diff=float(np.max(np.abs(fb1 - fb2))),
                        ok=bool(np.max(np.abs(fb1 - fb2)) < 1e-9))
    p3, _, _ = boot_f(gA, gV, yrs, seed=SEED_S, Bn=200)
    st["g_swap"] = dict(p_base=p1, p_swap=p3, ok=bool((p1 < .05) == (p3 < .05)))
    return st


if __name__ == "__main__":
    st = len(sys.argv) > 1 and sys.argv[1] == "selftest"
    res = main(selftest=st)
    print(json.dumps(res, ensure_ascii=False, indent=1, default=float))
