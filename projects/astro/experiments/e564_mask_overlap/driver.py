"""e564 — A9 9마스크 마스크일 프리미엄이 겹친 마스크 수에 비례하는가(가산성 축).

f = 마스크일(k>=1) 안에서 잔차 r 의 k 기울기(절편 포함 OLS), bp/추가 마스크.
r_t = y_t - ctrl(cell_t), y = 일별 로그 초과수익 bp, cell = 직전 21거래일 실현변동성 5분위 x 연대 10.
ctrl(cell) = 보통일(k=0) y 평균(30행 미만이면 분위만 맞춘 통제).
k_t = A9 9마스크(PH_PRE·T7·SANTA·TOM·WOM1xDOWF·WOM1xDOWW·WOM5xDOWW·REBOUND·FOMC) 활성 개수.

사용: python driver.py [power|main|sens|selftest|counts]
power 모드는 SD·SE·MDE·일수만 출력한다(기울기 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E563 = D.parent / "e563_mask_prevday" / "driver.py"

START_LABEL = "1928-01-03"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
MIN_CELL = 30
Q_NQ = 5
VOLWIN = 21
DELTA = 8.00
SEED_B, SEED_P = 564001, 564002
B = 2000
BLOCK = 21
K_MDE = 2.8


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


M = imp("d563", E563)
E = M.E


def build(nq=Q_NQ, volwin=VOLWIN, use_decade=True, use_rf=True, since=None):
    F = M.build_full(nq=nq, volwin=volwin, use_decade=use_decade, use_rf=use_rf, since=since)
    dates, r, mk, rfb, sha, miss = E.build()
    idx = np.searchsorted(dates, F["dates"].astype("int64"))
    K = np.zeros(len(idx), int)
    for nm in NAMES9:
        K += mk[nm][idx].astype(int)
    F["K"] = K
    F["M"] = K >= 1
    return F


def ctrl_pool(F, min_cell=MIN_CELL):
    """통제 풀 = k=0(마스크 아님)인 날."""
    y, q, cell, M_ = F["y"], F["q"], F["cell"], F["M"]
    pool = ~M_
    ncell = F["nq_"] * F["n_dec"]
    nq = F["nq_"]
    cnt = np.bincount(cell[pool], minlength=ncell).astype(float)
    sm = np.bincount(cell[pool], weights=y[pool], minlength=ncell)
    ok = cnt >= min_cell
    ctrl = np.full(ncell, np.nan)
    ctrl[ok] = sm[ok] / cnt[ok]
    if (~ok).any():
        cntq = np.bincount(q[pool], minlength=nq).astype(float)
        smq = np.bincount(q[pool], weights=y[pool], minlength=nq)
        pm = smq / np.maximum(cntq, 1.0)
        q_of = np.repeat(np.arange(nq), F["n_dec"])
        ctrl[~ok] = pm[q_of[~ok]]
    return ctrl, cnt, ok


def slope(r, K):
    sel = K >= 1
    x = K[sel].astype(float)
    v = r[sel]
    if v.size < 30:
        return np.nan
    xm = x.mean()
    dx = x - xm
    den = float(dx @ dx)
    if den <= 0:
        return np.nan
    return float(dx @ (v - v.mean()) / den)


def stat(y, q, cell, K, nq, n_dec, min_cell=MIN_CELL):
    F = dict(y=y, q=q, cell=cell, nq_=nq, n_dec=n_dec, M=(K >= 1))
    ctrl, _, _ = ctrl_pool(F, min_cell)
    r = y - ctrl[cell]
    if not np.isfinite(r[K >= 1]).all():
        return np.nan
    return slope(r, K)


def residuals(F, min_cell=MIN_CELL):
    ctrl, cnt, ok = ctrl_pool(F, min_cell)
    return F["y"] - ctrl[F["cell"]], ctrl, cnt, ok


def blocks_idx(rng, n, block=BLOCK, b=B):
    nb = int(np.ceil(n / block))
    return [np.concatenate([np.arange(s, s + block) for s in rng.integers(0, n - block + 1, nb)])[:n]
            for _ in range(b)]


def power(F):
    r, _, _, ok = residuals(F)
    sel = F["K"] >= 1
    sd = float(r[sel].std(ddof=1))
    x = F["K"][sel].astype(float)
    sd_x = float(x.std(ddof=1))
    y, q, cell, K = F["y"], F["q"], F["cell"], F["K"]
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat(y[i], q[i], cell[i], K[i], F["nq_"], F["n_dec"])
                   for i in blocks_idx(rng, len(y))])
    se = float(np.nanstd(fs, ddof=1))
    return dict(sd_r_mask=sd, sd_k=sd_x, k_mean=float(x.mean()),
                n=int(len(y)), mask=int(sel.sum()), pool=int((~sel).sum()),
                cells=int(F["nq_"] * F["n_dec"]), small_cells=int((~ok).sum()),
                se=se, mde=K_MDE * se)


def counts(F):
    K = F["K"]
    return dict(n=int(len(K)), mask=int((K >= 1).sum()), share=float((K >= 1).mean()),
                hist={int(k): int((K == k).sum()) for k in range(int(K.max()) + 1)})


def main():
    F = build()
    y, q, cell, K, ds = F["y"], F["q"], F["cell"], F["K"], F["dates"]
    r, ctrl, cnt, ok = residuals(F)
    f = slope(r, K)
    n = len(y)
    rng = np.random.default_rng(SEED_B)
    fs = np.array([stat(y[i], q[i], cell[i], K[i], F["nq_"], F["n_dec"]) for i in blocks_idx(rng, n)])
    se = float(np.nanstd(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - f) >= abs(f)))

    ncell = F["nq_"] * F["n_dec"]
    rng2 = np.random.default_rng(SEED_P)
    ps = np.empty(B)
    for b in range(B):
        K2 = np.zeros(n, int)
        for c in range(ncell):
            ix = np.where((cell == c) & (K >= 1))[0]
            if ix.size:
                K2[ix] = rng2.permutation(K[ix])
        ps[b] = stat(y, q, cell, K2, F["nq_"], F["n_dec"])
    p_null = float(np.mean(np.abs(ps) >= abs(f)))
    p_main = max(p_boot, p_null)

    sel = K >= 1
    x = K[sel].astype(float)
    v = r[sel]
    parts = {}
    for k in sorted(set(K[sel].tolist())):
        mk = K == k
        parts[int(k)] = dict(n=int(mk.sum()), mean=float(r[mk].mean()), raw=float(y[mk].mean()))
    split = np.datetime64(SPLIT, "D")
    h1 = sel & (ds < split)
    h2 = sel & (ds >= split)
    f_h1 = slope(r[h1], K[h1])
    f_h2 = slope(r[h2], K[h2])
    # 같은 겹침 안에서 마스크 집합별 잔차(참조)
    out = dict(
        experiment="e564_mask_overlap", start=START_LABEL, end=END_LABEL,
        n_all=F["n_all"], n_use=n, mask=int(sel.sum()), mask_share=float(sel.mean()),
        cells=ncell, small_cells=int((~ok).sum()), pool=int((~sel).sum()),
        k_mean=float(x.mean()), k_sd=float(x.std(ddof=1)),
        f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null, p_main=p_main,
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=f_h1, n_h1=int(h1.sum()), f_h2=f_h2, n_h2=int(h2.sum()), split=SPLIT,
        delta_star=DELTA, by_k=parts,
        raw_mask=float(y[sel].mean()), raw_pool=float(y[~sel].mean()),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def _f_se(F, block=BLOCK, seed=SEED_B, b=B):
    y, q, cell, K = F["y"], F["q"], F["cell"], F["K"]
    r, _, _, _ = residuals(F)
    f = slope(r, K)
    rng = np.random.default_rng(seed)
    fs = np.array([stat(y[i], q[i], cell[i], K[i], F["nq_"], F["n_dec"])
                   for i in blocks_idx(rng, len(y), block=block, b=b)])
    return f, float(np.nanstd(fs, ddof=1))


def sens():
    out = {}
    out["base"] = _f_se(build())
    for L in (10, 63):
        out[f"volwin{L}"] = _f_se(build(volwin=L))
    out["no_decade"] = _f_se(build(use_decade=False))
    out["decile"] = _f_se(build(nq=10))
    out["raw_return"] = _f_se(build(use_rf=False))
    global MIN_CELL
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
    for k in ("y", "q", "cell", "K", "M", "prior", "dates"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _f_se(F3)
    return out


def selftest():
    F = build()
    y, q, cell, K = F["y"], F["q"], F["cell"], F["K"]
    n = len(y)
    out = {}
    ctrl, cnt, ok = ctrl_pool(F)
    err = 0.0
    for c in np.where(ok)[0]:
        sel = (cell == c) & (K == 0)
        err = max(err, abs(ctrl[c] - y[sel].mean()))
    out["a_cell_mean_err"] = float(err)
    r, _, _, _ = residuals(F)
    f = slope(r, K)
    out["b_f"] = f
    # 같은 cell 안의 k=1 대 k>=2 평균차(다른 양, 정의 차이 기록용)
    sel1 = K == 1
    sel2 = K >= 2
    w1 = np.bincount(cell[sel1], weights=r[sel1], minlength=F["nq_"] * F["n_dec"])
    n1 = np.bincount(cell[sel1], minlength=F["nq_"] * F["n_dec"]).astype(float)
    w2 = np.bincount(cell[sel2], weights=r[sel2], minlength=F["nq_"] * F["n_dec"])
    n2 = np.bincount(cell[sel2], minlength=F["nq_"] * F["n_dec"]).astype(float)
    both = (n1 > 0) & (n2 > 0)
    d = (w2[both] / n2[both]) - (w1[both] / n1[both])
    out["b_mean_diff_k2_k1"] = float(np.average(d, weights=(n1[both] + n2[both])))
    out["b_diff"] = abs(f - out["b_mean_diff_k2_k1"])
    y2 = y.copy()
    y2[K == 3] += 10.0
    out["c_inject_delta"] = float(slope(y2 - ctrl[cell], K) - f)
    rng = np.random.default_rng(SEED_B)
    idxs = blocks_idx(rng, n, b=50)
    s1 = np.array([stat(y[i], q[i], cell[i], K[i], F["nq_"], F["n_dec"]) for i in idxs])
    s2 = np.array([stat(y[i], q[i], cell[i], K[i], F["nq_"], F["n_dec"]) for i in idxs])
    out["d_bit_identical"] = bool(np.array_equal(s1, s2))
    out["d_se50"] = float(np.nanstd(s1, ddof=1))
    # (e) k 정의: 마스크 9개 합과 일치, 최대 9
    ksum = np.zeros(n, int)
    F0 = F
    dates, rr, mk, rfb, sha, miss = E.build()
    idx = np.searchsorted(dates, F0["dates"].astype("int64"))
    for nm in NAMES9:
        ksum += mk[nm][idx].astype(int)
    out["e_k_mismatch"] = int((ksum != K).sum())
    out["e_k_max"] = int(K.max())
    out["e_k_ok"] = bool(out["e_k_mismatch"] == 0 and K.max() <= 9)
    # (f) 분위 크기
    sz = np.bincount(q, minlength=F["nq_"]) / q.size
    out["f_quintile_share"] = [round(float(v), 4) for v in sz]
    out["f_ok"] = bool(np.all(np.abs(sz - 1 / F["nq_"]) <= 0.01))
    rng2 = np.random.default_rng(SEED_P)
    ncell = F["nq_"] * F["n_dec"]
    ps = np.empty(200)
    for b in range(200):
        K2 = np.zeros(n, int)
        for c in range(ncell):
            ix = np.where((cell == c) & (K >= 1))[0]
            if ix.size:
                K2[ix] = rng2.permutation(K[ix])
        ps[b] = stat(y, q, cell, K2, F["nq_"], F["n_dec"])
    med = float(np.median(ps))
    out["g_perm_median"] = med
    out["g_ok"] = bool(abs(med) <= max(0.2 * abs(f), 0.0005))
    out["h_small_cells"] = int((~ok).sum())
    out["h_ok"] = bool(out["h_small_cells"] <= 5)
    split = np.datetime64(SPLIT, "D")
    out["i_n_h1"] = int(((F["dates"] < split) & (K >= 1)).sum())
    out["i_n_h2"] = int(((F["dates"] >= split) & (K >= 1)).sum())
    out["i_ok"] = bool(out["i_n_h1"] + out["i_n_h2"] == int((K >= 1).sum()))
    out["j_nan_y"] = int((~np.isfinite(y)).sum())
    out["j_nan_prior"] = int((~np.isfinite(F["prior"])).sum())
    out["j_ok"] = bool(out["j_nan_y"] == 0 and out["j_nan_prior"] == 0)
    out["k_cells"] = int(ncell)
    out["k_ok"] = bool(ncell == 55)
    ok_keys = ("f_ok", "g_ok", "h_ok", "i_ok", "j_ok", "k_ok", "d_bit_identical", "e_k_ok")
    out["all_ok"] = bool(all(out[k] for k in ok_keys))
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(build()), ensure_ascii=False, indent=1))
    elif mode == "counts":
        print(json.dumps(counts(build()), ensure_ascii=False, indent=1))
    elif mode == "main":
        main()
    elif mode == "sens":
        print(json.dumps(sens(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        selftest()
    else:
        raise SystemExit(f"unknown mode {mode}")
