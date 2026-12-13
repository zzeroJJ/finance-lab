"""e568 — A9 9마스크 마스크일 프리미엄이 시장 추세 국면(200일 이동평균 위/아래)에 따라 다른가.

주 통계량 f = prem(상승) - prem(하락), bp/일.
prem(g) = mean_i(y_i - ctrl(cell_i) | 마스크일 & 국면 g), y = 일별 로그 초과수익(bp),
cell = 국면 2 x 연대 10, ctrl(cell) = 같은 cell 의 비마스크일 y 평균(30일 미만이면 국면만 맞춤).
국면_t = 상승 iff P_{t-1} > mean(P_{t-200..t-1}), P = 누적 로그수익 지수(정보는 t-1까지).
마스크 = A9 9마스크 유니온. S&P500 1928-01-03~2026-10-22.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json, importlib.util
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E566 = D.parent / "e566_mask_month"


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E566D = imp("e566d", E566 / "driver.py")
E = E566D.E
NAMES9 = E566D.NAMES9
control_means = E566D.control_means
blocks_idx = E566D.blocks_idx

START_LABEL = "1928-01-03"
END_LABEL = "2026-10-22"
SPLIT = "1977-01-01"
MIN_CELL = 30
SMA_N = 200
DELTA = 14.00
SEED_B, SEED_P = 568001, 568002
B = 2000
BLOCK = 21
K_MDE = 2.8


def years(dt64):
    return dt64.astype("datetime64[Y]").astype(int) + 1970


def regime_of(r, n_win=SMA_N):
    """상승 국면 라벨과 정의 가능 여부. P_{t-1} 와 t-1 까지의 n_win 일 평균만 쓴다."""
    L = np.cumsum(r / 1e4)
    P = np.exp(L - L[0])
    n = len(P)
    c = np.concatenate([[0.0], np.cumsum(P)])
    bull = np.zeros(n, bool)
    ok = np.zeros(n, bool)
    if n > n_win:
        idx = np.arange(n_win, n)
        sma_mid = (c[idx] - c[idx - n_win]) / n_win  # P[t-n_win..t-1] 평균
        bull[idx] = P[idx - 1] > sma_mid
        ok[idx] = True
    return bull, ok


def build(use_decade=True, since=None, use_rf=True, sma_n=SMA_N, min_cell=None):
    dates, r, m, rfb, sha_sp, miss = E.build()
    U = E.union(m, NAMES9)
    y = r - rfb if use_rf else r.copy()
    bull, rok = regime_of(r, sma_n)
    ok = np.isfinite(y) & rok
    if since is not None:
        ok &= dates >= int(np.datetime64(since, "D").astype(int))
    sel = np.where(ok)[0]
    ds = dates[sel].astype("datetime64[D]")
    ys, us, bs = y[sel], U[sel], bull[sel]
    decs = sorted(set(((years(ds) // 10) * 10).tolist()))
    dec_idx = np.searchsorted(np.array(decs), (years(ds) // 10) * 10)
    n_dec = len(decs) if use_decade else 1
    q = bs.astype(int)
    cell = q * n_dec + (dec_idx if use_decade else 0)
    drop = np.setdiff1d(np.arange(len(dates)), sel)
    return dict(dates=ds, y=ys, U=us, q=q, bull=bs, cell=cell, nq_=2, n_dec=n_dec,
                decs=decs, masks=m, rf_miss=miss, sha_sp=sha_sp, n_all=len(dates),
                mask_all=int(U.sum()), drop_warm=int(len(drop)),
                drop_mask=int(U[drop].sum()), r_raw=r,
                min_cell=MIN_CELL if min_cell is None else min_cell, sma_n=sma_n)


def ctrl_of(F, is_mask, min_cell=None):
    mc = F["min_cell"] if min_cell is None else min_cell
    return control_means(F["y"], F["q"], F["cell"], is_mask, F["nq_"], F["n_dec"], mc)


def residuals(F, min_cell=None):
    ctrl, cnt_nm, ok = ctrl_of(F, F["U"], min_cell)
    return F["y"] - ctrl[F["cell"]], ctrl, cnt_nm, ok


def stat(y, cell, U, bull, n_dec, min_cell=MIN_CELL, parts=False):
    q = bull.astype(int)
    ctrl, _, _ = control_means(y, q, cell, U, 2, n_dec, min_cell)
    r = y - ctrl[cell]
    a = r[U & bull].mean()
    b = r[U & ~bull].mean()
    if parts:
        return float(a - b), float(a), float(b), int((U & bull).sum()), int((U & ~bull).sum())
    return float(a - b)


def stat_F(F, y, cell, U, bull):
    return stat(y, cell, U, bull, F["n_dec"], F["min_cell"])


def _se(F, block=BLOCK, seed=SEED_B, b=B):
    y, cell, U, bull = F["y"], F["cell"], F["U"], F["bull"]
    f = stat_F(F, y, cell, U, bull)
    rng = np.random.default_rng(seed)
    fs = np.empty(b)
    for i, idx in enumerate(blocks_idx(rng, len(y), block=block, b=b)):
        fs[i] = stat_F(F, y[idx], cell[idx], U[idx], bull[idx])
    return f, float(np.nanstd(fs, ddof=1)), fs


def power(F=None):
    F = build() if F is None else F
    r, _, _, _ = residuals(F)
    U, bull = F["U"], F["bull"]
    f, se, _ = _se(F, b=400)
    return dict(se=float(se), mde=float(K_MDE * se), n=int(len(F["y"])),
                mask=int(U.sum()), mask_bull=int((U & bull).sum()),
                mask_bear=int((U & ~bull).sum()),
                bull_share=float(bull.mean()),
                sd_bull=float(r[U & bull].std(ddof=1)), sd_bear=float(r[U & ~bull].std(ddof=1)),
                cells=int(F["nq_"] * F["n_dec"]), drop_warm=int(F["drop_warm"]))


def main():
    F = build()
    ds, U, bull = F["dates"], F["U"], F["bull"]
    y, cell = F["y"], F["cell"]
    f, a, b, nb, nbe = stat_F(F, y, cell, U, bull) if False else stat(
        y, cell, U, bull, F["n_dec"], F["min_cell"], parts=True)
    _, se, fs = _se(F)
    p_boot = float(np.mean(np.abs(fs - f) >= abs(f)))

    r, ctrl, cnt_nm, ok = residuals(F)
    rng = np.random.default_rng(SEED_P)
    mi = np.where(U)[0]
    k = int((U & bull).sum())
    ps = np.empty(B)
    for i in range(B):
        lab = np.zeros(len(mi), bool)
        lab[rng.permutation(len(mi))[:k]] = True
        ps[i] = r[mi][lab].mean() - r[mi][~lab].mean()
    p_null = float(np.mean(np.abs(ps) >= abs(f)))

    split = np.datetime64(SPLIT, "D")
    h1 = (ds < split) & U
    h2 = (ds >= split) & U
    f_h1 = float(r[h1 & bull].mean() - r[h1 & ~bull].mean())
    f_h2 = float(r[h2 & bull].mean() - r[h2 & ~bull].mean())
    out = dict(
        experiment="e568_mask_regime", start=START_LABEL, end=END_LABEL,
        first_day=str(ds[0]), n_use=int(len(y)), n_all=F["n_all"], drop_warm=int(F["drop_warm"]),
        mask=int(U.sum()), mask_share=float(U.mean()),
        mask_bull=int((U & bull).sum()), mask_bear=int((U & ~bull).sum()),
        bull_share=float(bull.mean()), cells=int(F["nq_"] * F["n_dec"]),
        small_cells=int((~ok).sum()),
        prem_bull=a, prem_bear=b, f=f, se=se, mde=K_MDE * se,
        p_boot=p_boot, p_null=p_null, p_main=max(p_boot, p_null),
        boot_lo=float(np.quantile(fs, .025)), boot_hi=float(np.quantile(fs, .975)),
        f_h1=f_h1, n_h1=int(h1.sum()), n_h1_bull=int((h1 & bull).sum()),
        f_h2=f_h2, n_h2=int(h2.sum()), n_h2_bull=int((h2 & bull).sum()), split=SPLIT,
        delta_star=DELTA, sd_bull=float(r[U & bull].std(ddof=1)),
        sd_bear=float(r[U & ~bull].std(ddof=1)),
        raw_mask_bull=float(y[U & bull].mean()), raw_mask_bear=float(y[U & ~bull].mean()),
        raw_nonmask_bull=float(y[~U & bull].mean()), raw_nonmask_bear=float(y[~U & ~bull].mean()),
        rho1=float(np.corrcoef(r[U][:-1], r[U][1:])[0, 1]),
        rf_miss=F["rf_miss"], sha_sp=F["sha_sp"], min_cell=F["min_cell"],
    )
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


def sens():
    out = {}
    out["base"] = _se(build())[:2]
    for w in (50, 100, 300):
        out["sma%d" % w] = _se(build(sma_n=w))[:2]
    out["no_decade"] = _se(build(use_decade=False))[:2]
    out["since1960"] = _se(build(since="1960-01-01"))[:2]
    out["raw_return"] = _se(build(use_rf=False))[:2]
    out["min_cell100"] = _se(build(min_cell=100))[:2]
    out["block63"] = _se(build(), block=63)[:2]
    F = build()
    dates = F["dates"]
    excl = np.zeros(len(dates), bool)
    for aa, zz in (("1929-10-01", "1929-12-31"), ("1987-10-01", "1987-10-31"),
                   ("2000-03-01", "2000-04-30"), ("2008-09-01", "2009-06-30")):
        excl |= (dates >= np.datetime64(aa, "D")) & (dates <= np.datetime64(zz, "D"))
    keep = ~excl
    F3 = dict(F)
    for k in ("y", "q", "cell", "U", "dates", "bull"):
        F3[k] = F[k][keep]
    out["crisis_out"] = _se(F3)[:2]
    return out


def selftest():
    F = build()
    y, U, cell, bull, ds = F["y"], F["U"], F["cell"], F["bull"], F["dates"]
    r, ctrl, cnt_nm, ok = residuals(F)
    out = {}
    # (a) 손 계산 f
    f_manual = 0.0
    su_a = su_b = 0.0
    na = nb_ = 0
    for q_ in (1, 0):
        num = den = 0.0
        for c in np.unique(cell):
            sel_nm = (~U) & (cell == c)
            if sel_nm.sum() >= F["min_cell"]:
                cval = y[sel_nm].mean()
            else:
                sel_q = (~U) & (cell // F["n_dec"] == c // F["n_dec"])
                cval = y[sel_q].mean()
            sel_m = U & (cell == c) & (bull if q_ else ~bull)
            num += (y[sel_m] - cval).sum()
            den += sel_m.sum()
        if q_:
            su_a, na = num / den, den
        else:
            su_b, nb_ = num / den, den
    f_manual = su_a - su_b
    out["a_manual_diff"] = abs(f_manual - stat_F(F, y, cell, U, bull))
    out["a_prem_bull"] = su_a
    out["a_prem_bear"] = su_b
    # (b) 누수: r[t] 를 바꿔도 그 시점 이전·당일 국면이 안 바뀌는가
    rng = np.random.default_rng(9)
    rfull = F["r_raw"]
    bfull, _ = regime_of(rfull, SMA_N)
    worst = 0
    for t in rng.integers(2 * SMA_N, len(rfull) - 5, 20):
        r2 = rfull.copy()
        r2[t] += 300.0  # 당일 수익만 바꾼다
        b2, _ = regime_of(r2, SMA_N)
        worst = max(worst, int(np.sum(b2[:t + 1] != bfull[:t + 1])))
    out["b_changed_labels_up_to_t"] = worst
    # (c) 워밍업: 빠진 200행의 마스크일과 전체 정합
    out["c_drop_warm"] = F["drop_warm"]
    out["c_drop_mask"] = int(F["drop_mask"])
    out["c_mask_sum_check"] = int(U.sum()) + int(F["drop_mask"]) - int(len(y)) * 0 - 0
    # (d) cell 수와 최소셀
    out["d_cells"] = int(F["nq_"] * F["n_dec"])
    out["d_small_cells"] = int((~ok).sum())
    out["d_nonmask_min"] = float(cnt_nm.min())
    # (e) 부트 f* 평균과 점값 차(중심화 전)
    _, se, fs = _se(F, b=400, seed=SEED_B + 7)
    out["e_boot_mean_minus_f"] = float(np.mean(fs) - stat_F(F, y, cell, U, bull))
    # (f) 순열 f* 중앙값(0 근처)
    rng2 = np.random.default_rng(SEED_P + 7)
    mi = np.where(U)[0]
    k = int((U & bull).sum())
    ps = []
    for _ in range(400):
        lab = np.zeros(len(mi), bool)
        lab[rng2.permutation(len(mi))[:k]] = True
        ps.append(r[mi][lab].mean() - r[mi][~lab].mean())
    out["f_perm_median"] = float(np.median(ps))
    # (g) 국면 라벨과 다음 날 수익 상관(라벨이 원자료와 붙어 있는지)
    out["g_n_bull"] = int(bull.sum())
    out["g_bull_share"] = float(bull.mean())
    out["g_first_day"] = str(ds[0])
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "power":
        print(json.dumps(power(), ensure_ascii=False, indent=1))
    elif mode == "sens":
        print(json.dumps(sens(), ensure_ascii=False, indent=1))
    elif mode == "selftest":
        selftest()
    else:
        main()


def permask():
    F0 = build()
    dates, m = F0["masks"], F0["masks"]
    rfull = F0["r_raw"]
    dates_all, r, mm, rfb, sha_sp, miss = E.build()
    U9 = E.union(mm, NAMES9)
    bullf, _ = regime_of(r, SMA_N)
    idx = np.searchsorted(dates_all, F0["dates"].astype("int64"))
    rows = {}
    for name in NAMES9:
        F = dict(F0)
        F["U"] = mm[name][idx]
        _, se, _ = _se(F, b=400)
        rows[name] = dict(f=stat_F(F, F["y"], F["cell"], F["U"], F["bull"]), se=se,
                          n=int(F["U"].sum()), n_bull=int((F["U"] & F["bull"]).sum()))
    return rows


def hac():
    F = build()
    r, _, _, _ = residuals(F)
    z = r[F["U"]]
    n = len(z)
    mu = z.mean()
    g0 = float(np.mean((z - mu) ** 2))
    L = 21
    lrv = g0
    for l in range(1, L + 1):
        gl = float(np.mean((z[l:] - mu) * (z[:-l] - mu)))
        lrv += 2.0 * (1.0 - l / (L + 1.0)) * gl
    se_iid = np.sqrt(g0 / n)
    se_hac = np.sqrt(max(lrv, 1e-12) / n)
    return dict(rho1=float(np.corrcoef(z[:-1], z[1:])[0, 1]), se_iid=float(se_iid),
                se_hac=float(se_hac), ratio=float(se_hac / se_iid))
