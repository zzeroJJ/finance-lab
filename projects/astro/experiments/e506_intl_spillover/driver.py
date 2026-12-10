"""e506 — A9 마스크일 효과가 미국장 밖으로 하루 늦게 전파되는가(직전 미국일 수익 통제).

주 통계량 f = 시장 고정효과 패널 회귀

    y_{m,t} = a_m + b · x_t + f · mask_t + e

의 mask_t 계수(bp/일). y는 시장 m의 자기 거래일 t 수익률(bp), x_t는 t보다 앞선 마지막
미국 거래일의 S&P500 수익률(bp), mask_t는 그 미국 거래일의 A9 6마스크 유니온이다.
시장 13개는 미국장 마감 전에 닫는 곳만 쓴다(bvsp·gsptse 제외).

사전등록: projects/astro/prereg.md §e506_intl_spillover.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 행 수만 출력한다(주 통계량 점값 없음).
"""
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"

START, END = "1980-01-02", "2026-10-22"
SPLIT = "2003-01-01"
GAPMAX = 10          # 직전 미국 거래일과의 달력일 간격 상한
RCLIP = 2500.0       # |r| > 25% 는 결측
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 506001, 506002, 506003

SYMS = ["aex", "axjo", "bsesn", "fchi", "ftse", "gdaxi", "hsi", "ibex",
        "ks11", "n225", "ssmi", "sti", "twii"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
EXCL = ["bvsp", "gsptse"]          # 미국장과 동시에 거래하는 시장(주 표본 제외)
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e506 §3.
DELTA = 7.00

_CACHE = {}


def load_masks():
    """S&P 달력과 A9 마스크 6개. e458 build()를 그대로 쓴다(정의 재사용)."""
    import importlib.util
    p = D.parent / "e458_phpre_book_marginal" / "driver.py"
    s = importlib.util.spec_from_file_location("e458d", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    dates, r, masks, rfb, sha, miss = m.build()
    x = dates.astype("datetime64[D]")
    keep = (x >= np.datetime64(START)) & (x <= np.datetime64(END))
    dm = {k: masks[k][keep] for k in NAMES}
    return x[keep], r[keep], dm, sha


def index_returns(sym):
    if sym in _CACHE:
        return _CACHE[sym]
    df = pd.read_csv(BUNDLE / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    if len(d) > 1:
        step = np.r_[9999, np.diff(d).astype(int)]
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[step > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    _CACHE[sym] = (d, r)
    return d, r


def build(syms=SYMS, drop_names=()):
    spd, rsp, dm, sha = load_masks()
    U = np.zeros(len(spd), bool)
    for k in NAMES:
        if k not in drop_names:
            U |= dm[k]
    ui_all, y_all, x_all, mk_all, gap_all = [], [], [], [], []
    per = {}
    for s in syms:
        d, r = index_returns(s)
        idx = np.searchsorted(spd, d, side="left") - 1
        ok0 = idx >= 0
        gap = np.full(len(d), 10 ** 6)
        gap[ok0] = (d[ok0] - spd[idx[ok0]]).astype(int)
        xi = rsp[np.clip(idx, 0, len(spd) - 1)]
        ok = (ok0 & (gap <= GAPMAX) & np.isfinite(r) & np.isfinite(xi)
              & (d >= np.datetime64(START)) & (d <= np.datetime64(END)))
        j = np.where(ok)[0]
        k = len(per)
        ui_all.append(idx[j])
        y_all.append(r[j])
        x_all.append(xi[j])
        gap_all.append(gap[j])
        mk_all.append(np.full(len(j), k))
        per[s] = int(len(j))
    ui = np.concatenate(ui_all).astype(int)
    y = np.concatenate(y_all)
    x = np.concatenate(x_all)
    gap = np.concatenate(gap_all).astype(int)
    mk = np.concatenate(mk_all).astype(int)
    order = np.argsort(ui, kind="stable")
    ui, y, x, gap, mk = ui[order], y[order], x[order], gap[order], mk[order]
    off = np.searchsorted(ui, np.arange(len(spd) + 1))
    return dict(spd=spd, U=U, ui=ui, y=y, x=x, gap=gap, mk=mk, off=off,
                rpd=np.diff(off), n_dates=len(spd), per=per, K=len(per),
                masks={k: dm[k] for k in NAMES}, sha=sha, syms=list(per))


def gather(dat, didx):
    starts = dat["off"][didx]
    lens = dat["rpd"][didx]
    tot = int(lens.sum())
    if tot == 0:
        return np.empty(0, int)
    base = starts - np.r_[0, np.cumsum(lens)[:-1]]
    return np.repeat(base, lens) + np.arange(tot)


def fit(dat, rows, mask_vec, control=True):
    y = dat["y"][rows]
    mk = dat["mk"][rows]
    m = mask_vec[rows].astype(float)
    K = dat["K"]
    n = np.bincount(mk, minlength=K).astype(float)
    inv = np.where(n > 0, 1.0 / np.maximum(n, 1.0), 0.0)

    def dmz(v):
        return v - (np.bincount(mk, v, minlength=K) * inv)[mk]

    yd = dmz(y)
    md = dmz(m)
    if control:
        xd = dmz(dat["x"][rows])
        a11, a12, a22 = xd @ xd, xd @ md, md @ md
        b1, b2 = xd @ yd, md @ yd
        det = a11 * a22 - a12 * a12
        return float((a11 * b2 - a12 * b1) / det), float((a22 * b1 - a12 * b2) / det)
    return float((md @ yd) / (md @ md)), float("nan")


def boot(dat, Bn=B, seed=SEED_B, block=BLOCK):
    rng = np.random.default_rng(seed)
    n = dat["n_dates"]
    nb = int(np.ceil(n / block))
    mask_vec = dat["U"][dat["ui"]]
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[i] = fit(dat, gather(dat, ii), mask_vec)[0]
    return out


def null_draws(dat, Bn=B, seed=SEED_P):
    rng = np.random.default_rng(seed)
    n = dat["n_dates"]
    rows = np.arange(len(dat["y"]))
    out = np.empty(Bn)
    for i in range(Bn):
        s = int(rng.integers(1, n))
        out[i] = fit(dat, rows, np.roll(dat["U"], s)[dat["ui"]])[0]
    return out


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    return float(np.mean(np.abs(d - f) >= abs(f)))


def p_null(draws, f):
    d = draws[np.isfinite(draws)]
    return float(np.mean(np.abs(d) >= abs(f)))


def halves(dat):
    cut = int(np.searchsorted(dat["spd"], np.datetime64(SPLIT)))
    mask_vec = dat["U"][dat["ui"]]
    r = np.arange(len(dat["y"]))
    m1 = dat["ui"] < cut
    return (fit(dat, r[m1], mask_vec)[0], fit(dat, r[~m1], mask_vec)[0],
            int(m1.sum()), int((~m1).sum()))


def power():
    dat = build()
    rows = np.arange(len(dat["y"]))
    mask_vec = dat["U"][dat["ui"]]
    bd = boot(dat)
    se = float(np.nanstd(bd, ddof=1))
    out = dict(n_rows=int(len(dat["y"])), n_markets=dat["K"],
               n_mask_rows=int(mask_vec.sum()), mask_share=round(float(mask_vec.mean()), 6),
               n_mask_dates=int(dat["U"].sum()), n_dates=dat["n_dates"],
               sd_y=round(float(np.std(dat["y"], ddof=1)), 4),
               sd_x=round(float(np.std(dat["x"], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               per=dat["per"], dates=[str(dat["spd"][0]), str(dat["spd"][-1])])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=DELTA, quiet=False):
    dat = build()
    rows = np.arange(len(dat["y"]))
    mask_vec = dat["U"][dat["ui"]]
    f, b = fit(dat, rows, mask_vec)
    bd = boot(dat)
    nd = null_draws(dat)
    se = float(np.nanstd(bd, ddof=1))
    mde = K_MDE * se
    pb = p_boot(bd, f)
    pn = p_null(nd, f)
    h1, h2, n1, n2 = halves(dat)
    naive = fit(dat, rows, mask_vec, control=False)[0]
    per_mkt = {}
    for k, s in enumerate(dat["syms"]):
        sel = dat["mk"] == k
        per_mkt[s] = dict(n=int(sel.sum()), n_mask=int((sel & mask_vec).sum()),
                          f=round(fit(dat, rows[sel], mask_vec)[0], 4),
                          naive=round(fit(dat, rows[sel], mask_vec, control=False)[0], 4))
    out = dict(f=round(f, 4), b=round(b, 4), se_boot=round(se, 4), mde=round(mde, 4),
               p_boot=round(pb, 4), p_null=round(pn, 4), p_main=round(max(pb, pn), 4),
               ci=[round(f - 1.96 * se, 4), round(f + 1.96 * se, 4)],
               boot_median=round(float(np.nanmedian(bd)), 4),
               boot_q=[round(float(np.nanpercentile(bd, 2.5)), 4),
                       round(float(np.nanpercentile(bd, 97.5)), 4)],
               halves=[round(h1, 4), round(h2, 4)], half_n=[n1, n2],
               naive=round(naive, 4), n_rows=int(len(dat["y"])),
               n_mask_rows=int(mask_vec.sum()), n_mask_dates=int(dat["U"].sum()),
               delta=delta, per_mkt=per_mkt)
    if not quiet:
        print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def _with_u(dat, u):
    d = dict(dat)
    d["U"] = u
    return d


def sens():
    dat = build()
    rows = np.arange(len(dat["y"]))
    mv = dat["U"][dat["ui"]]
    g = dat["gap"]
    asia = np.isin(dat["mk"], [dat["syms"].index(s) for s in SYMS if s in ASIA])
    eur = ~asia
    out = {}
    out["naive_no_control"] = round(fit(dat, rows, mv, control=False)[0], 4)
    for name, keep in [("asia_only", asia), ("europe_only", eur),
                       ("absx_le_500", np.abs(dat["x"]) <= 500.0),
                       ("gap_le_3", g <= 3),
                       ("since_1990", dat["spd"][dat["ui"]] >= np.datetime64("1990-01-01"))]:
        d2 = dict(dat)
        d2["ui"], d2["y"], d2["x"], d2["gap"], d2["mk"] = (
            dat["ui"][keep], dat["y"][keep], dat["x"][keep], dat["gap"][keep], dat["mk"][keep])
        d2["off"] = np.searchsorted(d2["ui"], np.arange(d2["n_dates"] + 1))
        d2["rpd"] = np.diff(d2["off"])
        mv2 = d2["U"][d2["ui"]]
        out[name] = round(fit(d2, np.arange(len(d2["y"])), mv2)[0], 4)
    out["per_mask"] = {}
    for k in NAMES:
        d3 = _with_u(dat, dat["masks"][k])
        out["per_mask"][k] = round(fit(d3, rows, d3["U"][d3["ui"]])[0], 4)
    d15 = build(syms=SYMS + EXCL)
    out["with_bvsp_gsptse"] = round(fit(d15, np.arange(len(d15["y"])), d15["U"][d15["ui"]])[0], 4)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def selftest():
    dat = build()
    rows = np.arange(len(dat["y"]))
    mv = dat["U"][dat["ui"]]
    f, b = fit(dat, rows, mv)
    res = {}

    # (a) 회계 항등
    per_sum = int(sum(dat["per"].values()))
    share = float(mv.mean())
    us_share = float(dat["U"].mean())
    res["a_rows"] = dict(sum_per=per_sum, n_rows=int(len(rows)), diff=int(len(rows) - per_sum),
                         mask_share=round(share, 6), us_mask_share=round(us_share, 6),
                         share_diff=round(share - us_share, 6))

    # (b) 독립 재계산(파이썬 dict 루프)
    Y = {k: [] for k in range(dat["K"])}
    X = {k: [] for k in range(dat["K"])}
    M = {k: [] for k in range(dat["K"])}
    for i in range(len(rows)):
        k = int(dat["mk"][i])
        Y[k].append(dat["y"][i])
        X[k].append(dat["x"][i])
        M[k].append(1.0 if mv[i] else 0.0)
    ydd, xdd, mdd = [], [], []
    for k in Y:
        my, mx, mm = np.mean(Y[k]), np.mean(X[k]), np.mean(M[k])
        ydd += [v - my for v in Y[k]]
        xdd += [v - mx for v in X[k]]
        mdd += [v - mm for v in M[k]]
    ydd, xdd, mdd = np.array(ydd), np.array(xdd), np.array(mdd)
    a11, a12, a22 = xdd @ xdd, xdd @ mdd, mdd @ mdd
    b1, b2 = xdd @ ydd, mdd @ ydd
    f_loop = (a11 * b2 - a12 * b1) / (a11 * a22 - a12 * a12)
    res["b_independent_diff"] = float(abs(f_loop - f))

    # (c) 주입 +10bp
    d2 = dict(dat)
    d2["y"] = dat["y"] + 10.0 * mv
    res["c_inject"] = round(fit(d2, rows, mv)[0] - f, 4)

    # (d) 부호 반전
    d3 = dict(dat)
    d3["y"] = -dat["y"]
    res["d_sign"] = round(fit(d3, rows, mv)[0] + f, 10)

    # (e) e492 재현
    try:
        import importlib.util
        p = D.parent / "e492_intl_mask_panel" / "driver.py"
        s = importlib.util.spec_from_file_location("e492d", p)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        dd = m.build()
        yy, ff = m.pool(dd, np.arange(dd["n_dates"]))
        res["e_e492"] = round(m.f_stat(yy, ff), 4)
    except Exception as e:
        res["e_e492"] = f"error: {type(e).__name__}: {e}"

    # (f) 위약 오검출 40회
    rng = np.random.default_rng(SEED_S)
    nd = null_draws(dat)
    q = float(np.nanpercentile(np.abs(nd), 95))
    hits = 0
    for _ in range(40):
        s = int(rng.integers(1, dat["n_dates"]))
        fp = fit(dat, rows, np.roll(dat["U"], s)[dat["ui"]])[0]
        if abs(fp) > q:
            hits += 1
    res["f_placebo"] = dict(hits=hits, of=40, q95=round(q, 4))

    # (g) 부트 중앙값
    bd = boot(dat)
    res["g_boot"] = dict(median=round(float(np.nanmedian(bd)), 4), f=round(f, 4),
                         diff=round(float(np.nanmedian(bd)) - f, 4))

    # (h) 날짜 정렬·결측·간격
    res["h_dates"] = dict(spd_monotone=bool(np.all(np.diff(dat["spd"]).astype(int) > 0)),
                          n_nan_y=int(np.sum(~np.isfinite(dat["y"]))),
                          n_nan_x=int(np.sum(~np.isfinite(dat["x"]))),
                          gap_max=int(dat["gap"].max()), gap_med=int(np.median(dat["gap"])),
                          start=str(dat["spd"][0]), end=str(dat["spd"][-1]))

    # (i) 시장별 마스크 비율
    res["i_market_mask_share"] = {s: round(float(mv[dat["mk"] == k].mean()), 4)
                                  for k, s in enumerate(dat["syms"])}
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[mode]()
