"""e544 — 휴장 직후 첫 세션의 시가 갭이 그 밖의 날보다 큰가 (U03 네 번째 축: 수익·거래량·범위에 이어 갭).

prereg.md §e544_open_gap_intl. 실행: python driver.py [power|main|selftest]

주 통계량 f = 시장×연도 고정효과 회귀 y = a_{m,y} + f*mask + e 의 f,
y = 100*ln(Open_t / Close_{t-1}) / gap_t (달력일당 bp).
power 모드는 SD·SE·MDE·행 수만 출력한다(주 통계량 점값 없음).

마스크 정렬 주의: mask_t 는 t-1과 t 사이 간격(gap[i])으로 정한다.
e543 은 이 정렬이 한 칸 밀려 있었고(results §5), 여기서는 바로잡는다.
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
GAP_LO, GAP_HI = 4, 10
BLOCK = 21
B = 2000
B_PERM = 2000
SEED, SEED2, SEED3 = 544001, 544002, 544003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e544 §3.
DSTAR = 3.00


def mask_from_gap(gap):
    return ((gap >= GAP_LO) & (gap <= GAP_HI)) | (gap == 2)


def load_market(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    o = df["Open"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    y = np.full(n, np.nan)
    prev_c = np.full(n, np.nan)
    prev_c[1:] = c[:-1]
    ok = (o > 0) & (np.nan_to_num(prev_c) > 0) & (gap >= 1) & (gap <= GAP_HI)
    ok[0] = False
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(o / prev_c) / gap
    y[~ok] = np.nan
    mask = mask_from_gap(gap)
    mask[~ok] = False
    return d, y, mask, gap


def load_sp():
    df = pd.read_csv(SP, parse_dates=["date"])[["date", "open", "close"]]
    df = df.sort_values("date").drop_duplicates("date")
    df = df[(df["date"] >= "1970-01-05") & (df["date"] <= "2026-12-11")]
    d = df["date"].values.astype("datetime64[D]")
    o = df["open"].values.astype(float)
    c = df["close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    prev_c = np.full(n, np.nan)
    prev_c[1:] = c[:-1]
    y = np.full(n, np.nan)
    ok = (o > 0) & (np.nan_to_num(prev_c) > 0) & (gap >= 1) & (gap <= GAP_HI)
    ok[0] = False
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(o / prev_c) / gap
    y[~ok] = np.nan
    m = mask_from_gap(gap)
    m[~ok] = False
    return d, y, m, gap


def build_panel(gap_only=False):
    rows, info = [], []
    for i, sym in enumerate(SYMS):
        d, y, mask, gap = load_market(sym)
        if gap_only:
            mask = (gap >= GAP_LO) & (gap <= GAP_HI)
        keep = ~np.isnan(y)
        yr = d[keep].astype("datetime64[Y]").astype(int) + 1970 - 1970
        loc = pd.factorize(yr)[0]
        rows.append(pd.DataFrame(dict(date=d[keep], sym=sym, y=y[keep], mask=mask[keep],
                                      cell=loc + i * 1000)))
        info.append(dict(sym=sym, rows=int(keep.sum()), eve=int((mask & keep).sum()),
                         start=str(d[0]), end=str(d[-1])))
    return pd.concat(rows, ignore_index=True), info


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


def main_f(df):
    parts = [cell_parts(y, m, c) for y, m, c in cells(df)]
    per_m = []
    for sym, g in df.groupby("sym", sort=False):
        per_m.append(dict(sym=sym, n=len(g), eve=int(g["mask"].sum()),
                          a=float(g.loc[g["mask"], "y"].mean() - g["y"].mean()),
                          b=float(g.loc[~g["mask"], "y"].mean() - g["y"].mean())))
    det = []
    for sym, g in df.groupby("sym", sort=False):
        for c, gg in g.groupby("cell", sort=False):
            m = gg["mask"].values.astype(bool)
            yv = gg["y"].values
            k = int(m.sum())
            if k == 0 or k == len(yv):
                det.append(dict(sym=sym, cell=int(c), n=len(yv), k=k))
            else:
                det.append(dict(sym=sym, cell=int(c), n=len(yv), k=k,
                                a=float((yv[m] - yv.mean()).mean()),
                                b=float((yv[~m] - yv.mean()).mean())))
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
            parts.append(cell_parts(y, np.roll(m, off).astype(float), c))
        nulls[b] = f_from(parts)
    return nulls


def report_power():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    y = dfi["y"].values
    m = dfi["mask"].values.astype(bool)
    n, eve = len(dfi), int(m.sum())
    se_iid = float(np.sqrt(np.var(y[m], ddof=1) / eve + np.var(y[~m], ddof=1) / (n - eve)))
    fs = boot_se(dfi, 500, SEED)
    se_b = float(np.std(fs, ddof=1))
    return dict(mode="power", markets_in=keep,
                markets_out=[s["sym"] for s in info if s["sym"] not in keep],
                rows=n, eve=eve, share=round(eve / n, 6),
                SD_y=round(float(np.std(y, ddof=1)), 4),
                SD_mask=round(float(np.std(y[m], ddof=1)), 4),
                SD_rest=round(float(np.std(y[~m], ddof=1)), 4),
                SE_iid=round(se_iid, 4), SE_boot500=round(se_b, 4),
                MDE=round(MDEK * se_b, 4), DSTAR=DSTAR, per_market=info)


def sens(df, f0):
    out = {"main": round(f0, 4)}
    df2, _ = build_panel(gap_only=True)
    keep = list(df["sym"].unique())
    out["gap_only"] = round(main_f(df2[df2["sym"].isin(keep)])[0], 4)
    for nm, sset in [("asia", ASIA), ("europe", EUROPE)]:
        out[nm] = round(main_f(df[df["sym"].isin(sset)])[0], 4)
    out["y2000_up"] = round(main_f(df[df["date"] >= np.datetime64("2000-01-01")])[0], 4)
    out["y2010_up"] = round(main_f(df[df["date"] >= np.datetime64("2010-01-01")])[0], 4)
    _, per_m, _ = main_f(df)
    out["equal_weight"] = round(float(np.mean([p["a"] - p["b"] for p in per_m])), 4)
    out["per_market_f"] = {p["sym"]: round(p["a"] - p["b"], 3) for p in per_m}
    md = ((df["date"].dt.month == 12) & (df["date"].dt.day >= 20)) | \
         ((df["date"].dt.month == 1) & (df["date"].dt.day <= 3))
    out["no_yearend"] = round(main_f(df[~md.values])[0], 4)
    # 장중(시가→종가) 대조: 같은 세션의 나머지 부분
    intra = []
    for i, sym in enumerate(SYMS):
        if sym not in keep:
            continue
        dfm = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
        dfm = dfm.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
        dfm = dfm[(dfm["Date"] >= START) & (dfm["Date"] <= END)]
        d = dfm["Date"].values.astype("datetime64[D]")
        o = dfm["Open"].values.astype(float)
        c = dfm["Close"].values.astype(float)
        n = len(d)
        gp = np.full(n, 9999, dtype=int)
        gp[1:] = np.diff(d).astype(int)
        ok = (o > 0) & (c > 0) & (gp >= 1) & (gp <= GAP_HI)
        y = np.full(n, np.nan)
        with np.errstate(divide="ignore", invalid="ignore"):
            y[:] = 100.0 * np.log(c / o)
        y[~ok] = np.nan
        mk = mask_from_gap(gp)
        mk[~ok] = False
        ff = ~np.isnan(y)
        yr = d[ff].astype("datetime64[Y]").astype(int) + 1970 - 1970
        intra.append(pd.DataFrame(dict(date=d[ff], sym=sym, y=y[ff], mask=mk[ff],
                                       cell=pd.factorize(yr)[0] + i * 1000)))
    out["intraday"] = round(main_f(pd.concat(intra, ignore_index=True))[0], 4)
    try:
        d_, y_, m_, g_ = load_sp()
        good = ~np.isnan(y_)
        dfsp = pd.DataFrame(dict(date=d_[good], sym="spx", y=y_[good], mask=m_[good]))
        dfsp["cell"] = pd.factorize(dfsp["date"].values.astype("datetime64[Y]").astype(int) + 1970)[0]
        out["spx_ref"] = round(main_f(dfsp)[0], 4)
        out["spx_pre1998"] = round(main_f(dfsp[dfsp["date"] < np.datetime64("1998-01-01")])[0], 4)
        out["spx_post1998"] = round(main_f(dfsp[dfsp["date"] >= np.datetime64("1998-01-01")])[0], 4)
    except Exception as e:  # pragma: no cover
        out["spx_ref"] = f"err:{e}"
    return out


def report_main():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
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
        halves[tag] = round(float(main_f(sub)[0]), 4)
        hv[tag] = dict(rows=len(sub), eve=int(sub["mask"].sum()))
    mde = MDEK * se
    if f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "있음"
    elif abs(f0) < DSTAR and mde <= DSTAR:
        judge = "없음"
    elif f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f=round(f0, 6), SE=round(se, 6), MDE=round(mde, 6), DSTAR=DSTAR,
               p_boot=round(p_boot, 4), p_null=round(p_null, 4), p_main=round(p_main, 4),
               ci=[round(float(lo), 4), round(float(hi), 4)],
               boot_median=round(float(np.median(fs)), 6),
               placebo_median=round(float(np.median(nulls)), 6),
               halves=halves, halves_n=hv, judge=judge,
               markets=keep, rows=len(dfi), eve=int(dfi["mask"].sum()),
               share=round(float(dfi["mask"].mean()), 6),
               mask_a=round(float(dfi.loc[dfi["mask"], "y"].mean()), 4),
               mask_b=round(float(dfi.loc[~dfi["mask"], "y"].mean()), 4),
               cells=len(det), cell_min=min(d["n"] for d in det),
               per_market={p["sym"]: dict(n=p["n"], eve=p["eve"], a=round(p["a"], 3),
                                          b=round(p["b"], 3), d=round(p["a"] - p["b"], 3))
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
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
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
    # (e) 마스크 정렬: 각 마스크일의 직전 간격이 2 또는 4~10이고, 다음 관측일은 마스크가 아니다
    bad = tot = nxt = 0
    for sym in keep:
        d_, y_, mk, gap = load_market(sym)
        ok_ = ~np.isnan(y_)
        tot += int((mk & ok_).sum())
        for i in np.where(mk & ok_)[0]:
            g = gap[i]
            if not (g == 2 or (GAP_LO <= g <= GAP_HI)):
                bad += 1
        # 마스크 직후 관측은 간격이 1~3이어야 한다(같은 휴장을 두 번 세지 않음)
        idx = np.where(mk & ok_)[0]
        for i in idx[:-1]:
            if gap[i + 1] >= GAP_LO:
                nxt += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, double_count=nxt,
                              ok=bool(bad == 0 and nxt == 0))
    sh = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(sh, 4), ok=bool(0.02 <= sh <= 0.08))
    nl = placebo(dfi, 200, SEED3)
    res["g_placebo"] = dict(median=round(float(np.median(nl)), 6), SD=round(float(np.std(nl, ddof=1)), 6),
                            ok=bool(abs(np.median(nl)) <= max(0.2 * abs(f1), 0.05)))
    cs = dfi.groupby("cell").size()
    res["h_cells"] = dict(cells=int(len(cs)), min=int(cs.min()), median=int(cs.median()),
                          ok=bool(cs.min() >= 11))
    h1 = dfi[dfi["date"] < np.datetime64(HALF)]
    h2 = dfi[dfi["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(n1=len(h1), n2=len(h2), total=len(dfi),
                           ok=bool(len(h1) + len(h2) == len(dfi)))
    res["j_y"] = dict(nan=int(dfi["y"].isna().sum()),
                      absmax=round(float(dfi["y"].abs().max()), 3),
                      ok=bool(dfi["y"].isna().sum() == 0))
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
