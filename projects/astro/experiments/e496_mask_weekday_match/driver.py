"""e496 — A9 마스크일 프리미엄이 요일 구성을 빼도 남는가.

주 통계량 f = mean_i(r_i | 마스크일), bp/일.
r_i = y_i - ctrl(cell_i), y = 일별 로그 초과수익(bp), cell = (요일 5) x (연대 10).
ctrl(cell) = 같은 cell 의 비마스크일 y 평균. cell 의 비마스크일이 30일 미만이면 요일만 맞춘 통제로 대체.
마스크 = A9 6마스크 유니온(T7·TOM·SANTA·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW).

사용: python driver.py [power|main|verify|sens|permask]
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
NAMES6 = ["T7", "TOM", "SANTA", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]
WD_NAME = ["MON", "TUE", "WED", "THU", "FRI", "SAT", "SUN"]
MIN_CELL = 30
DELTA = 6.00          # 검정력 점검(MDE 4.9839 <= 6.00) 뒤 잠금
SEED_B, SEED_P, SEED_S = 496001, 496002, 496003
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
    """ds: datetime64[D]. 0=월 ... 6=일."""
    return (ds.astype("int64") + 3) % 7


def build_full(use_decade=True, use_rf=True, since=None):
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES6)
    y = r - rfb if use_rf else r.copy()
    ok = np.isfinite(y)
    if since is not None:
        ok &= dates >= int(np.datetime64(since, "D").astype(int))
    sel = np.where(ok)[0]
    ds = dates[sel].astype("datetime64[D]")
    ys, us = y[sel], U[sel]
    wd = weekday(ds)
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    n_dec = len(decs) if use_decade else 1
    cell = wd * n_dec + (dec_idx if use_decade else 0)
    return dict(dates=ds, y=ys, U=us, wd=wd, cell=cell, n_dec=n_dec, decs=decs,
                masks=m, rf_miss=miss, sha_sp=sha_sp,
                n_all=len(dates), mask_all=int(U.sum()))


def control_means(y, wd, cell, is_mask, n_dec, min_cell=MIN_CELL):
    ncell = 7 * n_dec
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
        cntw = np.bincount(wd, minlength=7).astype(float)
        sumw = np.bincount(wd, weights=y, minlength=7)
        cntwm = np.bincount(wd[is_mask], minlength=7).astype(float)
        sumwm = np.bincount(wd[is_mask], weights=y[is_mask], minlength=7)
        pool = (sumw - sumwm) / np.maximum(cntw - cntwm, 1.0)
        w_of_cell = np.repeat(np.arange(7), n_dec)
        bad = ~ok
        ctrl[bad] = pool[w_of_cell[bad]]
    return ctrl, cnt_nm, ok


def stat(y, wd, cell, is_mask, n_dec):
    ctrl, _, _ = control_means(y, wd, cell, is_mask, n_dec)
    r = y - ctrl[cell]
    if not np.isfinite(r[is_mask]).all():
        return np.nan
    return float(r[is_mask].mean())


def residuals(F, min_cell=MIN_CELL):
    ctrl, cnt_nm, ok = control_means(F["y"], F["wd"], F["cell"], F["U"], F["n_dec"], min_cell)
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
        fs.append(stat(F["y"][idx], F["wd"][idx], F["cell"][idx], U[idx], F["n_dec"]))
    fs = np.array(fs)
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd=sd, se=se, mde=K_MDE * se, n=int(len(F["y"])), mask=int(U.sum()),
                cells=int(7 * F["n_dec"]), small_cells=int((~ok).sum()))


def main():
    F = build_full()
    y, wd, cell, U, ds = F["y"], F["wd"], F["cell"], F["U"], F["dates"]
    r, ctrl, cnt_nm, ok = residuals(F)
    f = float(r[U].mean())
    n = len(y)
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat(y[idx], wd[idx], cell[idx], U[idx], F["n_dec"])
                   for idx in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(fs <= 0))

    rng2 = np.random.default_rng(SEED_P)
    ncell = 7 * F["n_dec"]
    cell_idx = [np.where(cell == c)[0] for c in range(ncell)]
    k_per = [int(U[ix].sum()) for ix in cell_idx]
    ps = np.empty(B)
    for b in range(B):
        u2 = np.zeros(n, bool)
        for ix, k in zip(cell_idx, k_per):
            if k:
                u2[rng2.choice(ix, size=k, replace=False)] = True
        ps[b] = stat(y, wd, cell, u2, F["n_dec"])
    p_null = float(np.mean(ps >= f))
    p_main = max(p_boot, p_null)

    split = np.datetime64(SPLIT, "D")
    h1 = (ds < split) & U
    h2 = (ds >= split) & U
    raw_f = float(y[U].mean() - y[~U].mean())

    # 요일별 서술
    by_wd = {}
    for w in range(5):
        mw = (wd == w)
        by_wd[WD_NAME[w]] = dict(
            n=int((mw & U).sum()), n_nonmask=int((mw & ~U).sum()),
            f_wd=float(y[mw & U].mean() - y[mw & ~U].mean()),
            share_of_mask=float((mw & U).sum() / U.sum()),
            share_of_nonmask=float((mw & ~U).sum() / (~U).sum()),
            resid_f=float(r[mw & U].mean()),
        )
    out = dict(
        experiment="e496_mask_weekday_match", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask_use=int(U.sum()), mask_all=F["mask_all"],
        mask_share=float(U.mean()), cells=ncell, small_cells=int((~ok).sum()),
        decades=F["decs"],
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        boot_med=float(np.median(fs)),
        f_h1=float(r[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(r[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA,
        raw_f=raw_f, weekday_component=float(raw_f - f),
        by_weekday=by_wd,
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, seed=SEED_B, b=B):
    y, wd, cell, U = F["y"], F["wd"], F["cell"], F["U"]
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    rng = np.random.default_rng(seed)
    fs = np.array([stat(y[idx], wd[idx], cell[idx], U[idx], F["n_dec"])
                   for idx in blocks_idx(rng, len(y), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1))


def sens():
    out = {}
    out["base"] = _f_se(build_full())
    out["weekday_only"] = _f_se(build_full(use_decade=False))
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
    for k in ("y", "wd", "cell", "U", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    return out


def per_mask():
    dates, r, m, rfb, sha_sp, miss = E.build()
    F0 = build_full()
    idx_full = np.searchsorted(dates.astype("datetime64[D]"), F0["dates"])
    rows = {}
    for name in NAMES6:
        F = dict(F0)
        F["U"] = m[name][idx_full]
        f, se = _f_se(F, b=400)
        rows[name] = dict(f=f, se=se, n=int(F["U"].sum()))
    return rows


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
    else:
        raise SystemExit(f"unknown mode {mode}")
