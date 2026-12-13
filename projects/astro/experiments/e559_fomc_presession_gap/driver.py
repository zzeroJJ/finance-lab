"""e559 — FOMC 결정일 당일 세션(발표 전, 아시아 7+유럽 7)의 시가 갭이 그 밖의 날보다 큰가 (U16 사전 축의 개장 몫).

prereg.md §e559_fomc_presession_gap. 실행: python driver.py [power|main|selftest]

주 통계량 f = 시장×연도 고정효과 회귀 y = a_{m,y} + f*mask + e 의 f, y = 100*ln(Open_t/Close_{t-1}) (%).
mask(t) = 1 <=> date_t 가 FOMC 결정일 d(kind=scheduled)와 같은 날이고, 그 시장 세션이 발표(14:00 ET) 전에 닫히는 아시아 7·유럽 7 시장이다.
power 모드는 SD·SE·MDE·행 수만 출력한다(주 통계량 점값 없음).
"""
import sys
import json
import numpy as np
import pandas as pd
from pathlib import Path

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data" / "raw" / "e307_idx15_20261113"
SP = ROOT / "data" / "raw" / "sp500_yahoo_1d.csv"
FOMC = ROOT / "data" / "raw" / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv"

SYMS = ["aex", "axjo", "bsesn", "fchi", "ftse", "gdaxi", "gsptse",
        "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
EUROPE = {"aex", "fchi", "gdaxi", "gsptse", "ibex", "ssmi", "ftse"}
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP_HI = 10
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 559001, 559002, 559003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. 단위는 %(로그 수익률). prereg.md e558 §3.
DSTAR = 0.0400  # power 점검(MDE80 ≤ 4.00bp) 뒤 확정 (prereg §3)


def decisions():
    d = pd.read_csv(FOMC)
    d = d[d["kind"] == "scheduled"]
    dt = pd.to_datetime(d["date"]).values.astype("datetime64[D]")
    ok = (dt >= np.datetime64(START)) & (dt <= np.datetime64(END))
    return np.unique(dt[ok])


def _mask_from_decisions(d, dec, mode="day"):
    """결정일 당일 세션('day'), 결정일 이후 첫 관측일('next', 같은 날 포함), 그 다음 관측일('second'),
    결정일 이후 첫 관측일 가운데 같은 날을 뺀 판('next_strict')."""
    n = len(d)
    m = np.zeros(n, bool)
    if n < 2:
        return m
    if mode == "day":
        m[:] = np.isin(d, dec)
        return m
    lo = np.searchsorted(d, dec, side="left")
    hi = np.searchsorted(d, dec, side="right")
    first = np.where(lo != hi, lo, -1)
    alt = np.searchsorted(d, dec, side="right")
    idx = np.where(first >= 0, first, alt)
    shift = 0 if mode == "next" else 1
    for i in idx:
        j = i + shift
        if 0 <= j < n and j >= 1:
            m[j] = True
    if mode == "next_strict":
        same = np.isin(d, dec)
        for i in np.where(m)[0]:
            if same[i]:
                m[i] = False
                if i + 1 < n:
                    m[i + 1] = True
    return m


def load_panel_market(sym, mode="day", dec=None):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    dd = df["Date"].values.astype("datetime64[D]")
    o = df["Open"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(dd)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(dd).astype(int)
    ok = (o > 0) & (c > 0) & (gap <= GAP_HI)
    yi = np.full(n, np.nan)
    yg = np.full(n, np.nan)
    prev = np.full(n, np.nan)
    prev[1:] = c[:-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        yi[:] = 100.0 * np.log(c / o)
        yg[:] = 100.0 * np.log(o / prev)
    yi[~ok] = np.nan
    yg[~ok | ~np.isfinite(yg)] = np.nan
    mask = _mask_from_decisions(dd, dec, mode) & ok
    return dd, yg, yi, mask, gap


def load_sp(dec):
    df = pd.read_csv(SP, parse_dates=["date"])[["date", "open", "close"]]
    df = df.sort_values("date").drop_duplicates("date")
    df = df[(df["date"] >= "1970-01-05") & (df["date"] <= "2026-12-11")]
    dd = df["date"].values.astype("datetime64[D]")
    o = df["open"].values.astype(float)
    c = df["close"].values.astype(float)
    n = len(dd)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(dd).astype(int)
    ok = (o > 0) & (c > 0) & (gap <= GAP_HI)
    yi = np.full(n, np.nan)
    yg = np.full(n, np.nan)
    prev = np.full(n, np.nan)
    prev[1:] = c[:-1]
    with np.errstate(divide="ignore", invalid="ignore"):
        yi[:] = 100.0 * np.log(c / o)
        yg[:] = 100.0 * np.log(o / prev)
    yi[~ok] = np.nan
    yg[~ok | ~np.isfinite(yg)] = np.nan
    mask = _mask_from_decisions(dd, dec, "day") & ok
    return dd, yg, yi, mask


def build_panel(syms=None, mode="day"):
    syms = SYMS if syms is None else syms
    dec = decisions()
    rows, info = [], []
    for i, sym in enumerate(syms):
        d, yg, yi, mask, gap = load_panel_market(sym, mode, dec)
        m = ~np.isnan(yg) & ~np.isnan(yi)
        yr = d[m].astype("datetime64[Y]").astype(int) + 1970
        loc = pd.factorize(yr)[0]
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=yg[m], yi=yi[m], mask=mask[m],
                                      cell=loc + i * 1000)))
        info.append(dict(sym=sym, rows=int(m.sum()), mask=int((mask & m).sum()),
                         start=str(d[0]), end=str(d[-1]), gap_bad=int((gap > GAP_HI).sum())))
    df = pd.concat(rows, ignore_index=True)
    return df, info


