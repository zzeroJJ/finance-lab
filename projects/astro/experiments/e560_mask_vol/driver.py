"""e560 — A9 9마스크 마스크일 프리미엄이 직전 21거래일 실현변동성 분위를 맞춰도 남는가(변동성 위험 설명 검정).

주 통계량 f = mean_i(y_i - ctrl(cell_i) | 마스크일), bp/일.
y = 일별 로그 초과수익(bp), cell = (직전 21거래일 실현변동성 SD 분위 5) x (연대 10).
ctrl(cell) = 같은 cell 의 비마스크일 y 평균. cell 의 비마스크일이 30일 미만이면 분위만 맞춘 통제로 대체.
마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC).

사용: python driver.py [power|main|verify|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"

START_LABEL = "1928-01-03"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
MIN_CELL = 30
Q_NQ = 5
VOLWIN = 21
DELTA = 5.00
SEED_B, SEED_P = 560001, 560002
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")


def years(dt64):
    return dt64.astype("datetime64[Y]").astype(int) + 1970


def build_full(nq=Q_NQ, volwin=VOLWIN, use_decade=True, use_rf=True, since=None):
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES9)
    y = r - rfb if use_rf else r.copy()
    ok = np.isfinite(y)
    c1 = np.concatenate([[0.0], np.cumsum(r)])
    c2 = np.concatenate([[0.0], np.cumsum(r * r)])
    prior = np.full(len(y), np.nan)
    idx = np.arange(volwin, len(y))
    s1 = c1[idx] - c1[idx - volwin]
    s2 = c2[idx] - c2[idx - volwin]
    var = (s2 - s1 * s1 / volwin) / (volwin - 1)
    prior[idx] = np.sqrt(np.maximum(var, 0.0))
    ok &= np.isfinite(prior)
    if since is not None:
        ok &= dates >= int(np.datetime64(since, "D").astype(int))
    sel = np.where(ok)[0]
    ds = dates[sel].astype("datetime64[D]")
    ys, us, pr = y[sel], U[sel], prior[sel]
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    edges = np.quantile(pr, np.linspace(0, 1, nq + 1)[1:-1])
    q = np.searchsorted(edges, pr, side="right")
    n_dec = len(decs) if use_decade else 1
    cell = q * n_dec + (dec_idx if use_decade else 0)
    return dict(dates=ds, y=ys, U=us, prior=pr, q=q, cell=cell, nq_=nq, masks=m,
                n_dec=n_dec, decs=decs, edges=edges, rf_miss=miss, sha_sp=sha_sp,
                n_all=len(dates), mask_all=int(U.sum()),
                core=dict(r_all=r, rfb=rfb))


def control_means(y, q, cell, is_mask, nq, n_dec, min_cell=MIN_CELL):
    ncell = nq * n_dec
    cnt_all = np.bincount(cell, minlength=ncell).astype(float)
    sum_all = np.bincount(cell, weights=y, minlength=ncell)
    cnt_m = np.bincount(cell[is_mask], minlength=ncell).astype(float)
    sum_m = np.bincount(cell[is_mask], weights=y[is_mask], minlength=ncell)
    cnt_nm = cnt_all - cnt_m
    sum_nm = sum_all - sum_m
    ok = cnt_nm >= min_cell
    ctrl = np.full(ncell, np.nan)
    ctrl[ok] = sum_nm[ok] / cnt_nm[ok]
    if (~ok).any():
        cntq = np.bincount(q, minlength=nq).astype(float)
        sumq = np.bincount(q, weights=y, minlength=nq)
        cntqm = np.bincount(q[is_mask], minlength=nq).astype(float)
        sumqm = np.bincount(q[is_mask], weights=y[is_mask], minlength=nq)
        pool = (sumq - sumqm) / np.maximum(cntq - cntqm, 1.0)
        q_of_cell = np.repeat(np.arange(nq), n_dec)
        bad = ~ok
        ctrl[bad] = pool[q_of_cell[bad]]
    return ctrl, cnt_nm, ok


def stat(y, q, cell, is_mask, nq, n_dec):
    ctrl, _, _ = control_means(y, q, cell, is_mask, nq, n_dec)
    r = y - ctrl[cell]
    if not np.isfinite(r[is_mask]).all():
        return np.nan
    return float(r[is_mask].mean())


def residuals(F, min_cell=MIN_CELL):
    ctrl, cnt_nm, ok = control_means(F["y"], F["q"], F["cell"], F["U"], F["nq_"], F["n_dec"], min_cell)
    return F["y"] - ctrl[F["cell"]], ctrl, cnt_nm, ok


def blocks_idx(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    out = []
    for _ in range(b):
        starts = rng.integers(0, n - block + 1, nb)
        out.append(np.concatenate([np.arange(s, s + block) for s in starts])[:n])
    return out


def power(F):
    r, _, cnt_nm, ok = residuals(F)
    U = F["U"]
    sd = float(r[U].std(ddof=1))
    rng = np.random.default_rng(SEED_B)
    fs = []
    for idx in blocks_idx(rng, len(F["y"])):
        fs.append(stat(F["y"][idx], F["q"][idx], F["cell"][idx], U[idx], F["nq_"], F["n_dec"]))
    fs = np.array(fs)
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd=sd, se=se, mde=K_MDE * se, n=int(len(F["y"])), mask=int(U.sum()),
                cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~ok).sum()))


def main():
    F = build_full()
    y, q, cell, U, ds = F["y"], F["q"], F["cell"], F["U"], F["dates"]
    r, ctrl, cnt_nm, ok = residuals(F)
    f = float(r[U].mean())
    n = len(y)
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat(y[idx], q[idx], cell[idx], U[idx], F["nq_"], F["n_dec"])
                   for idx in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(fs <= 0))

    rng2 = np.random.default_rng(SEED_P)
    ncell = F["nq_"] * F["n_dec"]
    cell_idx = [np.where(cell == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    ps = np.empty(B)
    for b in range(B):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(y, q, cell, u2, F["nq_"], F["n_dec"])
    p_null = float(np.mean(ps >= f))
    p_main = max(p_boot, p_null)

    split = np.datetime64(SPLIT, "D")
    h1 = (ds < split) & U
    h2 = (ds >= split) & U
    out = dict(
        experiment="e560_mask_vol", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask_use=int(U.sum()), mask_all=F["mask_all"],
        mask_share=float(U.mean()), cells=ncell, small_cells=int((~ok).sum()),
        q_edges=[float(x) for x in F["edges"]],
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=float(r[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(r[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA,
        raw_f=float(y[U].mean() - y[~U].mean()),
        vol_mask=float(F["prior"][U].mean()), vol_nonmask=float(F["prior"][~U].mean()),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
        per_cell_nm_mean=float(cnt_nm.mean()),
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, seed=SEED_B, b=B):
    y, q, cell, U = F["y"], F["q"], F["cell"], F["U"]
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    rng = np.random.default_rng(seed)
    fs = np.array([stat(y[idx], q[idx], cell[idx], U[idx], F["nq_"], F["n_dec"])
                   for idx in blocks_idx(rng, len(y), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1))


def sens():
    global MIN_CELL
    out = {}
    out["base"] = _f_se(build_full())
    for L in (10, 63):
        out[f"volwin{L}"] = _f_se(build_full(volwin=L))
    out["no_decade"] = _f_se(build_full(use_decade=False))
    out["decile"] = _f_se(build_full(nq=10))
    out["raw_return"] = _f_se(build_full(use_rf=False))
    MIN_CELL = 100
    out["min_cell100"] = _f_se(build_full())
    MIN_CELL = 30
    out["block63"] = _f_se(build_full(), block=63)
    out["since1960"] = _f_se(build_full(since="1960-01-01"))
    F = build_full()
    dates = F["dates"]
    excl = np.zeros(len(dates), bool)
    for a, z in (("1929-10-01", "1929-12-31"), ("1987-10-01", "1987-10-31"),
                 ("2000-03-01", "2000-04-30"), ("2008-09-01", "2009-06-30")):
        excl |= (dates >= np.datetime64(a, "D")) & (dates <= np.datetime64(z, "D"))
    keep = ~excl
    F3 = dict(F)
    for k in ("y", "q", "cell", "U", "prior", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    return out


def per_mask():
    dates, r, m, rfb, sha_sp, miss = E.build()
    rows = {}
    F0 = build_full()
    idx_full = np.searchsorted(dates, F0["dates"].astype("int64"))
    for name in NAMES9:
        F = dict(F0)
        F["U"] = m[name][idx_full]
        f, se = _f_se(F, b=400)
        rows[name] = dict(f=f, se=se, n=int(F["U"].sum()))
    return rows


def selftest():
    F = build_full()
    y, q, cell, U, ds = F["y"], F["q"], F["cell"], F["U"], F["dates"]
    n = len(y)
    out = {}
    ctrl, cnt_nm, ok = control_means(y, q, cell, U, F["nq_"], F["n_dec"])
    # (a) brute-force cell means
    err = 0.0
    for c in np.where(ok)[0]:
        sel = (cell == c) & (~U)
        err = max(err, abs(ctrl[c] - y[sel].mean()))
    out["a_cell_mean_err"] = float(err)
    # (b) WLS with cell dummies
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    nm = cell.size
    cnt = np.bincount(cell, minlength=F["nq_"] * F["n_dec"]).astype(float)
    my = np.bincount(cell, weights=y, minlength=cnt.size) / cnt
    mum = np.bincount(cell, weights=U.astype(float), minlength=cnt.size) / cnt
    yd = y - my[cell]
    md = U.astype(float) - mum[cell]
    f_wls = float((md @ yd) / (md @ md))
    out["b_f"] = f
    out["b_f_wls"] = f_wls
    out["b_diff"] = abs(f - f_wls)
    # (c) injection
    y2 = y.copy()
    y2[U] += 10.0
    f2 = stat(y2, q, cell, U, F["nq_"], F["n_dec"])
    out["c_inject_delta"] = float(f2 - f)
    # (d) bootstrap determinism
    rng = np.random.default_rng(SEED_B)
    idxs = blocks_idx(rng, n, b=50)
    s1 = np.array([stat(y[i], q[i], cell[i], U[i], F["nq_"], F["n_dec"]) for i in idxs])
    s2 = np.array([stat(y[i], q[i], cell[i], U[i], F["nq_"], F["n_dec"]) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    out["d_se50"] = float(np.nanstd(s1, ddof=1))
    # (e) union check
    dates, r0, m, rfb, sha_sp, miss = E.build()
    OR = np.zeros(len(dates), bool)
    for k in NAMES9:
        OR |= m[k]
    U_full = E.union(m, NAMES9)
    out["e_union_eq_or"] = bool(np.array_equal(OR, U_full))
    out["e_each_in_union"] = bool(all(bool((m[k] & ~U_full).sum() == 0) for k in NAMES9))
    out["e_union_all"] = int(U_full.sum())
    # (f) quintile sizes
    sz = np.bincount(q, minlength=F["nq_"]) / q.size
    out["f_quintile_share"] = [round(float(x), 4) for x in sz]
    out["f_ok"] = bool(np.all(np.abs(sz - 1 / F["nq_"]) <= 0.01))
    # (g) permutation median
    rng2 = np.random.default_rng(SEED_P)
    ncell = F["nq_"] * F["n_dec"]
    cell_idx = [np.where(cell == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    ps = np.empty(200)
    for b in range(200):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(y, q, cell, u2, F["nq_"], F["n_dec"])
    med = float(np.median(ps))
    out["g_perm_median"] = med
    out["g_ok"] = bool(abs(med) <= max(0.2 * abs(f), 0.0005))
    # (h) small cells
    out["h_small_cells"] = int((~ok).sum())
    out["h_ok"] = bool(out["h_small_cells"] <= 5)
    # (i) halves
    split = np.datetime64(SPLIT, "D")
    out["i_mask_h1"] = int(((ds < split) & U).sum())
    out["i_mask_h2"] = int(((ds >= split) & U).sum())
    out["i_ok"] = bool(out["i_mask_h1"] + out["i_mask_h2"] == int(U.sum()))
    # (j) missing
    out["j_nan_y"] = int((~np.isfinite(y)).sum())
    out["j_nan_prior"] = int((~np.isfinite(F["prior"])).sum())
    out["j_ok"] = bool(out["j_nan_y"] == 0 and out["j_nan_prior"] == 0)
    # (k) cells
    out["k_cells"] = int(ncell)
    out["k_ok"] = bool(ncell == 55)
    out["mask_share"] = float(U.mean())
    out["all_ok"] = bool(all(out[k] for k in ("f_ok", "g_ok", "h_ok", "i_ok", "j_ok", "k_ok",
                                              "d_bit_identical", "e_union_eq_or", "e_each_in_union")))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(build_full()), ensure_ascii=False, indent=1))
    elif mode == "main":
        main()
    elif mode == "sens":
        print(json.dumps(sens(), ensure_ascii=False, indent=1))
    elif mode == "permask":
        print(json.dumps(per_mask(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        selftest()
    else:
        raise SystemExit(f"unknown mode {mode}")
