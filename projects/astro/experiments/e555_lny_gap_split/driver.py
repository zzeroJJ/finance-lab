"""e555 — 음력설 연휴 직전 3거래일의 프리미엄은 시가 갭에 실리는가, 장중에 실리는가 (U29의 갭·장중 분해).

prereg.md §e555_lny_gap_split. 실행: python3 driver.py [power|main|selftest]

주 통계량(연속값 f 하나): f = f_I − f_G.
  다리 G(갭)   : yg = 100*ln(Open_t / Close_{t-1}) / gap_t   (%/일)
  다리 I(장중) : yi = 100*ln(Close_t / Open_t)                (%)
  각 다리는 시장×연도 고정효과 회귀 y = a_{m,y} + f*mask + e 의 f. f = (S_I − S_G)/W.
마스크(LNY_PRE3_t): t가 음력설 당일 또는 그 직전 3거래일 가운데 하나인 날
  (캘린더별 anchors = cny_dates.csv, i_a = searchsorted(그 시장 날짜, anchor), i_a−1·i_a−2·i_a−3).
  e352의 U29 정의와 같다.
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
CNY_CSV = D / "cny_dates.csv"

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
SEED = 555001
SEED2 = 555002
SEED3 = 555003
BSEL = 200
MDEK = 2.8
MIN_EVE, MIN_ROWS = 60, 2000
# δ* 는 검정력 점검(SE·MDE만, 점값 없음) 뒤 아래 값을 잠근다. prereg.md e555 §3.
DSTAR = 0.1000


def anchors():
    t = pd.read_csv(CNY_CSV)
    return np.array(t["cny"].values, dtype="datetime64[D]").astype("int64")


def lny_mask(d, anch):
    m = np.zeros(len(d), dtype=bool)
    dd = d.astype("int64")
    a = anch[(anch > dd[0]) & (anch <= dd[-1])]
    i = np.searchsorted(dd, a)
    for s in (1, 2, 3):
        j = i - s
        j = j[(j >= 0) & (j < len(d))]
        m[j] = True
    return m


def _series(df):
    d = df["Date"].values.astype("datetime64[D]")
    o = df["Open"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    pc = np.full(n, np.nan)
    pc[1:] = c[:-1]
    base = (o > 0) & (c > 0) & (gap >= 1) & (gap <= GAP_HI)
    yg = np.full(n, np.nan)
    yi = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        yg[:] = 100.0 * np.log(o / pc) / gap
        yi[:] = 100.0 * np.log(c / o)
    ok = base & (np.nan_to_num(pc) > 0)
    return d, gap, yg, yi, ok


def load_market(sym, anch):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "Open", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d, gap, yg, yi, ok = _series(df)
    mask = lny_mask(d, anch) & ok
    return d, yg, yi, ok, mask, gap


def load_sp(anch):
    df = pd.read_csv(SP, parse_dates=["date"])[["date", "open", "close"]]
    df = df.rename(columns={"date": "Date", "open": "Open", "close": "Close"})
    df = df.sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= "1970-01-05") & (df["Date"] <= "2026-12-11")]
    d, gap, yg, yi, ok = _series(df)
    mask = lny_mask(d, anch) & ok
    good = ~np.isnan(yg) & ~np.isnan(yi)
    out = pd.DataFrame(dict(date=d[good], sym="spx", yg=yg[good], yi=yi[good], mask=mask[good]))
    out["cell"] = pd.factorize(out["date"].values.astype("datetime64[Y]").astype(int) + 1970)[0]
    return out


def build_panel():
    anch = anchors()
    rows, info = [], []
    for i, sym in enumerate(SYMS):
        d, yg, yi, ok, mask, gap = load_market(sym, anch)
        keep = ok & ~np.isnan(yg) & ~np.isnan(yi)
        yr = d[keep].astype("datetime64[Y]").astype(int) + 1970 - 1970
        loc = pd.factorize(yr)[0]
        rows.append(pd.DataFrame(dict(date=d[keep], sym=sym, yg=yg[keep], yi=yi[keep],
                                      mask=mask[keep], cell=loc + i * 1000)))
        info.append(dict(sym=sym, rows=int(keep.sum()), eve=int((mask & keep).sum()),
                         start=str(d[0]), end=str(d[-1])))
    return pd.concat(rows, ignore_index=True), info


def cell_parts(yg, yi, mask, cell):
    n_c = np.bincount(cell).astype(float)
    k_c = np.bincount(cell, weights=mask.astype(float))
    sg_c = np.bincount(cell, weights=yg)
    si_c = np.bincount(cell, weights=yi)
    smg_c = np.bincount(cell, weights=yg * mask)
    smi_c = np.bincount(cell, weights=yi * mask)
    with np.errstate(divide="ignore", invalid="ignore"):
        ybg = sg_c / n_c
        ybi = si_c / n_c
        Sg = smg_c - k_c * ybg
        Si = smi_c - k_c * ybi
        w = k_c * (n_c - k_c) / n_c
    ok = (n_c > 0) & (k_c > 0) & (n_c - k_c > 0)
    return Sg[ok], Si[ok], w[ok]


def cells(df):
    return [(g["yg"].values, g["yi"].values, g["mask"].values.astype(bool), g["cell"].values.astype(int))
            for _, g in df.groupby("sym", sort=False)]


def f_all(parts):
    Sg = np.concatenate([a for a, _, _ in parts])
    Si = np.concatenate([b for _, b, _ in parts])
    w = np.concatenate([c for _, _, c in parts])
    W = w.sum()
    return float(Si.sum() / W - Sg.sum() / W), float(Si.sum() / W), float(Sg.sum() / W)


def main_f(df):
    parts = [cell_parts(a, b, m, c) for a, b, m, c in cells(df)]
    fd, fi, fg = f_all(parts)
    per_m = []
    for sym, g in df.groupby("sym", sort=False):
        mk = g["mask"].values.astype(bool)
        per_m.append(dict(sym=sym, n=len(g), eve=int(mk.sum()),
                          g=float(g.loc[mk, "yg"].mean() - g.loc[~mk, "yg"].mean()),
                          i=float(g.loc[mk, "yi"].mean() - g.loc[~mk, "yi"].mean())))
    cs = df.groupby("cell").size()
    det = dict(cells=int(len(cs)), cell_min=int(cs.min()))
    return fd, fi, fg, per_m, det


def boot(df, Bn, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    cl = cells(df)
    out = np.empty((Bn, 3))
    for b in range(Bn):
        parts = []
        for yg, yi, m, c in cl:
            n = len(yg)
            nb = int(np.ceil(n / block))
            starts = rng.integers(0, n, nb)
            idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
            parts.append(cell_parts(yg[idx], yi[idx], m[idx].astype(float), c[idx]))
        out[b] = f_all(parts)
    return out


def placebo(df, Bn, seed):
    rng = np.random.default_rng(seed)
    cl = cells(df)
    out = np.empty((Bn, 3))
    for b in range(Bn):
        parts = []
        for yg, yi, m, c in cl:
            n = len(yg)
            off = int(rng.integers(20, n - 20))
            parts.append(cell_parts(yg, yi, np.roll(m, off).astype(float), c))
        out[b] = f_all(parts)
    return out


def report_power():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    m = dfi["mask"].values.astype(bool)
    n, eve = len(dfi), int(m.sum())
    d = (dfi["yi"] - dfi["yg"]).values
    se_iid = float(np.sqrt(np.var(d[m], ddof=1) / eve + np.var(d[~m], ddof=1) / (n - eve)))
    fs = boot(dfi, BSEL, SEED)
    se_b = float(np.std(fs[:, 0], ddof=1))
    return dict(mode="power", markets_in=keep,
                markets_out=[s["sym"] for s in info if s["sym"] not in keep],
                rows=n, eve=eve, share=round(eve / n, 6),
                SD_g=round(float(np.std(dfi["yg"].values, ddof=1)), 4),
                SD_i=round(float(np.std(dfi["yi"].values, ddof=1)), 4),
                SD_diff=round(float(np.std(d, ddof=1)), 4),
                SE_diff_iid=round(se_iid, 4), SE_diff_boot=round(se_b, 4),
                SE_g_boot=round(float(np.std(fs[:, 2], ddof=1)), 4),
                SE_i_boot=round(float(np.std(fs[:, 1], ddof=1)), 4),
                MDE=round(MDEK * se_b, 4), DSTAR=DSTAR, per_market=info)


def sens(df, fd):
    out = {"main": round(fd, 4)}
    for nm, sset in [("asia", ASIA), ("europe", EUROPE)]:
        out[nm] = round(main_f(df[df["sym"].isin(sset)])[0], 4)
    out["y2000_up"] = round(main_f(df[df["date"] >= np.datetime64("2000-01-01")])[0], 4)
    out["y2010_up"] = round(main_f(df[df["date"] >= np.datetime64("2010-01-01")])[0], 4)
    md = ((df["date"].dt.month == 12) & (df["date"].dt.day >= 20)) | \
         ((df["date"].dt.month == 1) & (df["date"].dt.day <= 3))
    out["no_yearend"] = round(main_f(df[~md.values])[0], 4)
    out["sessions_only_gap1"] = round(main_f(df[df["date"].dt.dayofweek <= 3])[0], 4)
    ewm = df.groupby("sym", sort=False).apply(
        lambda g: (g.loc[g["mask"], "yi"].mean() - g.loc[g["mask"], "yg"].mean())
        - (g.loc[~g["mask"], "yi"].mean() - g.loc[~g["mask"], "yg"].mean()))
    out["equal_weight"] = round(float(ewm.mean()), 4)
    out["per_market_diff"] = {k: round(float(v), 3) for k, v in ewm.items()}
    try:
        dfsp = load_sp(anchors())
        out["spx_ref"] = round(main_f(dfsp)[0], 4)
        out["spx_pre1998"] = round(main_f(dfsp[dfsp["date"] < np.datetime64("1998-01-01")])[0], 4)
        out["spx_post1998"] = round(main_f(dfsp[dfsp["date"] >= np.datetime64("1998-01-01")])[0], 4)
    except Exception as exc:  # pragma: no cover
        out["spx_ref"] = f"err:{exc}"
    return out


def report_main():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    fd, fi, fg, per_m, det = main_f(dfi)
    fs = boot(dfi, B, SEED)
    se = float(np.std(fs[:, 0], ddof=1))
    p_boot = float(np.mean(np.abs(fs[:, 0] - fd) >= abs(fd)))
    nulls = placebo(dfi, B_PERM, SEED2)
    p_null = float(np.mean(np.abs(nulls[:, 0]) >= abs(fd)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs[:, 0], [2.5, 97.5])
    se_leg = {nm: round(float(np.std(fs[:, k], ddof=1)), 4) for nm, k in [("gap", 2), ("intra", 1)]}
    halves, hv = {}, {}
    for tag, sub in [("h1", dfi[dfi["date"] < np.datetime64(HALF)]),
                     ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]:
        a, b, _ = main_f(sub)[:3]
        halves[tag] = dict(diff=round(a, 4), gap=round(b, 4))
        hv[tag] = dict(rows=len(sub), eve=int(sub["mask"].sum()))
    mde = MDEK * se
    if fd >= DSTAR and p_main < .05 and halves["h1"]["diff"] > 0 and halves["h2"]["diff"] > 0:
        judge = "있음(장중 우위)"
    elif abs(fd) < DSTAR and mde <= DSTAR:
        judge = "없음(고른 분배)"
    elif fd <= -DSTAR and p_main < .05 and halves["h1"]["diff"] < 0 and halves["h2"]["diff"] < 0:
        judge = "반대(갭 우위)"
    else:
        judge = "판별 불가"
    out = dict(mode="main", DSTAR=DSTAR, f_diff=round(fd, 6), f_intra=round(fi, 6), f_gap=round(fg, 6),
               f_sum=round(fi + fg, 6), SE=round(se, 6), MDE=round(mde, 6),
               SE_legs=se_leg, p_boot=round(p_boot, 4), p_null=round(p_null, 4),
               p_main=round(p_main, 4), ci=[round(float(lo), 4), round(float(hi), 4)],
               boot_median=round(float(np.median(fs[:, 0])), 6),
               placebo_median=round(float(np.median(nulls[:, 0])), 6),
               halves=halves, halves_n=hv, judge=judge,
               markets=keep, rows=len(dfi), eve=int(dfi["mask"].sum()),
               share=round(float(dfi["mask"].mean()), 6),
               cells=det,
               mask_means=dict(g_in=round(float(dfi.loc[dfi["mask"], "yg"].mean()), 4),
                               g_out=round(float(dfi.loc[~dfi["mask"], "yg"].mean()), 4),
                               i_in=round(float(dfi.loc[dfi["mask"], "yi"].mean()), 4),
                               i_out=round(float(dfi.loc[~dfi["mask"], "yi"].mean()), 4)),
               per_market={p["sym"]: dict(n=p["n"], eve=p["eve"], g=round(p["g"], 3),
                                          i=round(p["i"], 3), d=round(p["i"] - p["g"], 3))
                           for p in per_m})
    out["sens"] = sens(dfi, fd)
    return out


def selftest():
    res = {}
    df = pd.DataFrame(dict(sym=["a"] * 8 + ["b"] * 6,
                           cell=[1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4],
                           yg=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 0.75, 1.25, 1.75, 0.5, 4.5, 5.0],
                           yi=[0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 0.75, 1.25, 1.75, 0.5, 4.5, 5.0],
                           mask=[True, False, False, False, False, True, False, False,
                                 False, True, False, False, True, False]))
    fd_toy = main_f(df)[0]
    X = pd.get_dummies(df["cell"]).values.astype(float)
    A = np.column_stack([df["mask"].values.astype(float), X])
    beta, *_ = np.linalg.lstsq(A, (df["yi"] - df["yg"]).values, rcond=None)
    res["a_hand_calc"] = dict(f=round(fd_toy, 10), ols=round(float(beta[0]), 10),
                              ok=bool(abs(fd_toy - beta[0]) < 1e-9))
    dfi, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = dfi[dfi["sym"].isin(keep)].reset_index(drop=True)
    fd = main_f(dfi)[0]
    d = dfi.copy()
    d["diff"] = d["yi"] - d["yg"]
    d["rm"] = d["diff"] - d.groupby("cell")["diff"].transform("mean")
    d["mm"] = d["mask"].astype(float) - d.groupby("cell")["mask"].transform("mean")
    f_ind = float((d["rm"] * d["mm"]).sum() / (d["mm"] * d["mm"]).sum())
    res["b_indep"] = dict(f=round(fd, 8), within=round(f_ind, 8), ok=bool(abs(fd - f_ind) < 1e-6))
    d3 = dfi.copy()
    d3.loc[d3["mask"], "yi"] += 10.0
    f2 = main_f(d3)[0]
    res["c_inject"] = dict(base=round(fd, 6), inj=round(f2, 6), diff=round(f2 - fd, 6),
                           ok=bool(abs(f2 - fd - 10.0) < 1e-6))
    r1 = boot(dfi, 30, SEED)
    r2 = boot(dfi, 30, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    anch = anchors()
    bad = tot = anchor_day = 0
    for sym in keep:
        d_, yg_, yi_, ok_, mk, gap = load_market(sym, anch)
        tot += int(mk.sum())
        dd = d_.astype("int64")
        for i in np.where(mk)[0]:
            i_a = np.searchsorted(dd, anch)
            off = i_a - i
            if not np.any(np.isin(off, [1, 2, 3])):
                bad += 1
            if d_[i] in set(anch.tolist()):
                anchor_day += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, mask_on_anchor_day=anchor_day,
                              ok=bool(bad == 0))
    sh = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(sh, 4), ok=bool(0.01 <= sh <= 0.02))
    nl = placebo(dfi, 150, SEED3)
    res["g_placebo"] = dict(median=round(float(np.median(nl[:, 0])), 6),
                            SD=round(float(np.std(nl[:, 0], ddof=1)), 6),
                            ok=bool(abs(np.median(nl[:, 0])) <= max(0.2 * abs(fd), 0.05)))
    cs = dfi.groupby("cell").size()
    res["h_cells"] = dict(cells=int(len(cs)), min=int(cs.min()), median=int(cs.median()),
                          ok=bool(cs.min() >= 20))
    h1 = dfi[dfi["date"] < np.datetime64(HALF)]
    h2 = dfi[dfi["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(n1=len(h1), n2=len(h2), total=len(dfi),
                           ok=bool(len(h1) + len(h2) == len(dfi)))
    res["j_y"] = dict(nan=int(dfi[["yg", "yi"]].isna().sum().sum()),
                      ok=bool(dfi[["yg", "yi"]].isna().sum().sum() == 0))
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