def cell_parts(y, mask, cell):
    n_c = np.bincount(cell).astype(float)
    k_c = np.bincount(cell, weights=mask.astype(float))
    sy_c = np.bincount(cell, weights=y)
    sm_c = np.bincount(cell, weights=y * mask)
    with np.errstate(divide="ignore", invalid="ignore"):
        ybar = sy_c / n_c
        S = sm_c - k_c * ybar
        w = k_c * (n_c - k_c) / n_c
    ok = (n_c > 0) & (k_c > 0) & (n_c - k_c > 0)
    return S[ok], w[ok]


def cells(df):
    return [(g["y"].values, g["mask"].values.astype(bool), g["cell"].values.astype(int))
            for _, g in df.groupby("sym", sort=False)]


def panel_parts(df):
    return [cell_parts(y, m, c) for y, m, c in cells(df)]


def f_from(parts):
    S = np.concatenate([a for a, _ in parts])
    w = np.concatenate([b for _, b in parts])
    return float(S.sum() / w.sum())


def cell_detail(df):
    out = []
    for sym, g in df.groupby("sym", sort=False):
        for c, gg in g.groupby("cell", sort=False):
            m = gg["mask"].values.astype(bool)
            y = gg["y"].values
            n = len(y)
            k = int(m.sum())
            if k == 0 or k == n:
                out.append(dict(sym=sym, cell=int(c), n=n, k=k, a=np.nan, b=np.nan))
                continue
            ybar = y.mean()
            out.append(dict(sym=sym, cell=int(c), n=n, k=k,
                            a=float((y[m] - ybar).mean()), b=float((y[~m] - ybar).mean())))
    return out


def main_f(df):
    parts = panel_parts(df)
    det = cell_detail(df)
    per_m = []
    for sym, g in df.groupby("sym", sort=False):
        per_m.append(dict(sym=sym, n=len(g), mask=int(g["mask"].sum()),
                          a=float(g.loc[g["mask"], "y"].mean() - g["y"].mean()),
                          b=float(g.loc[~g["mask"], "y"].mean() - g["y"].mean())))
    return f_from(parts), per_m, det


