"""e557 — 월말 마지막 관측일의 시가 갭이 그 밖의 날보다 큰가 (U05 TOM의 마지막 하루 갭 분해).

prereg.md §e557_me_gap_intl. 실행: python driver.py [power|main|selftest]

주 통계량 f = 시장×연도 고정효과 회귀 y = a_{m,y} + f*mask + e 의 f, y = 100*ln(Open_t/Close_{t-1}) (%).
mask(t) = 1 <=> date_t 가 그 달 마지막 관측일이고, 다음 관측일이 10일 안에 있는 다음 달이다.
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

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "ftse", "gdaxi", "gsptse",
        "hsi", "ibex", "ks11", "n225", "ssmi", "sti", "twii"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
EUROPE = {"aex", "fchi", "gdaxi", "gsptse", "ibex", "ssmi", "ftse"}
START, END = "1980-01-02", "2026-10-22"
HALF = "2008-01-01"
GAP_HI = 10
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 557001, 557002, 557003
MDEK = 2.8
MIN_MASK, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. 단위 %(로그 수익률). prereg.md e554 §3.
DSTAR = 0.0400  # power 점검 뒤 확정 (prereg §3)


def month_masks(dd, kind="last"):
    """그 달 마지막 관측일(kind='last')·끝에서 둘째(last2)·첫 관측일(first)."""
    n = len(dd)
    mon = dd.astype("datetime64[M]")
    same_next = np.zeros(n, bool)
    same_next[:-1] = mon[1:] == mon[:-1]
    nxt = np.full(n, 9999)
    nxt[:-1] = (dd[1:] - dd[:-1]).astype(int)
    prv = np.full(n, 9999)
    prv[1:] = nxt[:-1]
    # 자료가 잘린 달(마지막 관측 뒤 다음 달 관측이 10일 안에 없다)은 마스크에서 뺀다
    ok_month = np.zeros(n, bool)
    for i in range(n):
        if not same_next[i] and i + 1 < n and nxt[i] <= GAP_HI:
            ok_month[mon == mon[i]] = True
    size = np.zeros(n, dtype=int)
    rk_desc = np.zeros(n, dtype=int)
    for m in np.unique(mon):
        idx = np.where(mon == m)[0]
        size[idx] = len(idx)
        rk_desc[idx] = np.arange(len(idx), 0, -1)
    if kind == "last":
        m = (~same_next) & ok_month
    elif kind == "last2":
        m = (rk_desc <= 2) & ok_month
    elif kind == "first":
        m = np.zeros(n, bool)
        m[1:] = (mon[1:] != mon[:-1]) & (prv[1:] <= GAP_HI)
    else:
        raise ValueError(kind)
    return m


def load_panel_market(sym, kind="last"):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    dd = df["Date"].values.astype("datetime64[D]")
    o = df["Open"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(dd)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(dd).astype(int)
    pc = np.full(n, np.nan)
    pc[1:] = c[:-1]
    ok = (o > 0) & (pc > 0) & (gap <= GAP_HI)
    y = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(o / pc)
    y[~ok] = np.nan
    mask = month_masks(dd, kind) & ok
    return dd, y, mask, gap


def build_panel(syms=None, kind="last"):
    syms = SYMS if syms is None else syms
    rows, info = [], []
    for i, sym in enumerate(syms):
        d, y, mask, gap = load_panel_market(sym, kind)
        m = ~np.isnan(y)
        yr = d[m].astype("datetime64[Y]").astype(int) + 1970
        loc = pd.factorize(yr)[0]
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=y[m], mask=mask[m],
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


def f_from(parts):
    S = np.concatenate([a for a, _ in parts])
    w = np.concatenate([b for _, b in parts])
    return float(S.sum() / w.sum())


def panel_f(df):
    return f_from([cell_parts(y, m, c) for y, m, c in cells(df)])


def main_f(df):
    per_m, det = [], []
    for sym, g in df.groupby("sym", sort=False):
        per_m.append(dict(sym=sym, n=len(g), mask=int(g["mask"].sum()),
                          a=float(g.loc[g["mask"], "y"].mean() - g["y"].mean()),
                          b=float(g.loc[~g["mask"], "y"].mean() - g["y"].mean())))
        for c, gg in g.groupby("cell", sort=False):
            m = gg["mask"].values.astype(bool)
            det.append(dict(sym=sym, cell=int(c), n=len(gg), k=int(m.sum())))
    return panel_f(df), per_m, det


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
            parts.append(cell_parts(y, np.roll(m, off).astype(float), c))
        nulls[b] = f_from(parts)
    return nulls


def keep_markets(df, info):
    keep = [s["sym"] for s in info if s["mask"] >= MIN_MASK and s["rows"] >= MIN_ROWS]
    return keep, df[df["sym"].isin(keep)].reset_index(drop=True)


def report_power():
    df, info = build_panel()
    keep, dfi = keep_markets(df, info)
    y = dfi["y"].values
    m = dfi["mask"].values.astype(bool)
    n, k = len(dfi), int(m.sum())
    se_iid = float(np.sqrt(np.var(y[m], ddof=1) / k + np.var(y[~m], ddof=1) / (n - k)))
    fs = boot_se(dfi, 500, SEED)
    se_b = float(np.std(fs, ddof=1))
    return dict(mode="power", markets_in=keep,
                markets_out=[s["sym"] for s in info if s["sym"] not in keep],
                rows=n, mask=k, share=round(k / n, 6),
                SD_y=round(float(np.std(y, ddof=1)), 4),
                SD_mask=round(float(np.std(y[m], ddof=1)), 4),
                SD_rest=round(float(np.std(y[~m], ddof=1)), 4),
                SE_iid=round(se_iid, 6), SE_boot500=round(se_b, 6),
                MDE=round(MDEK * se_b, 6), DSTAR=DSTAR,
                months=int(pd.Series(dfi.loc[m, "date"]).dt.to_period("M").nunique()),
                per_market=info)


def sp_reference():
    df = pd.read_csv(SP, parse_dates=["date"])[["date", "open", "close"]]
    df = df.sort_values("date").drop_duplicates("date")
    df = df[(df["date"] >= "1970-01-05") & (df["date"] <= "2026-12-11")]
    dd = df["date"].values.astype("datetime64[D]")
    o = df["open"].values.astype(float)
    c = df["close"].values.astype(float)
    n = len(dd)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(dd).astype(int)
    pc = np.full(n, np.nan)
    pc[1:] = c[:-1]
    ok = (o > 0) & (pc > 0) & (gap <= GAP_HI)
    y = np.full(n, np.nan)
    y[:] = 100.0 * np.log(o / pc)
    y[~ok] = np.nan
    mask = month_masks(dd, "last") & ok
    m = ~np.isnan(y)
    yr = dd[m].astype("datetime64[Y]").astype(int) + 1970
    d = pd.DataFrame(dict(date=dd[m], sym="gspc", y=y[m], mask=mask[m], cell=pd.factorize(yr)[0]))
    out = dict(f_bp=round(panel_f(d) * 100, 4), rows=len(d), mask=int(d["mask"].sum()))
    for lo in ["1998-01-01"]:
        out[f"from_{lo[:4]}"] = round(panel_f(d[d["date"] >= np.datetime64(lo)]) * 100, 4)
    out["before_1998"] = round(panel_f(d[d["date"] < np.datetime64("1998-01-01")]) * 100, 4)
    return out


def sens(df, f0):
    out = {"main_bp": round(f0 * 100, 4)}
    keep = set(df["sym"].unique())
    for kind in ["last2", "first"]:
        dk, _ = build_panel(kind=kind)
        out[kind] = round(panel_f(dk[dk["sym"].isin(keep)]) * 100, 4)
    for nm, sset in [("asia", ASIA), ("europe", EUROPE)]:
        out[nm] = round(panel_f(df[df["sym"].isin(sset)]) * 100, 4)
    out["y2000_up"] = round(panel_f(df[df["date"] >= np.datetime64("2000-01-01")]) * 100, 4)
    out["y2010_up"] = round(panel_f(df[df["date"] >= np.datetime64("2010-01-01")]) * 100, 4)
    _, per_m, det = main_f(df)
    out["equal_weight"] = round(float(np.mean([p["a"] - p["b"] for p in per_m])) * 100, 4)
    out["per_market"] = {p["sym"]: dict(n=p["n"], mask=p["mask"], a=round(p["a"] * 100, 3),
                                        b=round(p["b"] * 100, 3), d=round((p["a"] - p["b"]) * 100, 3))
                         for p in per_m}
    out["n_positive"] = int(sum(1 for p in per_m if p["a"] - p["b"] > 0))
    d = df.copy()
    d["yr"] = d["date"].values.astype("datetime64[Y]").astype(int) + 1970
    d["y"] = d["y"] / d.groupby("yr")["y"].transform("std")
    out["year_sd_norm"] = round(panel_f(d) * 100, 4)
    md = ((df["date"].dt.month == 12) & (df["date"].dt.day >= 20)) | \
         ((df["date"].dt.month == 1) & (df["date"].dt.day <= 3))
    out["no_yearend"] = round(panel_f(df[~md.values]) * 100, 4)
    wd = df["date"].dt.weekday
    out["mask_weekday_share"] = {str(k): round(float((wd[df["mask"]] == k).mean()), 4) for k in range(5)}
    for lab, keys in [("wd_only", ["wd"]), ("sym_wd", ["sym", "wd"])]:
        dd = df.copy()
        dd["wd"] = wd.values
        g = dd.groupby(keys, sort=False)["y"]
        dd["yy"] = dd["y"] - g.transform("mean")
        res = dd["mask"].astype(float) - dd.groupby(keys, sort=False)["mask"].transform("mean")
        out[lab] = round(float((dd["yy"] * res).sum() / (res ** 2).sum()) * 100, 4)
    out["sp_reference"] = sp_reference()
    # 판정 밖 기술: 월말 구간(마지막에서 셋째까지) 전체를 마스크로
    return out


def report_main():
    df, info = build_panel()
    keep, dfi = keep_markets(df, info)
    f0 = panel_f(dfi)
    fs = boot_se(dfi, B, SEED)
    nulls = placebo(dfi, B_PERM, SEED2)
    se = float(np.std(fs, ddof=1))
    MDE = MDEK * se
    p_boot = float(np.mean(np.abs(fs - f0) >= abs(f0)))
    p_null = float(np.mean(np.abs(nulls) >= abs(f0)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs, [2.5, 97.5])
    halves, hv = {}, {}
    for tag, sub in [("h1", dfi[dfi["date"] < np.datetime64(HALF)]),
                     ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]:
        halves[tag] = round(panel_f(sub) * 100, 4)
        hv[tag] = dict(rows=len(sub), mask=int(sub["mask"].sum()))
    if f0 * 100 >= DSTAR * 100 and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "월말 시가 갭 있음"
    elif f0 * 100 <= -DSTAR * 100 and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대(월말 시가 갭 음)"
    elif abs(f0) * 100 < DSTAR * 100 and MDE * 100 <= DSTAR * 100:
        judge = "같다(없음)"
    else:
        judge = "판별 불가"
    _, per_m, det = main_f(dfi)
    out = dict(mode="main", f_pct=round(f0, 6), f_bp=round(f0 * 100, 4),
               SE_bp=round(se * 100, 4), MDE_bp=round(MDE * 100, 4), DSTAR_bp=round(DSTAR * 100, 4),
               p_boot=round(p_boot, 4), p_null=round(p_null, 4), p_main=round(p_main, 4),
               ci_bp=[round(float(lo) * 100, 4), round(float(hi) * 100, 4)],
               boot_median_bp=round(float(np.median(fs)) * 100, 4),
               placebo_median_bp=round(float(np.median(nulls)) * 100, 4),
               halves=halves, halves_n=hv, judge=judge, markets=keep, rows=len(dfi),
               mask=int(dfi["mask"].sum()), share=round(float(dfi["mask"].mean()), 6),
               mask_a=round(float(dfi.loc[dfi["mask"], "y"].mean()), 4),
               mask_b=round(float(dfi.loc[~dfi["mask"], "y"].mean()), 4),
               cells=len(det), cell_min=int(min(x["n"] for x in det)),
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
    f_toy = panel_f(df)
    X = pd.get_dummies(df["cell"]).values.astype(float)
    A = np.column_stack([df["mask"].values.astype(float), X])
    beta, *_ = np.linalg.lstsq(A, df["y"].values, rcond=None)
    res["a_hand_calc"] = dict(f=round(f_toy, 8), ols=round(float(beta[0]), 8),
                              ok=bool(abs(f_toy - beta[0]) < 1e-9))
    panel, info = build_panel()
    keep, dfi = keep_markets(panel, info)
    f1 = panel_f(dfi)
    d = dfi.copy()
    d["rm"] = d["y"] - d.groupby("cell")["y"].transform("mean")
    d["mm"] = d["mask"].astype(float) - d.groupby("cell")["mask"].transform("mean")
    f_ind = float((d["rm"] * d["mm"]).sum() / (d["mm"] * d["mm"]).sum())
    res["b_indep"] = dict(f=round(f1, 8), within=round(f_ind, 8),
                          ok=bool(abs(f1 - f_ind) < 1e-9))
    d3 = dfi.copy()
    d3.loc[d3["mask"], "y"] += 10.0
    f2 = panel_f(d3)
    res["c_inject"] = dict(base=round(f1, 6), inj=round(f2, 6), diff=round(f2 - f1, 6),
                           ok=bool(abs(f2 - f1 - 10.0) < 1e-9))
    r1 = boot_se(dfi, 50, SEED)
    r2 = boot_se(dfi, 50, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    bad = tot = 0
    for sym in keep:
        dd, yy, mm, gg = load_panel_market(sym, "last")
        m_ = ~np.isnan(yy)
        tot += int((mm & m_).sum())
        mon = dd.astype("datetime64[M]")
        for i in np.where(mm & m_)[0]:
            if i + 1 >= len(dd) or mon[i + 1] == mon[i]:
                bad += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, ok=bool(bad == 0))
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
    mo = pd.Series(dfi.loc[dfi["mask"].values.astype(bool), "date"]).dt.to_period("M")
    per = dfi.groupby("sym")["mask"].sum()
    res["k_months"] = dict(months=int(mo.nunique()), min_month_count=int(mo.value_counts().min()),
                           min_market_mask=int(per.min()),
                           ok=bool(mo.nunique() >= 500 and per.min() >= 100))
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
