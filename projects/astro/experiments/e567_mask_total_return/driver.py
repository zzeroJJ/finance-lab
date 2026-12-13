"""e567 — A9 9마스크 마스크일 프리미엄이 배당 포함 CRSP 시장수익에서도 남는가.

주 통계량 f = mean_i(y_i - ctrl(cell_i) | 마스크일), bp/일.
y = 100 x (Mkt-RF) (F-F 일별, % 단위 -> bp). CRSP 가치가중 시장 포트폴리오의 배당 포함 초과수익.
cell = (직전 21관측일 실현변동성 SD 분위 5) x (연대 10). ctrl(cell) = 같은 cell 비마스크일 y 평균.
마스크 = A9 9마스크 유니온(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC),
달력은 S&P500 관측일. 표본 = F-F 일별 ∩ S&P500 관측일, 1926-07-01~2026-09-30.

사용: python driver.py [power|main|sens|permask|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, csv, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
REPO = D.parents[3]
E560 = D.parent / "e560_mask_vol"
FF = REPO / "data" / "raw" / "ff_factors_daily.csv"

START_LABEL = "1926-07-01"
END_LABEL = "2026-09-30"
SPLIT = "1977-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
MIN_CELL = 30
Q_NQ = 5
VOLWIN = 21
DELTA = 8.00
SEED_B, SEED_P = 567001, 567002
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E560D = imp("e560d", E560 / "driver.py")
E = E560D.E


def years(dt64):
    return dt64.astype("datetime64[Y]").astype(int) + 1970


def load_ff():
    """F-F 일별 Mkt-RF, RF. 날짜는 int64(일). 월·연 요약행은 8자리 날짜가 아니라 걸러진다."""
    di, mr, rf = [], [], []
    with open(FF, newline="") as fh:
        for row in csv.reader(fh):
            if not row or len(row) < 5:
                continue
            d = row[0].strip()
            if len(d) != 8 or not d.isdigit():
                continue
            try:
                di.append(int(np.datetime64(f"{d[:4]}-{d[4:6]}-{d[6:]}", "D").astype(int)))
                mr.append(float(row[1]))
                rf.append(float(row[4]))
            except ValueError:
                continue
    return (np.array(di, dtype=np.int64), np.array(mr, dtype=float), np.array(rf, dtype=float))


def build(nq=Q_NQ, volwin=VOLWIN, use_decade=True, since=None, price_index=False):
    dates, r_sp, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES9)
    ffd, ffmr, ffrf = load_ff()
    # F-F 값 -> S&P 관측일 위치. 겹치는 날짜만 쓴다.
    pos = np.searchsorted(ffd, dates)
    pos_c = np.clip(pos, 0, len(ffd) - 1)
    hit = ffd[pos_c] == dates
    y = np.full(len(dates), np.nan)
    y[hit] = 100.0 * ffmr[pos_c[hit]]
    src = r_sp - rfb if price_index else y
    ok = np.isfinite(src) & np.isfinite(rfb)
    c1 = np.concatenate([[0.0], np.cumsum(np.where(np.isfinite(r_sp), r_sp, 0.0))])
    c2 = np.concatenate([[0.0], np.cumsum(np.where(np.isfinite(r_sp), r_sp, 0.0) ** 2)])
    prior = np.full(len(dates), np.nan)
    idx = np.arange(volwin, len(dates))
    s1 = c1[idx] - c1[idx - volwin]
    s2 = c2[idx] - c2[idx - volwin]
    var = (s2 - s1 * s1 / volwin) / (volwin - 1)
    prior[idx] = np.sqrt(np.maximum(var, 0.0))
    ok &= np.isfinite(prior)
    if since is not None:
        ok &= dates >= int(np.datetime64(since, "D").astype(int))
    sel = np.where(ok)[0]
    ds = dates[sel].astype("datetime64[D]")
    ys, us, pr = src[sel], U[sel], prior[sel]
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    edges = np.quantile(pr, np.linspace(0, 1, nq + 1)[1:-1])
    q = np.searchsorted(edges, pr, side="right")
    n_dec = len(decs) if use_decade else 1
    cell = q * n_dec + (dec_idx if use_decade else 0)
    return dict(dates=ds, y=ys, U=us, prior=pr, q=q, cell=cell, nq_=nq, masks=m,
                n_dec=n_dec, decs=decs, edges=edges, rf_miss=miss, sha_sp=sha_sp,
                n_all=len(dates), mask_all=int(U.sum()), ff_match=int(hit.sum()),
                ff_rows=len(ffd), ff_first=str(np.datetime64(int(ffd[0]), "D")),
                ff_last=str(np.datetime64(int(ffd[-1]), "D")),
                core=dict(r_all=r_sp, rfb=rfb, y_price=price_index))


control_means = E560D.control_means
stat = E560D.stat
blocks_idx = E560D.blocks_idx


def residuals(F, min_cell=None):
    min_cell = MIN_CELL if min_cell is None else min_cell
    ctrl, cnt_nm, ok = control_means(F["y"], F["q"], F["cell"], F["U"], F["nq_"], F["n_dec"], min_cell)
    return F["y"] - ctrl[F["cell"]], ctrl, cnt_nm, ok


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
                cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~ok).sum()),
                start=str(F["dates"][0]), end=str(F["dates"][-1]),
                ff_rows=F["ff_rows"], ff_match=F["ff_match"])


def main():
    F = build()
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
        experiment="e567_mask_total_return", start=str(ds[0]), end=str(ds[-1]),
        start_label=START_LABEL, end_label=END_LABEL,
        n_all=F["n_all"], n_use=n, ff_rows=F["ff_rows"], ff_match=F["ff_match"],
        ff_first=F["ff_first"], ff_last=F["ff_last"],
        mask_use=int(U.sum()), mask_share=float(U.mean()), cells=ncell,
        small_cells=int((~ok).sum()), q_edges=[float(x) for x in F["edges"]],
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=float(r[h1].mean()), n_h1=int(h1.sum()),
        f_h2=float(r[h2].mean()), n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA,
        raw_f=float(y[U].mean() - y[~U].mean()),
        raw_mask=float(y[U].mean()), raw_nonmask=float(y[~U].mean()),
        vol_mask=float(F["prior"][U].mean()), vol_nonmask=float(F["prior"][~U].mean()),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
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
    out["base"] = _f_se(build())
    out["price_index_same_rows"] = _f_se(build(price_index=True))
    for L in (10, 63):
        out[f"volwin{L}"] = _f_se(build(volwin=L))
    out["no_decade"] = _f_se(build(use_decade=False))
    out["decile"] = _f_se(build(nq=10))
    MIN_CELL = 100
    out["min_cell100"] = _f_se(build())
    MIN_CELL = 30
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
    for k in ("y", "q", "cell", "U", "prior", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    return out


def per_mask():
    F0 = build()
    dates, r_sp, m, rfb, sha_sp, miss = E.build()
    idx_full = np.searchsorted(dates, F0["dates"].astype("int64"))
    rows = {}
    for name in NAMES9:
        F = dict(F0)
        F["U"] = m[name][idx_full]
        f, se = _f_se(F, b=400)
        rows[name] = dict(f=f, se=se, n=int(F["U"].sum()))
    return rows


def selftest():
    F = build()
    y, q, cell, U, ds = F["y"], F["q"], F["cell"], F["U"], F["dates"]
    n = len(y)
    out = {}
    ctrl, cnt_nm, ok = control_means(y, q, cell, U, F["nq_"], F["n_dec"])
    err = 0.0
    for c in np.where(ok)[0]:
        sel = (cell == c) & (~U)
        err = max(err, abs(ctrl[c] - y[sel].mean()))
    out["a_cell_mean_err"] = float(err)
    r, _, _, _ = residuals(F)
    f = float(r[U].mean())
    cnt = np.bincount(cell, minlength=F["nq_"] * F["n_dec"]).astype(float)
    my = np.bincount(cell, weights=y, minlength=cnt.size) / cnt
    mum = np.bincount(cell, weights=U.astype(float), minlength=cnt.size) / cnt
    yd = y - my[cell]
    md = U.astype(float) - mum[cell]
    out["b_f"] = f
    out["b_f_wls"] = float((md @ yd) / (md @ md))
    out["b_diff"] = abs(out["b_f"] - out["b_f_wls"])
    y2 = y.copy()
    y2[U] += 10.0
    out["c_inject_delta"] = float(stat(y2, q, cell, U, F["nq_"], F["n_dec"]) - f)
    rng = np.random.default_rng(SEED_B)
    idxs = blocks_idx(rng, n, b=50)
    s1 = np.array([stat(y[i], q[i], cell[i], U[i], F["nq_"], F["n_dec"]) for i in idxs])
    s2 = np.array([stat(y[i], q[i], cell[i], U[i], F["nq_"], F["n_dec"]) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    out["d_se50"] = float(np.nanstd(s1, ddof=1))
    dates, r_sp, m, rfb, sha_sp, miss = E.build()
    U_full = E.union(m, NAMES9)
    OR = np.zeros(len(dates), bool)
    for k in NAMES9:
        OR |= m[k]
    out["e_union_eq_or"] = bool(np.array_equal(OR, U_full))
    out["e_each_in_union"] = bool(all(bool((m[k] & ~U_full).sum() == 0) for k in NAMES9))
    out["e_union_all"] = int(U_full.sum())
    sz = np.bincount(q, minlength=F["nq_"]) / q.size
    out["f_quintile_share"] = [round(float(x), 4) for x in sz]
    out["f_ok"] = bool(np.all(np.abs(sz - 1 / F["nq_"]) <= 0.01))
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
    out["g_perm_median"] = float(np.median(ps))
    out["g_ok"] = bool(abs(out["g_perm_median"]) <= max(0.2 * abs(f), 0.0005))
    out["h_small_cells"] = int((~ok).sum())
    out["h_ok"] = bool(out["h_small_cells"] <= 5)
    split = np.datetime64(SPLIT, "D")
    out["i_mask_h1"] = int(((ds < split) & U).sum())
    out["i_mask_h2"] = int(((ds >= split) & U).sum())
    out["i_ok"] = bool(out["i_mask_h1"] + out["i_mask_h2"] == int(U.sum()))
    out["j_nan_y"] = int((~np.isfinite(y)).sum())
    out["j_nan_prior"] = int((~np.isfinite(F["prior"])).sum())
    out["j_ok"] = bool(out["j_nan_y"] == 0 and out["j_nan_prior"] == 0)
    out["k_cells"] = int(ncell)
    out["k_ok"] = bool(ncell == F["nq_"] * len(F["decs"]))
    # (l) F-F 날짜 정합: 겹치는 날 비율과 값 격자(2자리 반올림)
    out["l_ff_match"] = int(F["ff_match"])
    out["l_ff_rows"] = int(F["ff_rows"])
    out["l_ff_match_ok"] = bool(F["ff_match"] >= 0.99 * F["n_all"])
    vals = y[U]
    out["l_bp_grid_err"] = float(np.max(np.abs(vals * 100 - np.round(vals * 100))))
    out["l_bp_grid_ok"] = bool(out["l_bp_grid_err"] < 1e-6)
    out["all_ok"] = bool(all(out[k] for k in ("f_ok", "g_ok", "h_ok", "i_ok", "j_ok", "k_ok",
                                             "d_bit_identical", "e_union_eq_or", "e_each_in_union",
                                             "l_ff_match_ok", "l_bp_grid_ok")))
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
    elif mode == "selftest":
        selftest()
    else:
        raise SystemExit(f"unknown mode {mode}")
