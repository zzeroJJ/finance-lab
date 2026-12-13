"""e561 — A9 9마스크 마스크일 프리미엄은 시가 갭에 실리는가, 장중에 실리는가.

주 통계량(연속값 f 하나): f = f_I − f_G, bp.
  다리 G(갭)   : yg = 100*ln(Open_t / Close_{t-1}) − rf_t   (bp, 무위험은 밤에 붙는다)
  다리 I(장중) : yi = 100*ln(Close_t / Open_t)              (bp)
  각 다리 f_leg = mean(y_leg − ctrl_leg(cell) | 마스크일).
  yg + yi = 100*ln(Close_t/Close_{t-1}) − rf_t = e560 의 y 이므로 f_I + f_G = e560 의 f.
cell = (직전 21거래일 일별수익 SD 5분위) x (연대 10), ctrl = 같은 cell 비마스크일 평균.
마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC).

사용: python driver.py [power|main|sens|permask|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
E458 = D.parent / "e458_phpre_book_marginal"
E560 = D.parent / "e560_mask_vol"
RAW = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

START_LABEL = "1928-01-03"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
MIN_CELL = 30
Q_NQ = 5
VOLWIN = 21
DELTA = 10.00
SEED_B, SEED_P = 561001, 561002
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
S = imp("e560d", E560 / "driver.py")


def years(dt64):
    return dt64.astype("datetime64[Y]").astype(int) + 1970


def load_legs(dates_expected):
    d = pd.read_csv(RAW, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0]
    dt = d["Date"].values.astype("datetime64[D]").astype("int64")
    o = d["Open"].values.astype(float)
    c = d["Close"].values.astype(float)
    assert (o > 0).all() and (c > 0).all(), "open/close 에 0 이하가 있다"
    yg = 1e4 * np.log(o[1:] / c[:-1])
    yi = 1e4 * np.log(c[1:] / o[1:])
    dt1 = dt[1:]
    keep = dt1 <= int(np.datetime64(END_LABEL, "D").astype(int))
    yg, yi, dt1 = yg[keep], yi[keep], dt1[keep]
    assert np.array_equal(dt1, dates_expected), "행 정렬이 e458 dates 와 다르다"
    return yg, yi


def build(volwin=VOLWIN, nq=Q_NQ, use_decade=True, use_rf=True, since=None, min_cell=MIN_CELL):
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES9)
    yg0, yi0 = load_legs(dates)
    yg = yg0 - rfb if use_rf else yg0.copy()
    yi = yi0.copy()
    # cell 조건 변수는 e560 과 같은 총수익 r 로 만든다(셀 동일성 확보)
    c1 = np.concatenate([[0.0], np.cumsum(r)])
    c2 = np.concatenate([[0.0], np.cumsum(r * r)])
    prior = np.full(len(r), np.nan)
    idx = np.arange(volwin, len(r))
    s1 = c1[idx] - c1[idx - volwin]
    s2 = c2[idx] - c2[idx - volwin]
    var = (s2 - s1 * s1 / volwin) / (volwin - 1)
    prior[idx] = np.sqrt(np.maximum(var, 0.0))
    ok = np.isfinite(yg) & np.isfinite(yi) & np.isfinite(prior)
    if since is not None:
        ok &= dates >= int(np.datetime64(since, "D").astype(int))
    sel = np.where(ok)[0]
    ds = dates[sel].astype("datetime64[D]")
    ygs, yis, us, pr = yg[sel], yi[sel], U[sel], prior[sel]
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    edges = np.quantile(pr, np.linspace(0, 1, nq + 1)[1:-1])
    q = np.searchsorted(edges, pr, side="right")
    n_dec = len(decs) if use_decade else 1
    cell = q * n_dec + (dec_idx if use_decade else 0)
    return dict(dates=ds, yg=ygs, yi=yis, r_use=r[sel], rfb_use=rfb[sel], U=us, prior=pr, q=q, cell=cell, nq_=nq,
                n_dec=n_dec, decs=decs, edges=edges, rf_miss=miss, sha_sp=sha_sp,
                n_all=len(dates), mask_all=int(U.sum()), min_cell=min_cell)


def legs(F):
    yg, yi, q, cell, U = F["yg"], F["yi"], F["q"], F["cell"], F["U"]
    nq, nd, mc = F["nq_"], F["n_dec"], F["min_cell"]
    cg, cnt_nm, ok = S.control_means(yg, q, cell, U, nq, nd, mc)
    ci, _, _ = S.control_means(yi, q, cell, U, nq, nd, mc)
    rg = yg - cg[cell]
    ri = yi - ci[cell]
    return rg, ri, cnt_nm, ok


def stat(rg, ri, U):
    if not (np.isfinite(rg[U]).all() and np.isfinite(ri[U]).all()):
        return np.nan
    return float(ri[U].mean() - rg[U].mean())


def stat_on(F, idx):
    yg, yi, q, cell = F["yg"][idx], F["yi"][idx], F["q"][idx], F["cell"][idx]
    U = F["U"][idx]
    cg, _, _ = S.control_means(yg, q, cell, U, F["nq_"], F["n_dec"], F["min_cell"])
    ci, _, _ = S.control_means(yi, q, cell, U, F["nq_"], F["n_dec"], F["min_cell"])
    return stat(yg - cg[cell], yi - ci[cell], U)


def power(F):
    rg, ri, cnt_nm, ok = legs(F)
    U = F["U"]
    sd_g = float(rg[U].std(ddof=1))
    sd_i = float(ri[U].std(ddof=1))
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat_on(F, idx) for idx in S.blocks_idx(rng, len(F["yg"]), block=BLOCK, b=B)])
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd_gap=sd_g, sd_intra=sd_i, se=se, mde=K_MDE * se, n=int(len(F["yg"])),
                mask=int(U.sum()), mask_share=float(U.mean()),
                cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~ok).sum()))


def main():
    F = build()
    yg, yi, U, ds = F["yg"], F["yi"], F["U"], F["dates"]
    rg, ri, cnt_nm, ok = legs(F)
    f_g = float(rg[U].mean())
    f_i = float(ri[U].mean())
    f = f_i - f_g
    n = len(yg)
    rng = np.random.default_rng(SEED_B)
    idxs = S.blocks_idx(rng, n, block=BLOCK, b=B)
    fs = np.array([stat_on(F, idx) for idx in idxs])
    fgs = np.array([S.stat(yg[idx], F["q"][idx], F["cell"][idx], U[idx], F["nq_"], F["n_dec"])
                    for idx in S.blocks_idx(np.random.default_rng(SEED_B), n, block=BLOCK, b=B)])
    fis = np.array([S.stat(yi[idx], F["q"][idx], F["cell"][idx], U[idx], F["nq_"], F["n_dec"])
                    for idx in S.blocks_idx(np.random.default_rng(SEED_B), n, block=BLOCK, b=B)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - f) >= abs(f)))

    # 셀 안 라벨 순열(마스크 개수를 cell 별로 유지)
    rng2 = np.random.default_rng(SEED_P)
    ncell = F["nq_"] * F["n_dec"]
    cell_idx = [np.where(F["cell"] == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    pn = np.empty(B)
    for b in range(B):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        cg, _, _ = S.control_means(yg, F["q"], F["cell"], u2, F["nq_"], F["n_dec"], F["min_cell"])
        ci, _, _ = S.control_means(yi, F["q"], F["cell"], u2, F["nq_"], F["n_dec"], F["min_cell"])
        pn[b] = stat(yg - cg[F["cell"]], yi - ci[F["cell"]], u2)
    p_null = float(np.mean(np.abs(pn) >= abs(f)))
    p_main = max(p_boot, p_null)

    split = np.datetime64(SPLIT, "D")
    d_ = ri - rg
    h1 = (ds < split) & U
    h2 = (ds >= split) & U
    total = yg + yi
    f_total = S.stat(total, F["q"], F["cell"], U, F["nq_"], F["n_dec"])
    out = dict(
        experiment="e561_mask_gap_split", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask_use=int(U.sum()), mask_all=F["mask_all"],
        mask_share=float(U.mean()), cells=ncell, small_cells=int((~ok).sum()),
        q_edges=[float(x) for x in F["edges"]],
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_gap=f_g, se_gap=float(np.nanstd(fgs, ddof=1)),
        f_intra=f_i, se_intra=float(np.nanstd(fis, ddof=1)),
        f_sum=f_g + f_i, f_total_e560_cell=f_total,
        additivity_err=float(abs(f_g + f_i - f_total)),
        f_h1=float(d_[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(d_[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA,
        raw_gap_mask=float(yg[U].mean()), raw_gap_non=float(yg[~U].mean()),
        raw_intra_mask=float(yi[U].mean()), raw_intra_non=float(yi[~U].mean()),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, seed=SEED_B, b=B):
    f_g, f_i = _legs_f(F)
    rng = np.random.default_rng(seed)
    fs = np.array([stat_on(F, idx) for idx in S.blocks_idx(rng, len(F["yg"]), block=block, b=b)])
    return float(f_i - f_g), float(np.nanstd(fs, ddof=1))


def _legs_f(F):
    rg, ri, _, _ = legs(F)
    U = F["U"]
    return float(rg[U].mean()), float(ri[U].mean())


def sens():
    out = {}
    out["base"] = _f_se(build())
    out["volwin10"] = _f_se(build(volwin=10))
    out["volwin63"] = _f_se(build(volwin=63))
    out["no_decade"] = _f_se(build(use_decade=False))
    out["decile"] = _f_se(build(nq=10))
    out["raw_return"] = _f_se(build(use_rf=False))
    out["min_cell100"] = _f_se(build(min_cell=100))
    out["block63"] = _f_se(build(), block=63)
    out["since1960"] = _f_se(build(since="1960-01-01"))
    F = build()
    dates = F["dates"]
    excl = np.zeros(len(dates), bool)
    for a, z in (("1929-10-01", "1929-12-31"), ("1987-10-01", "1987-10-31"),
                 ("2000-03-01", "2000-04-30"), ("2008-09-01", "2009-06-30")):
        excl |= (dates >= np.datetime64(a, "D")) & (dates <= np.datetime64(z, "D"))
    keep = ~excl
    F3 = dict(F)
    for k in ("yg", "yi", "q", "cell", "U", "prior", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    return out


def per_mask():
    dates, r, m, rfb, sha_sp, miss = E.build()
    F0 = build()
    idx_full = np.searchsorted(dates, F0["dates"].astype("int64"))
    rows = {}
    for name in NAMES9:
        F = dict(F0)
        F["U"] = m[name][idx_full]
        rg, ri, _, _ = legs(F)
        U = F["U"]
        f = float(ri[U].mean() - rg[U].mean())
        rng = np.random.default_rng(SEED_B)
        fs = np.array([stat_on(F, idx) for idx in S.blocks_idx(rng, len(F["yg"]), block=BLOCK, b=400)])
        rows[name] = dict(f=f, f_gap=float(rg[U].mean()), f_intra=float(ri[U].mean()),
                          se=float(np.nanstd(fs, ddof=1)), n=int(U.sum()))
    return rows


def bydecade():
    F = build()
    rg, ri, _, _ = legs(F)
    U, ds = F["U"], F["dates"]
    dec = (ds.astype("datetime64[Y]").astype(int) + 1970) // 10 * 10
    rows = {}
    for d in sorted(set(dec.tolist())):
        sel = (dec == d) & U
        if sel.sum() < 20:
            continue
        rows[str(d)] = dict(f=float(ri[sel].mean() - rg[sel].mean()),
                            f_gap=float(rg[sel].mean()), f_intra=float(ri[sel].mean()),
                            n=int(sel.sum()))
    return rows


def selftest():
    F = build()
    yg, yi, q, cell, U, ds = F["yg"], F["yi"], F["q"], F["cell"], F["U"], F["dates"]
    n = len(yg)
    out = {}
    # (a) e560 총수익 f 재현과 두 다리 합
    rg, ri, cnt_nm, ok = legs(F)
    f_g, f_i = float(rg[U].mean()), float(ri[U].mean())
    total = yg + yi
    f_t = S.stat(total, q, cell, U, F["nq_"], F["n_dec"])
    out["a_f_gap"] = f_g
    out["a_f_intra"] = f_i
    out["a_f_total_cell"] = f_t
    out["a_additivity_err"] = abs(f_g + f_i - f_t)
    out["a_ok"] = bool(out["a_additivity_err"] < 1e-9)
    # (b) cell 평균 손계산 대조(두 다리)
    ctrlg = S.control_means(yg, q, cell, U, F["nq_"], F["n_dec"], F["min_cell"])[0]
    ctrli = S.control_means(yi, q, cell, U, F["nq_"], F["n_dec"], F["min_cell"])[0]
    err = 0.0
    for c in np.where(ok)[0]:
        s = (cell == c) & (~U)
        err = max(err, abs(ctrlg[c] - yg[s].mean()), abs(ctrli[c] - yi[s].mean()))
    out["b_cell_mean_err"] = float(err)
    out["b_ok"] = bool(err < 1e-9)
    # (c) 주입: 장중 +10bp → f +10, 갭 +10bp → f −10
    yi2 = yi.copy(); yi2[U] += 10.0
    yg2 = yg.copy(); yg2[U] += 10.0
    f_i2 = stat_on(dict(F, yi=yi2), np.arange(n))
    f_g2 = stat_on(dict(F, yg=yg2), np.arange(n))
    f0 = stat_on(F, np.arange(n))
    out["c_inject_intra"] = float(f_i2 - f0)
    out["c_inject_gap"] = float(f_g2 - f0)
    out["c_ok"] = bool(abs(out["c_inject_intra"] - 10.0) < 1e-9 and abs(out["c_inject_gap"] + 10.0) < 1e-9)
    # (d) 부트 결정성
    rng = np.random.default_rng(SEED_B)
    idxs = S.blocks_idx(rng, n, block=BLOCK, b=50)
    s1 = np.array([stat_on(F, i) for i in idxs])
    s2 = np.array([stat_on(F, i) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    # (e) 유니온
    dates, r0, m, rfb, sha_sp, miss = E.build()
    OR = np.zeros(len(dates), bool)
    for k in NAMES9:
        OR |= m[k]
    Uf = E.union(m, NAMES9)
    out["e_union_eq_or"] = bool(np.array_equal(OR, Uf))
    out["e_each_in_union"] = bool(all(int((m[k] & ~Uf).sum()) == 0 for k in NAMES9))
    # (f) 분위 크기
    sz = np.bincount(q, minlength=F["nq_"]) / q.size
    out["f_quintile_share"] = [round(float(x), 4) for x in sz]
    out["f_ok"] = bool(np.all(np.abs(sz - 1 / F["nq_"]) <= 0.01))
    # (g) 순열 분포 중앙값
    rng2 = np.random.default_rng(SEED_P)
    ncell = F["nq_"] * F["n_dec"]
    cell_idx = [np.where(cell == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    pn = np.empty(200)
    for b in range(200):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        cg2, _, _ = S.control_means(yg, q, cell, u2, F["nq_"], F["n_dec"], F["min_cell"])
        ci2, _, _ = S.control_means(yi, q, cell, u2, F["nq_"], F["n_dec"], F["min_cell"])
        pn[b] = stat(yg - cg2[cell], yi - ci2[cell], u2)
    out["g_perm_median"] = float(np.median(pn))
    out["g_perm_ok"] = bool(abs(out["g_perm_median"]) <= max(0.2 * abs(f_i - f_g), 0.0005))
    # (h) 작은 cell
    out["h_small_cells"] = int((~ok).sum())
    # (i) 반쪽 합
    split = np.datetime64(SPLIT, "D")
    out["i_mask_h1"] = int(((ds < split) & U).sum())
    out["i_mask_h2"] = int(((ds >= split) & U).sum())
    out["i_ok"] = bool(out["i_mask_h1"] + out["i_mask_h2"] == int(U.sum()))
    # (j) 결측
    out["j_nan_legs"] = int((~np.isfinite(yg)).sum() + (~np.isfinite(yi)).sum())
    out["j_ok"] = bool(out["j_nan_legs"] == 0 and (~np.isfinite(F["prior"])).sum() == 0)
    # (k) cell 수
    out["k_cells"] = int(ncell)
    out["k_ok"] = bool(ncell == 55)
    # (l) 항등: 두 다리 합 + 무위험 = 총수익
    lerr = np.max(np.abs(yg + yi + F["rfb_use"] - F["r_use"]))
    out["l_sum_err"] = float(lerr)
    out["l_ok"] = bool(lerr < 1e-9)
    out["all_ok"] = bool(all([out["a_ok"], out["b_ok"], out["c_ok"], out["d_bit_identical"],
                              out["e_union_eq_or"], out["e_each_in_union"], out["f_ok"],
                              out["g_perm_ok"], out["i_ok"], out["j_ok"], out["k_ok"]]))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(build()), ensure_ascii=False, indent=1))
    elif mode == "main":
        main()
    elif mode == "sens":
        print(json.dumps(sens(), ensure_ascii=False, indent=1))
    elif mode == "permask":
        print(json.dumps(per_mask(), ensure_ascii=False, indent=1))
    elif mode == "bydecade":
        print(json.dumps(bydecade(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        selftest()
    else:
        raise SystemExit(f"unknown mode {mode}")
