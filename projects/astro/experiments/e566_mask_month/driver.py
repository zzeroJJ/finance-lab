"""e566 — A9 9마스크 마스크일 프리미엄이 월(계절) 구성을 맞춰도 남는가.

주 통계량 f = mean_i(y_i - ctrl(cell_i) | 마스크일), bp/일.
y = 일별 로그 초과수익(bp), cell = (계절 월 12) x (연대 10).
ctrl(cell) = 같은 cell 의 비마스크일 y 평균. cell 의 비마스크일이 30일 미만이면 월만 맞춘 통제로 대체.
마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC).
S&P500 1928-01-03~2026-10-22.

사용: python driver.py [power|main|sens|permask|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E560 = D.parent / "e560_mask_vol"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E560D = imp("e560d", E560 / "driver.py")
E = E560D.E
NAMES9 = E560D.NAMES9
control_means = E560D.control_means
stat_raw = E560D.stat
blocks_idx = E560D.blocks_idx

START_LABEL = "1928-01-03"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
MIN_CELL = 30
DELTA = 8.00
SEED_B, SEED_P = 566001, 566002
B = 2000
BLOCK = 21
K_MDE = 2.8


def years(dt64):
    return dt64.astype("datetime64[Y]").astype(int) + 1970


def build(use_decade=True, since=None, use_rf=True):
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES9)
    y = r - rfb if use_rf else r.copy()
    ok = np.isfinite(y)
    if since is not None:
        ok &= dates >= int(np.datetime64(since, "D").astype(int))
    sel = np.where(ok)[0]
    ds = dates[sel].astype("datetime64[D]")
    ys, us = y[sel], U[sel]
    month = ds.astype("datetime64[M]").astype(int) % 12
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    n_dec = len(decs) if use_decade else 1
    q = month
    cell = month * n_dec + (dec_idx if use_decade else 0)
    return dict(dates=ds, y=ys, U=us, q=q, cell=cell, nq_=12, n_dec=n_dec, decs=decs,
                masks=m, rf_miss=miss, sha_sp=sha_sp, n_all=len(dates),
                mask_all=int(U.sum()), core=dict(r_all=r, rfb=rfb))


def ctrl_of(F, is_mask, min_cell=None):
    min_cell = MIN_CELL if min_cell is None else min_cell
    return control_means(F["y"], F["q"], F["cell"], is_mask, F["nq_"], F["n_dec"], min_cell)


def residuals(F, min_cell=None):
    ctrl, cnt_nm, ok = ctrl_of(F, F["U"], min_cell)
    return F["y"] - ctrl[F["cell"]], ctrl, cnt_nm, ok


def stat(F, is_mask):
    return stat_raw(F["y"], F["q"], F["cell"], is_mask, F["nq_"], F["n_dec"])


def stat_sub(F, idx, is_mask=None):
    """부분표본 idx 위에서 f를 다시 센다(부트스트랩용)."""
    m = F["U"] if is_mask is None else is_mask
    return stat_raw(F["y"][idx], F["q"][idx], F["cell"][idx], m[idx],
                    F["nq_"], F["n_dec"])


def _se(F, block=BLOCK, seed=SEED_B, b=B):
    U = F["U"]
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    rng = np.random.default_rng(seed)
    fs = np.array([stat_sub(F, idx) for idx in blocks_idx(rng, len(F["y"]), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1)), fs


def power(F=None):
    F = build() if F is None else F
    r, _, cnt_nm, ok = residuals(F)
    U = F["U"]
    f, se, _ = _se(F, b=400)
    return dict(sd=float(r[U].std(ddof=1)), se=float(se), mde=float(K_MDE * se),
                n=int(len(F["y"])), mask=int(U.sum()), cells=int(F["nq_"] * F["n_dec"]),
                small_cells=int((~ok).sum()))


def main():
    F = build()
    ds, U = F["dates"], F["U"]
    r, ctrl, cnt_nm, ok = residuals(F)
    f, se, fs = _se(F)
    p_boot = float(np.mean(fs <= 0))

    rng2 = np.random.default_rng(SEED_P)
    n = len(F["y"])
    ncell = F["nq_"] * F["n_dec"]
    cell_idx = [np.where(F["cell"] == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    ps = np.empty(B)
    for b in range(B):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(F, u2)
    p_null = float(np.mean(ps >= f))

    split = np.datetime64(SPLIT, "D")
    h1, h2 = (ds < split) & U, (ds >= split) & U
    # 월별 잔차와 마스크일 비중
    mon = F["q"]
    per_month = {int(mm + 1): dict(f=float(r[U & (mon == mm)].mean()) if (U & (mon == mm)).any() else None,
                                   n=int((U & (mon == mm)).sum()),
                                   share=float((U & (mon == mm)).sum() / max(U.sum(), 1)))
                 for mm in range(12)}
    out = dict(
        experiment="e566_mask_month", start=START_LABEL, end=END_LABEL,
        n_use=n, n_all=F["n_all"], mask_use=int(U.sum()), mask_all=F["mask_all"],
        mask_share=float(U.mean()), cells=ncell, small_cells=int((~ok).sum()),
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null),
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=float(r[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(r[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA, raw_f=float(F["y"][U].mean() - F["y"][~U].mean()),
        raw_mask=float(F["y"][U].mean()), raw_nonmask=float(F["y"][~U].mean()),
        per_month=per_month, rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def sens():
    global MIN_CELL
    out = {}
    out["base"] = _se(build())[:2]
    out["month_only"] = _se(build(use_decade=False))[:2]
    out["since1960"] = _se(build(since="1960-01-01"))[:2]
    out["raw_return"] = _se(build(use_rf=False))[:2]
    MIN_CELL = 100
    out["min_cell100"] = _se(build())[:2]
    MIN_CELL = 30
    out["block63"] = _se(build(), block=63)[:2]
    F = build()
    dates = F["dates"]
    excl = np.zeros(len(dates), bool)
    for a, z in (("1929-10-01", "1929-12-31"), ("1987-10-01", "1987-10-31"),
                 ("2000-03-01", "2000-04-30"), ("2008-09-01", "2009-06-30")):
        excl |= (dates >= np.datetime64(a, "D")) & (dates <= np.datetime64(z, "D"))
    keep = ~excl
    F3 = dict(F)
    for k in ("y", "q", "cell", "U", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _se(F3)[:2]
    return out


def per_mask():
    dates, r, m, rfb, sha_sp, miss = E.build()
    F0 = build()
    idx_full = np.searchsorted(dates, F0["dates"].astype("int64"))
    rows = {}
    for name in NAMES9:
        F = dict(F0)
        F["U"] = m[name][idx_full]
        f, se, _ = _se(F, b=400)
        rows[name] = dict(f=f, se=se, n=int(F["U"].sum()))
    return rows


def selftest():
    F = build()
    y, U, cell, ds = F["y"], F["U"], F["cell"], F["dates"]
    n = len(y)
    out = {}
    ctrl, cnt_nm, ok = ctrl_of(F, U)
    err = 0.0
    for c in np.where(ok)[0]:
        sel = (cell == c) & (~U)
        err = max(err, abs(ctrl[c] - y[sel].mean()))
    out["a_cell_mean_err"] = float(err)
    a_ok = bool((~ok).sum() > 0 or err < 1e-9)
    out["a_ok"] = a_ok
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    ncell = F["nq_"] * F["n_dec"]
    cnt = np.bincount(cell, minlength=ncell).astype(float)
    my = np.bincount(cell, weights=y, minlength=ncell) / cnt
    mum = np.bincount(cell, weights=U.astype(float), minlength=ncell) / cnt
    yd, md = y - my[cell], U.astype(float) - mum[cell]
    f_wls = float((md @ yd) / (md @ md))
    out["b_f"], out["b_f_wls"], out["b_diff"] = f, f_wls, abs(f - f_wls)
    y2 = y.copy()
    y2[U] += 10.0
    out["c_inject_delta"] = float(stat_raw(y2, F["q"], cell, U, F["nq_"], F["n_dec"]) - f)
    rng = np.random.default_rng(SEED_B)
    idxs = blocks_idx(rng, n, b=50)
    s1 = np.array([stat_sub(F, i) for i in idxs])
    s2 = np.array([stat_sub(F, i) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    out["d_se50"] = float(np.nanstd(s1, ddof=1))
    dates, r0, m0, rfb, sha_sp, miss = E.build()
    OR = np.zeros(len(dates), bool)
    for k in NAMES9:
        OR |= m0[k]
    Uf = E.union(m0, NAMES9)
    out["e_union_eq_or"] = bool(np.array_equal(OR, Uf))
    out["e_each_in_union"] = bool(all(bool(m0[k][idx_of].sum() == 0) for k in NAMES9)) if False else \
        bool(all(int((m0[k] & ~Uf).sum()) == 0 for k in NAMES9))
    out["e_union_all"] = int(Uf.sum())
    share = np.bincount(F["q"], minlength=12) / F["q"].size
    out["f_month_share"] = [round(float(x), 4) for x in share]
    out["f_ok"] = bool(np.all(share > 0.03))
    rng2 = np.random.default_rng(SEED_P)
    cell_idx = [np.where(cell == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    ps = np.empty(200)
    for b in range(200):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(F, u2)
    med = float(np.median(ps))
    out["g_perm_median"] = med
    out["g_ok"] = bool(abs(med) <= max(0.2 * abs(f), 0.0005))
    out["h_small_cells"] = int((~ok).sum())
    out["h_ok"] = bool(out["h_small_cells"] <= 6)
    split = np.datetime64(SPLIT, "D")
    out["i_mask_h1"] = int(((ds < split) & U).sum())
    out["i_mask_h2"] = int(((ds >= split) & U).sum())
    out["i_ok"] = bool(out["i_mask_h1"] + out["i_mask_h2"] == int(U.sum()))
    out["j_nan_y"] = int((~np.isfinite(y)).sum())
    out["j_ok"] = bool(out["j_nan_y"] == 0)
    out["k_cells"] = int(ncell)
    out["k_ok"] = bool(ncell == 132)
    out["mask_share"] = float(U.mean())
    out["all_ok"] = bool(all(out[k] for k in ("a_ok", "f_ok", "g_ok", "h_ok", "i_ok", "j_ok",
                                              "k_ok", "d_bit_identical", "e_union_eq_or",
                                              "e_each_in_union")))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(), ensure_ascii=False, indent=1))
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