def boot_se(df, Bn, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    cl = cells(df)
    fs = np.empty(Bn)
    for b in range(Bn):
        parts = []
        for y, m, c in cl:
            n = len(y)
            nb = int(np.ceil(n / block))
            starts = rng.integers(0, n, nb)
            idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
            parts.append(cell_parts(y[idx], m[idx].astype(float), c[idx]))
        fs[b] = f_from(parts)
    return fs


def placebo(df, Bn, seed):
    rng = np.random.default_rng(seed)
    cl = cells(df)
    nulls = np.empty(Bn)
    for b in range(Bn):
        parts = []
        for y, m, c in cl:
            n = len(y)
            off = int(rng.integers(20, n - 20))
            mm = np.roll(m, off)
            parts.append(cell_parts(y, mm.astype(float), c))
        nulls[b] = f_from(parts)
    return nulls


def report_power():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["mask"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    y = dfi["y"].values
    m = dfi["mask"].values.astype(bool)
    n, eve = len(dfi), int(m.sum())
    se_iid = float(np.sqrt(np.var(y[m], ddof=1) / eve + np.var(y[~m], ddof=1) / (n - eve)))
    fs = boot_se(dfi, 500, SEED)
    se_b = float(np.std(fs, ddof=1))
    return dict(mode="power", markets_in=keep,
                markets_out=[s["sym"] for s in info if s["sym"] not in keep],
                rows=n, mask=eve, share=round(eve / n, 6),
                SD_y=round(float(np.std(y, ddof=1)), 4),
                SD_mask=round(float(np.std(y[m], ddof=1)), 4),
                SD_rest=round(float(np.std(y[~m], ddof=1)), 4),
                SE_iid=round(se_iid, 6), SE_boot500=round(se_b, 6),
                MDE=round(MDEK * se_b, 6), DSTAR=DSTAR, per_market=info)


def sens(df, f0):
    out = {"main_bp": round(f0 * 100, 4)}
    keep = set(df["sym"].unique())
    dec = decisions()
    df2, _ = build_panel(mode="next_strict")
    out["post_session_gap"] = round(main_f(df2[df2["sym"].isin(keep)])[0] * 100, 4)
    out["presession_intraday"] = round(main_f(df.assign(y=df["yi"]))[0] * 100, 4)
    df3, _ = build_panel(syms=SYMS + ["bvsp"])
    out["with_bvsp"] = round(main_f(df3)[0] * 100, 4)
    for nm, sset in [("asia", ASIA), ("europe", EUROPE)]:
        out[nm] = round(main_f(df[df["sym"].isin(sset)])[0] * 100, 4)
    out["y2000_up"] = round(main_f(df[df["date"] >= np.datetime64("2000-01-01")])[0] * 100, 4)
    out["y2010_up"] = round(main_f(df[df["date"] >= np.datetime64("2010-01-01")])[0] * 100, 4)
    out["pre1994"] = round(main_f(df[df["date"] < np.datetime64("1994-02-04")])[0] * 100, 4)
    out["post1994"] = round(main_f(df[df["date"] >= np.datetime64("1994-02-04")])[0] * 100, 4)
    _, per_m, det = main_f(df)
    out["equal_weight"] = round(float(np.mean([p["a"] - p["b"] for p in per_m])) * 100, 4)
    out["per_market_f"] = {p["sym"]: round((p["a"] - p["b"]) * 100, 3) for p in per_m}
    out["n_positive"] = int(sum(1 for p in per_m if p["a"] - p["b"] > 0))
    d = df.copy()
    d["yr"] = d["date"].values.astype("datetime64[Y]").astype(int) + 1970
    sd = d.groupby("yr")["y"].transform("std")
    d["y"] = d["y"] / sd
    out["year_sd_norm"] = round(main_f(d)[0] * 100, 4)
    md = ((df["date"].dt.month == 12) & (df["date"].dt.day >= 20)) | \
         ((df["date"].dt.month == 1) & (df["date"].dt.day <= 3))
    out["no_yearend"] = round(main_f(df[~md.values])[0] * 100, 4)
    # 요일 구성: 마스크 요일 비중과 요일 통제 판(시장×요일 고정효과 근사 = 요일별 셀 분해)
    wd = df["date"].dt.weekday
    out["mask_weekday_share"] = {str(k): round(float((wd[df["mask"]] == k).mean()), 4) for k in range(5)}
    dd = df.copy()
    dd["wd"] = wd.values
    for lab, keys in [("wd_only", ["wd"]), ("sym_wd", ["sym", "wd"])]:
        g = dd.groupby(keys, sort=False)["y"]
        dd["y"] = dd["y"] - g.transform("mean")
        mm = dd.groupby(keys, sort=False)["mask"].transform("mean")
        dd["res"] = dd["mask"].astype(float) - mm
        out[lab] = round(float((dd["y"] * dd["res"]).sum() / (dd["res"] ** 2).sum()) * 100, 4)
    try:
        d_, y_, yi_, m_ = load_sp(dec)
        good = ~np.isnan(y_)
        dfsp = pd.DataFrame(dict(date=d_[good], sym="spx", y=y_[good], mask=m_[good]))
        dfsp["cell"] = pd.factorize(dfsp["date"].values.astype("datetime64[Y]").astype(int) + 1970)[0]
        out["spx_ref"] = round(main_f(dfsp)[0] * 100, 4)
        out["spx_pre1998"] = round(main_f(dfsp[dfsp["date"] < np.datetime64("1998-01-01")])[0] * 100, 4)
        out["spx_post1998"] = round(main_f(dfsp[dfsp["date"] >= np.datetime64("1998-01-01")])[0] * 100, 4)
    except Exception as e:  # pragma: no cover
        out["spx_ref"] = f"err:{e}"
    return out


def report_main():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["mask"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    f0, per_m, det = main_f(dfi)
    fs = boot_se(dfi, B, SEED)
    se = float(np.std(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - np.median(fs)) >= abs(f0)))
    nulls = placebo(dfi, B_PERM, SEED2)
    p_null = float(np.mean(np.abs(nulls) >= abs(f0)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs, [2.5, 97.5])
    halves, hv = {}, {}
    for tag, sub in [("h1", dfi[dfi["date"] < np.datetime64(HALF)]),
                     ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]:
        halves[tag] = round(float(main_f(sub)[0]) * 100, 4)
        hv[tag] = dict(rows=len(sub), mask=int(sub["mask"].sum()))
    if f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "발표 전 갭 있음"
    elif f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대(발표 전 갭 음)"
    elif abs(f0) < DSTAR and MDEK * se <= DSTAR:
        judge = "같다(없음)"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f_pct=round(f0, 6), f_bp=round(f0 * 100, 4),
               SE_bp=round(se * 100, 4), MDE_bp=round(MDEK * se * 100, 4), DSTAR_bp=DSTAR * 100,
               p_boot=round(p_boot, 4), p_null=round(p_null, 4), p_main=round(p_main, 4),
               ci_bp=[round(float(lo) * 100, 4), round(float(hi) * 100, 4)],
               boot_median_bp=round(float(np.median(fs)) * 100, 4),
               placebo_median_bp=round(float(np.median(nulls)) * 100, 4),
               halves=halves, halves_n=hv, judge=judge,
               markets=keep, rows=len(dfi), mask=int(dfi["mask"].sum()),
               share=round(float(dfi["mask"].mean()), 6),
               mask_a=round(float(dfi.loc[dfi["mask"], "y"].mean()), 4),
               mask_b=round(float(dfi.loc[~dfi["mask"], "y"].mean()), 4),
               cells=len(det), cell_min=int(min(d["n"] for d in det)),
               per_market={p["sym"]: dict(n=p["n"], mask=p["mask"], a=round(p["a"] * 100, 3),
                                          b=round(p["b"] * 100, 3), d=round((p["a"] - p["b"]) * 100, 3))
                           for p in per_m})
    out["sens"] = sens(dfi, f0)
    return out


def selftest():
    res = {}
    df = pd.DataFrame(dict(sym=["a"] * 8 + ["b"] * 6,
                           cell=[1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4],
                           y=[1., 2., 3., 4., 5., 6., 7., 8., 1.5, 2.5, 3.5, 1., 9., 10.],
                           mask=[True, False, False, False, False, True, False, False,
                                 False, True, False, False, True, False]))
    f_toy = main_f(df)[0]
    X = pd.get_dummies(df["cell"]).values.astype(float)
    A = np.column_stack([df["mask"].values.astype(float), X])
    beta, *_ = np.linalg.lstsq(A, df["y"].values, rcond=None)
    res["a_hand_calc"] = dict(f=round(f_toy, 8), ols=round(float(beta[0]), 8),
                              ok=bool(abs(f_toy - beta[0]) < 1e-9))
    panel, info = build_panel()
    keep = [s["sym"] for s in info if s["mask"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = panel[panel["sym"].isin(keep)].reset_index(drop=True)
    f1 = main_f(dfi)[0]
    d = dfi.copy()
    d["rm"] = d["y"] - d.groupby("cell")["y"].transform("mean")
    d["mm"] = d["mask"].astype(float) - d.groupby("cell")["mask"].transform("mean")
    f_ind = float((d["rm"] * d["mm"]).sum() / (d["mm"] * d["mm"]).sum())
    res["b_indep"] = dict(f=round(f1, 8), within=round(f_ind, 8),
                          ok=bool(abs(f1 - f_ind) < 1e-9))
    d3 = dfi.copy()
    d3.loc[d3["mask"], "y"] += 10.0
    f2 = main_f(d3)[0]
    res["c_inject"] = dict(base=round(f1, 6), inj=round(f2, 6), diff=round(f2 - f1, 6),
                           ok=bool(abs(f2 - f1 - 10.0) < 1e-9))
    r1 = boot_se(dfi, 50, SEED)
    r2 = boot_se(dfi, 50, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    # (e) 마스크 구조: 마스크 행의 날짜는 모두 FOMC 결정일이고, 결정일이 아닌 행에는 마스크가 없다.
    dec = decisions()
    bad = tot = nondec = 0
    for sym in keep:
        dd, yy, yi_, mm, gg = load_panel_market(sym, "day", dec)
        m_ = ~np.isnan(yy)
        tot += int((mm & m_).sum())
        dhit = np.isin(dd, dec)
        bad += int((mm & m_ & ~dhit).sum())
        nondec += int((m_ & ~mm & dhit).sum())
    res["e_structure"] = dict(mask_days=tot, violations=bad, missed=nondec,
                              ok=bool(bad == 0 and nondec == 0))
    sh = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(sh, 4), ok=bool(0.02 <= sh <= 0.08))
    nl = placebo(dfi, 200, SEED3)
    res["g_placebo"] = dict(median=round(float(np.median(nl)) * 100, 6),
                            SD=round(float(np.std(nl, ddof=1)) * 100, 6),
                            ok=bool(abs(np.median(nl)) <= max(0.2 * abs(f1), 0.05 / 100)))
    cs = dfi.groupby("cell").size()
    res["h_cells"] = dict(cells=int(len(cs)), min=int(cs.min()), median=int(cs.median()),
                          ok=bool(cs.min() >= 20))
    h1 = dfi[dfi["date"] < np.datetime64(HALF)]
    h2 = dfi[dfi["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(n1=len(h1), n2=len(h2), total=len(dfi),
                           ok=bool(len(h1) + len(h2) == len(dfi)))
    res["j_y"] = dict(nan=int(dfi["y"].isna().sum()), p999=round(float(dfi["y"].quantile(.999)), 3),
                      ok=bool(dfi["y"].isna().sum() == 0))
    res["k_decisions"] = dict(n=int(len(dec)), first=str(dec[0]), last=str(dec[-1]),
                             ok=bool(len(dec) > 300))
    return res


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        print(json.dumps(report_power(), ensure_ascii=False, indent=1))
    elif mode == "main":
        print(json.dumps(report_main(), ensure_ascii=False, indent=1))
    else:
        r = selftest()
        r["ALL_OK"] = all(v.get("ok", True) for v in r.values() if isinstance(v, dict))
        print(json.dumps(r, ensure_ascii=False, indent=1))
