"""e563 — A9 9마스크 마스크일 프리미엄은 마스크 시작 직전 관측일로 앞당겨 실리는가(선행 축).

주 통계량 f = mean_i(y_i - ctrl(cell_i) | N일), bp/일.
y = 일별 로그 초과수익(bp), cell = (직전 21거래일 실현변동성 SD 분위 5) x (연대 10).
N_t = 1 ⟺ U_t=0 ∧ U_{t+1}=1 (마스크 시작 하루 앞 관측일). U = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC).
ctrl(cell) = 같은 cell 의 보통일(마스크도 N도 아닌 날) y 평균. 30일 미만이면 분위만 맞춘 통제로 대체.

사용: python driver.py [power|main|sens|selftest|counts]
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
DELTA = 8.00
SEED_B, SEED_P = 563001, 563002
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
    # N = 마스크 다음 관측일(마스크 아님)
    ns = np.zeros(len(us), bool)
    ns[:-1] = ~us[:-1] & us[1:]
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    edges = np.quantile(pr, np.linspace(0, 1, nq + 1)[1:-1])
    q = np.searchsorted(edges, pr, side="right")
    n_dec = len(decs) if use_decade else 1
    cell = q * n_dec + (dec_idx if use_decade else 0)
    return dict(dates=ds, y=ys, U=us, N=ns, prior=pr, q=q, cell=cell, nq_=nq, masks=m,
                n_dec=n_dec, decs=decs, edges=edges, rf_miss=miss, sha_sp=sha_sp,
                n_all=len(dates), mask_all=int(U.sum()),
                core=dict(r_all=r, rfb=rfb))


def control_means(y, q, cell, N, U, nq, n_dec, min_cell=MIN_CELL):
    """통제 풀 = 보통일(마스크 아님 ∧ N 아님). N일은 통제에서 뺀다."""
    pool = ~U & ~N
    ncell = nq * n_dec
    cnt_pool = np.bincount(cell[pool], minlength=ncell).astype(float)
    sum_pool = np.bincount(cell[pool], weights=y[pool], minlength=ncell)
    ok = cnt_pool >= min_cell
    ctrl = np.full(ncell, np.nan)
    ctrl[ok] = sum_pool[ok] / cnt_pool[ok]
    if (~ok).any():
        cntq = np.bincount(q[pool], minlength=nq).astype(float)
        sumq = np.bincount(q[pool], weights=y[pool], minlength=nq)
        poolmean = sumq / np.maximum(cntq, 1.0)
        q_of_cell = np.repeat(np.arange(nq), n_dec)
        bad = ~ok
        ctrl[bad] = poolmean[q_of_cell[bad]]
    return ctrl, cnt_pool, ok


def stat(y, q, cell, N, U, nq, n_dec, min_cell=MIN_CELL):
    ctrl, _, _ = control_means(y, q, cell, N, U, nq, n_dec, min_cell)
    r = y - ctrl[cell]
    if not np.isfinite(r[N]).all():
        return np.nan
    return float(r[N].mean())


def residuals(F, min_cell=MIN_CELL):
    ctrl, cnt_pool, ok = control_means(F["y"], F["q"], F["cell"], F["N"], F["U"],
                                      F["nq_"], F["n_dec"], min_cell)
    return F["y"] - ctrl[F["cell"]], ctrl, cnt_pool, ok


def blocks_idx(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    out = []
    for _ in range(b):
        starts = rng.integers(0, n - block + 1, nb)
        out.append(np.concatenate([np.arange(s, s + block) for s in starts])[:n])
    return out


def power(F):
    r, _, cnt_pool, ok = residuals(F)
    N = F["N"]
    sd = float(r[N].std(ddof=1))
    rng = np.random.default_rng(SEED_B)
    fs = []
    for idx in blocks_idx(rng, len(F["y"])):
        fs.append(stat(F["y"][idx], F["q"][idx], F["cell"][idx], N[idx], F["U"][idx],
                       F["nq_"], F["n_dec"]))
    fs = np.array(fs)
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd=sd, se=se, mde=K_MDE * se, n=int(len(F["y"])), n_day=int(N.sum()),
                mask=int(F["U"].sum()), pool=int((~F["U"] & ~N).sum()),
                cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~ok).sum()))


def counts(F):
    U, N = F["U"], F["N"]
    runs = int((U & ~np.concatenate([[False], U[:-1]])).sum())
    cont = int((U[1:] & U[:-1]).sum())
    return dict(n=int(len(U)), mask=int(U.sum()), nextday=int(N.sum()),
                runs=runs, run_cont=cont,
                mask_share=float(U.mean()), next_share=float(N.mean()))


def main():
    F = build_full()
    y, q, cell, U, N, ds = F["y"], F["q"], F["cell"], F["U"], F["N"], F["dates"]
    r, ctrl, cnt_pool, ok = residuals(F)
    f = float(r[N].mean())
    n = len(y)
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat(y[idx], q[idx], cell[idx], N[idx], U[idx], F["nq_"], F["n_dec"])
                   for idx in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - f) >= abs(f)))

    rng2 = np.random.default_rng(SEED_P)
    ncell = F["nq_"] * F["n_dec"]
    # 순열 풀: cell 안의 보통일 ∪ N일. 마스크일은 풀에서 뺀다.
    poolmask = ~U
    cell_idx = [np.where((cell == c) & poolmask)[0] for c in range(ncell)]
    k_per = [int(N[ix].sum()) for ix in cell_idx]
    ps = np.empty(B)
    for b in range(B):
        n2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                n2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(y, q, cell, n2, U, F["nq_"], F["n_dec"])
    p_null = float(np.mean(np.abs(ps) >= abs(f)))
    p_main = max(p_boot, p_null)

    split = np.datetime64(SPLIT, "D")
    h1 = (ds < split) & N
    h2 = (ds >= split) & N
    out = dict(
        experiment="e563_mask_prevday", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask_use=int(U.sum()), next_use=int(N.sum()),
        mask_all=F["mask_all"], next_share=float(N.mean()),
        cells=ncell, small_cells=int((~ok).sum()), pool=int((~U & ~N).sum()),
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=float(r[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(r[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA,
        raw_next=float(y[N].mean()), raw_pool=float(y[~U & ~N].mean()),
        raw_mask=float(y[U].mean()),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, seed=SEED_B, b=B):
    y, q, cell, U, N = F["y"], F["q"], F["cell"], F["U"], F["N"]
    r, _, _, _ = residuals(F)
    f = float(r[N].mean())
    rng = np.random.default_rng(seed)
    fs = np.array([stat(y[idx], q[idx], cell[idx], N[idx], U[idx], F["nq_"], F["n_dec"])
                   for idx in blocks_idx(rng, len(y), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1))


def sens():
    out = {}
    out["base"] = _f_se(build_full())
    for L in (10, 63):
        out[f"volwin{L}"] = _f_se(build_full(volwin=L))
    out["no_decade"] = _f_se(build_full(use_decade=False))
    out["decile"] = _f_se(build_full(nq=10))
    out["raw_return"] = _f_se(build_full(use_rf=False))
    global MIN_CELL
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
    for k in ("y", "q", "cell", "U", "N", "prior", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    return out


def selftest():
    F = build_full()
    y, q, cell, U, N, ds = F["y"], F["q"], F["cell"], F["U"], F["N"], F["dates"]
    n = len(y)
    out = {}
    ctrl, cnt_pool, ok = control_means(y, q, cell, N, U, F["nq_"], F["n_dec"])
    err = 0.0
    for c in np.where(ok)[0]:
        sel = (cell == c) & (~U) & (~N)
        err = max(err, abs(ctrl[c] - y[sel].mean()))
    out["a_cell_mean_err"] = float(err)
    r, _, _, _ = residuals(F)
    f = float(r[N].mean())
    ncell = F["nq_"] * F["n_dec"]
    pool = (~U & ~N).astype(float)
    cnt = np.bincount(cell, minlength=ncell).astype(float)
    # WLS with cell dummies, pool = 보통일 + N일 (마스크일 제외)
    keep = (~U)
    ck = cell[keep]
    yk = y[keep]
    nk = N[keep].astype(float)
    cnt2 = np.bincount(ck, minlength=ncell).astype(float)
    my = np.bincount(ck, weights=yk, minlength=ncell) / cnt2
    mn = np.bincount(ck, weights=nk, minlength=ncell) / cnt2
    yd = yk - my[ck]
    nd = nk - mn[ck]
    f_wls = float((nd @ yd) / (nd @ nd))
    out["b_f"] = f
    out["b_f_wls"] = f_wls
    out["b_diff"] = abs(f - f_wls)
    y2 = y.copy()
    y2[N] += 10.0
    f2 = stat(y2, q, cell, N, U, F["nq_"], F["n_dec"])
    out["c_inject_delta"] = float(f2 - f)
    rng = np.random.default_rng(SEED_B)
    idxs = blocks_idx(rng, n, b=50)
    s1 = np.array([stat(y[i], q[i], cell[i], N[i], U[i], F["nq_"], F["n_dec"]) for i in idxs])
    s2 = np.array([stat(y[i], q[i], cell[i], N[i], U[i], F["nq_"], F["n_dec"]) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    out["d_se50"] = float(np.nanstd(s1, ddof=1))
    # (e) N 구조: 모든 N일에서 U_t=0, U_{t-1}=1
    prev = np.concatenate([[False], U[:-1]])
    nxt = np.concatenate([U[1:], [False]])
    out["e_n_wrong"] = int((N & (U | ~nxt)).sum())
    out["e_n_missing"] = int((~U & nxt & ~N).sum())
    out["e_n_total"] = int(N.sum())
    # (f) 분위 크기
    sz = np.bincount(q, minlength=F["nq_"]) / q.size
    out["f_quintile_share"] = [round(float(x), 4) for x in sz]
    out["f_ok"] = bool(np.all(np.abs(sz - 1 / F["nq_"]) <= 0.01))
    # (g) 순열 중앙값
    rng2 = np.random.default_rng(SEED_P)
    cell_idx = [np.where((cell == c) & (~U))[0] for c in range(ncell)]
    k_per = [int(N[ix].sum()) for ix in cell_idx]
    ps = np.empty(200)
    for b in range(200):
        n2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                n2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(y, q, cell, n2, U, F["nq_"], F["n_dec"])
    med = float(np.median(ps))
    out["g_perm_median"] = med
    out["g_ok"] = bool(abs(med) <= max(0.2 * abs(f), 0.0005))
    out["h_small_cells"] = int((~ok).sum())
    out["h_ok"] = bool(out["h_small_cells"] <= 5)
    split = np.datetime64(SPLIT, "D")
    out["i_n_h1"] = int(((ds < split) & N).sum())
    out["i_n_h2"] = int(((ds >= split) & N).sum())
    out["i_ok"] = bool(out["i_n_h1"] + out["i_n_h2"] == int(N.sum()))
    out["j_nan_y"] = int((~np.isfinite(y)).sum())
    out["j_nan_prior"] = int((~np.isfinite(F["prior"])).sum())
    out["j_ok"] = bool(out["j_nan_y"] == 0 and out["j_nan_prior"] == 0)
    out["k_cells"] = int(ncell)
    out["k_ok"] = bool(ncell == 55)
    out["mask_share"] = float(U.mean())
    out["next_share"] = float(N.mean())
    out["all_ok"] = bool(all(out[k] for k in ("f_ok", "g_ok", "h_ok", "i_ok", "j_ok", "k_ok",
                                              "d_bit_identical", "e_n_wrong", "e_n_missing")))
    out["all_ok"] = out["all_ok"] and out["e_n_wrong"] == 0 and out["e_n_missing"] == 0
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def per_mask():
    dates, r, m, rfb, sha_sp, miss = E.build()
    Ufull = E.union(m, NAMES9)
    F0 = build_full()
    idx_full = np.searchsorted(dates, F0["dates"].astype("int64"))
    rows = {}
    for name in NAMES9:
        mk = m[name][idx_full]
        nk = np.zeros(len(mk), bool)
        nk[:-1] = ~Ufull[idx_full][:-1] & mk[1:]
        F = dict(F0)
        F["N"] = nk
        f, se = _f_se(F, b=400)
        rows[name] = dict(f=f, se=se, n=int(nk.sum()))
    return rows


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(build_full()), ensure_ascii=False, indent=1))
    elif mode == "counts":
        print(json.dumps(counts(build_full()), ensure_ascii=False, indent=1))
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
