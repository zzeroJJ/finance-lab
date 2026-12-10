"""e505 — A9 마스크일 프리미엄은 요일과 직전 실현변동성 분위를 맞춰도 남는가.

사전등록: projects/astro/prereg.md §e505_vol_regime
주 통계량 f = mean_i(r_i | 마스크일), bp/일.
r_i = y_i - ctrl(cell_i). cell = 요일(월~금 5) x 연대내 직전 21일 실현변동성 5분위(5) = 25.
ctrl(cell) = 같은 cell 비마스크일 y 평균. cell 비마스크일 < 30이면 요일만 맞춘 통제로 대체.
마스크 = A9 6마스크 유니온(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW).

사용: python driver.py [power|main|verify|sens|permask]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"

START_LABEL = "1928-02-01"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
WD_NAME = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
MIN_CELL = 30
VOLWIN = 21
BINS = 5
DELTA = 6.00          # 검정력 점검(MDE 4.9021 <= 6.00) 뒤 잠금
SEED_B, SEED_P, SEED_S = 505001, 505002, 505003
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


def weekday(ds):
    return (ds.astype("int64") + 3) % 7


def trail_vol(r, win=VOLWIN):
    """sigma_i = std(r[i-win:i]) (i 이전 win개). i < win 이면 nan."""
    n = len(r)
    out = np.full(n, np.nan)
    if n > win:
        s = r.astype(float)
        for i in range(win, n):
            v = s[i - win:i]
            if np.isfinite(v).all():
                out[i] = float(v.std(ddof=1))
    return out


def bins_within(years_v, sigma, nb=BINS):
    """연대별 분위(전 표본, 마스크·비마스크 동일). 반환: bin(0..nb-1), 유효 마스크."""
    bin_ = np.full(len(sigma), -1, dtype=int)
    ok = np.isfinite(sigma)
    for dec in np.unique(years_v[ok]):
        ix = np.where(ok & (years_v == dec))[0]
        qs = np.quantile(sigma[ix], np.linspace(0, 1, nb + 1)[1:-1])
        bin_[ix] = np.searchsorted(qs, sigma[ix], side="right")
    return bin_


def bins_absolute(sigma, nb=BINS):
    ok = np.isfinite(sigma)
    bin_ = np.full(len(sigma), -1, dtype=int)
    qs = np.quantile(sigma[ok], np.linspace(0, 1, nb + 1)[1:-1])
    bin_[ok] = np.searchsorted(qs, sigma[ok], side="right")
    return bin_


def build(mode="vol", nb=BINS, win=VOLWIN):
    """mode: vol(요일x변동성), wd(요일만), wd_dec(요일x연대, e496 재현), vol_only(변동성만)."""
    dates, r, m, rfb, sha_sp, miss = E.build()
    y = r - rfb
    ds = dates.astype("datetime64[D]")
    sigma = trail_vol(r, win)
    if mode == "abs":
        vb = bins_absolute(sigma, nb)
    else:
        vb = bins_within(years(ds), sigma, nb)
    U = E.union(m, NAMES6)
    wd = weekday(ds)
    dec_idx = np.searchsorted(np.array(sorted(set(((years(ds) // 10) * 10).tolist()))),
                             (years(ds) // 10) * 10)
    if mode == "vol":
        cell = wd * nb + vb
        ncell = 7 * nb
    elif mode == "abs":
        cell = wd * nb + vb
        ncell = 7 * nb
    elif mode == "wd_dec":
        cell = wd * 11 + dec_idx
        ncell = 7 * 11
    elif mode == "wd":
        cell = wd.copy()
        ncell = 7
    elif mode == "vol_only":
        cell = vb.copy()
        ncell = nb
    else:
        raise SystemExit(mode)
    ok = np.isfinite(y) & (vb >= 0) & (cell >= 0)
    ok &= ds >= np.datetime64(START_LABEL, "D")
    sel = np.where(ok)[0]
    return dict(dates=ds[sel], y=y[sel], U=U[sel], wd=wd[sel], cell=cell[sel],
                vbin=vb[sel], sigma=sigma[sel], ncell=ncell,
                n_all=len(dates), mask_all=int(U.sum()), masks=m,
                all_dates=dates, sha_sp=sha_sp, rf_miss=miss,
                n_full=len(r), y_full=y, U_full=U, wd_full=wd)


def control_means(y, wd, cell, is_mask, ncell, min_cell=MIN_CELL):
    cnt_all = np.bincount(cell, minlength=ncell).astype(float)
    sum_all = np.bincount(cell, weights=y, minlength=ncell)
    cnt_m = np.bincount(cell[is_mask], minlength=ncell).astype(float)
    sum_m = np.bincount(cell[is_mask], weights=y[is_mask], minlength=ncell)
    cnt_nm = cnt_all - cnt_m
    sum_nm = sum_all - sum_m
    good = cnt_nm >= min_cell
    ctrl = np.full(ncell, np.nan)
    ctrl[good] = sum_nm[good] / cnt_nm[good]
    if (~good).any():
        cntw = np.bincount(wd, minlength=7).astype(float)
        sumw = np.bincount(wd, weights=y, minlength=7)
        cntwm = np.bincount(wd[is_mask], minlength=7).astype(float)
        sumwm = np.bincount(wd[is_mask], weights=y[is_mask], minlength=7)
        pool = (sumw - sumwm) / np.maximum(cntw - cntwm, 1.0)
        # cell -> 요일 매핑은 build 에서 만든 규칙에 따른다(아래 stat 에서 넘겨받는다)
        return ctrl, cnt_nm, good, pool
    return ctrl, cnt_nm, good, None


def stat(y, wd, cell, vbin, is_mask, ncell, wd_of_cell):
    ctrl, _, good, pool = control_means(y, wd, cell, is_mask, ncell)
    c = ctrl[cell].copy()
    if pool is not None:
        bad = ~good
        c[bad[cell]] = pool[wd_of_cell[cell[bad[cell]]]]
    r = y - c
    return float(np.nanmean(r[is_mask])) if np.isfinite(r[is_mask]).all() else float("nan")


def residuals(F):
    cell, ncell = F["cell"], F["ncell"]
    wd_of_cell = wd_of_cell_map(F)
    ctrl, cnt_nm, good, pool = control_means(F["y"], F["wd"], cell, F["U"], ncell)
    c = ctrl[cell].copy()
    if pool is not None:
        bad = ~good
        c[bad[cell]] = pool[wd_of_cell[cell[bad[cell]]]]
    return F["y"] - c, ctrl, cnt_nm, good


def wd_of_cell_map(F):
    """각 cell 의 요일. build 에서 cell = wd*폭 + (분위|연대) 형태."""
    cell = F["cell"]
    m = np.zeros(F["ncell"], int)
    for c in np.unique(cell):
        m[c] = F["wd"][cell == c][0]
    return m


def blocks_idx(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    out = []
    for _ in range(b):
        starts = rng.integers(0, n - block + 1, nb)
        out.append(np.concatenate([np.arange(s, s + block) for s in starts])[:n])
    return out


def power(F):
    r, _, cnt_nm, good = residuals(F)
    U = F["U"]
    sd = float(r[U].std(ddof=1))
    wmap = wd_of_cell_map(F)
    rng = np.random.default_rng(SEED_B)
    fs = [stat(F["y"][ix], F["wd"][ix], F["cell"][ix], F["vbin"][ix], U[ix], F["ncell"], wmap)
          for ix in blocks_idx(rng, len(F["y"]))]
    fs = np.array(fs)
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd=sd, se=se, mde=K_MDE * se, n=int(len(F["y"])), mask=int(U.sum()),
                cells=int(F["ncell"]), small_cells=int((~good).sum()))


def main():
    F = build()
    y, wd, cell, U, ds = F["y"], F["wd"], F["cell"], F["U"], F["dates"]
    wmap = wd_of_cell_map(F)
    r, ctrl, cnt_nm, good = residuals(F)
    f = float(r[U].mean())
    n = len(y)
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat(y[ix], wd[ix], cell[ix], F["vbin"][ix], U[ix], F["ncell"], wmap)
                   for ix in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(fs <= 0))

    rng2 = np.random.default_rng(SEED_P)
    cell_idx = [np.where(cell == c)[0] for c in range(F["ncell"])]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    ps = np.empty(B)
    for b in range(B):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(y, wd, cell, F["vbin"], u2, F["ncell"], wmap)
    p_null = float(np.mean(ps >= f))
    p_main = max(p_boot, p_null)

    split = np.datetime64(SPLIT, "D")
    h1, h2 = (ds < split) & U, (ds >= split) & U
    raw_f = float(y[U].mean() - y[~U].mean())

    by_v = {}
    for b in range(BINS):
        mb = (F["vbin"] == b)
        by_v[b] = dict(n=int(mb.sum()), mask=int((mb & U).sum()),
                       share=float(mb.mean()), mask_share=float((mb & U).sum() / U.sum()),
                       f_raw=float(y[mb & U].mean() - y[mb & ~U].mean()) if (mb & U).any() else None,
                       resid=float(r[mb & U].mean()) if (mb & U).any() else None)
    by_wd = {}
    for w in range(5):
        mw = (wd == w)
        by_wd[WD_NAME[w]] = dict(n=int(mw.sum()), mask=int((mw & U).sum()),
                                 resid=float(r[mw & U].mean()) if (mw & U).any() else None,
                                 ctrl_gap=float(np.nanmax(cnt_nm)) if False else None)
    cells_small = int((~good).sum())
    out = dict(
        experiment="e505_vol_regime", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask_use=int(U.sum()), mask_share=float(U.mean()),
        cells=int(F["ncell"]), small_cells=cells_small,
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        boot_med=float(np.median(fs)),
        f_h1=float(r[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(r[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA, raw_f=raw_f, vol_component=float(raw_f - f),
        by_volbin=by_v, by_weekday=by_wd,
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, seed=SEED_B, b=B):
    wmap = wd_of_cell_map(F)
    y, wd, cell, U = F["y"], F["wd"], F["cell"], F["U"]
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    rng = np.random.default_rng(seed)
    fs = np.array([stat(y[ix], wd[ix], cell[ix], F["vbin"][ix], U[ix], F["ncell"], wmap)
                   for ix in blocks_idx(rng, len(y), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1))


def sens():
    out = {}
    out["base"] = _f_se(build())
    out["weekday_only"] = _f_se(build(mode="wd"))
    out["weekday_decade"] = _f_se(build(mode="wd_dec"))
    out["vol_only"] = _f_se(build(mode="vol_only"))
    out["abs_quintile"] = _f_se(build(mode="abs"))
    out["volwin63"] = _f_se(build(win=63))
    out["bins3"] = _f_se(build(nb=3))
    out["bins10"] = _f_se(build(nb=10))
    global MIN_CELL
    MIN_CELL = 100
    out["min_cell100"] = _f_se(build())
    MIN_CELL = 30
    out["block63"] = _f_se(build(), block=63)
    F = build()
    dates = F["dates"]
    excl = np.zeros(len(dates), bool)
    for a, z in (("1929-10-01", "1929-12-31"), ("1987-10-01", "1987-10-31"),
                 ("2000-03-01", "2000-04-30"), ("2008-09-01", "2009-06-30")):
        excl |= (dates >= np.datetime64(a, "D")) & (dates <= np.datetime64(z, "D"))
    keep = ~excl
    F3 = dict(F)
    for k in ("y", "wd", "cell", "U", "dates", "vbin", "sigma"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    F4 = build()
    k60 = F4["dates"] >= np.datetime64("1960-01-01", "D")
    F5 = dict(F4)
    for k in ("y", "wd", "cell", "U", "dates", "vbin", "sigma"):
        F5[k] = F4[k][k60]
    out["since1960"] = _f_se(F5)
    return out


def per_mask():
    F0 = build()
    idx = np.searchsorted(F0["all_dates"].astype("datetime64[D]"), F0["dates"])
    rows = {}
    for name in NAMES6:
        F = dict(F0)
        F["U"] = F0["masks"][name][idx]
        f, se = _f_se(F, b=400)
        rows[name] = dict(f=f, se=se, n=int(F["U"].sum()))
    return rows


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
    else:
        raise SystemExit(f"unknown mode {mode}")
