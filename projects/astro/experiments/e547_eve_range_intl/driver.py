"""e547 — 휴장 전일의 일중 고저 범위가 그 밖의 날보다 좁은가 (U01 휴장 전일 계열의 변동성 축).

prereg.md §e547_eve_range_intl. 실행: python driver.py [power|main|selftest]

주 통계량 f = 시장×연도 고정효과 회귀 y = a_{m,y} + f*mask + e 의 f, y = 100*ln(High/Low).
mask(eve)_t = 1 <=> gap_{t+1} in {2} ∪ [4,10]  (t 다음 관측까지의 간격이 2일 또는 4~10일).

주 통계량 f = 시장×연도 고정효과 회귀 y = a_{m,y} + f*mask + e 의 f, y = 100*ln(High/Low).
power 모드는 SD·SE·MDE·행 수만 출력한다(주 통계량 점값 없음).
"""
import sys
import json
import hashlib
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
SEED, SEED2, SEED3 = 547001, 547002, 547003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e547 §3.
DSTAR = 5.00


def load_panel_market(sym):
    df = pd.read_csv(RAW / f"{sym}.csv", parse_dates=["Date"])[["Date", "High", "Low", "Close"]]
    df = df.dropna(subset=["Date"]).sort_values("Date").drop_duplicates("Date")
    df = df[(df["Date"] >= START) & (df["Date"] <= END)]
    d = df["Date"].values.astype("datetime64[D]")
    h = df["High"].values.astype(float)
    lo = df["Low"].values.astype(float)
    c = df["Close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    ok = (h > lo) & (lo > 0) & (c > 0) & (gap <= GAP_HI)
    y = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(h / lo)
    y[~ok] = np.nan
    eve = np.zeros(n, bool)
    eve[:-1] = ((gap[1:] >= GAP_LO) & (gap[1:] <= GAP_HI)) | (gap[1:] == 2)
    return d, y, eve, gap


def load_sp():
    df = pd.read_csv(SP, parse_dates=["date"])[["date", "high", "low", "close"]]
    df = df.sort_values("date").drop_duplicates("date")
    df = df[(df["date"] >= "1970-01-05") & (df["date"] <= "2026-12-11")]
    d = df["date"].values.astype("datetime64[D]")
    h = df["high"].values.astype(float)
    lo = df["low"].values.astype(float)
    c = df["close"].values.astype(float)
    n = len(d)
    gap = np.full(n, 9999, dtype=int)
    gap[1:] = np.diff(d).astype(int)
    ok = (h > lo) & (lo > 0) & (c > 0) & (gap <= GAP_HI)
    y = np.full(n, np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        y[:] = 100.0 * np.log(h / lo)
    y[~ok] = np.nan
    eve = np.zeros(n, bool)
    eve[:-1] = ((gap[1:] >= GAP_LO) & (gap[1:] <= GAP_HI)) | (gap[1:] == 2)
    return d, y, eve


def year_code(d, sym_i):
    yr = (d.astype("datetime64[Y]").astype(int) + 1970)
    return (yr - 1970) * 100 + sym_i


def build_panel(syms=None, weekday_only=False, monday_only=False):
    syms = SYMS if syms is None else syms
    rows, info = [], []
    for i, sym in enumerate(syms):
        d, y, eve, gap = load_panel_market(sym)
        mask = eve
        if weekday_only:
            mask = np.zeros(len(d), bool)
            mask[:-1] = (gap[1:] >= GAP_LO) & (gap[1:] <= GAP_HI)
        elif monday_only:
            mask = np.zeros(len(d), bool)
            mask[:-1] = (gap[1:] == 2)
        m = ~np.isnan(y)
        yr = d[m].astype("datetime64[Y]").astype(int) + 1970 - 1970
        loc = pd.factorize(yr)[0]
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=y[m], mask=mask[m],
                                      cell=loc + i * 1000)))
        info.append(dict(sym=sym, rows=int(m.sum()), eve=int((mask & m).sum()),
                         start=str(d[0]), end=str(d[-1]), gap_bad=int((~ok_gap(d, gap)).sum())))
    df = pd.concat(rows, ignore_index=True)
    return df, info


def ok_gap(d, gap):
    return gap <= GAP_HI


def cell_parts(y, mask, cell):
    """셀별 S_c = sum_{mask in c}(y - ybar_c) 와 w_c = n_c p_c (1-p_c) 를 돌려준다.

    f = sum_c S_c / sum_c w_c 는 셀 고정효과 회귀의 계수와 같다(FWL).
    """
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
        per_m.append(dict(sym=sym, n=len(g), eve=int(g["mask"].sum()),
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
    df2, _ = build_panel(weekday_only=True)
    keep = list(df["sym"].unique())
    out["weekday_only"] = round(main_f(df2[df2["sym"].isin(keep)])[0], 4)
    df3, _ = build_panel(monday_only=True)
    out["monday_only"] = round(main_f(df3[df3["sym"].isin(keep)])[0], 4)
    for nm, sset in [("asia", ASIA), ("europe", EUROPE)]:
        out[nm] = round(main_f(df[df["sym"].isin(sset)])[0], 4)
    out["y2000_up"] = round(main_f(df[df["date"] >= np.datetime64("2000-01-01")])[0], 4)
    out["y2010_up"] = round(main_f(df[df["date"] >= np.datetime64("2010-01-01")])[0], 4)
    _, per_m, det = main_f(df)
    out["equal_weight"] = round(float(np.mean([p["a"] - p["b"] for p in per_m])), 4)
    out["per_market_f"] = {p["sym"]: round(p["a"] - p["b"], 3) for p in per_m}
    # 연도 SD로 나눈 y
    d = df.copy()
    d["yr"] = d["date"].values.astype("datetime64[Y]").astype(int) + 1970
    sd = d.groupby("yr")["y"].transform("std")
    d["y"] = d["y"] / sd
    out["year_sd_norm"] = round(main_f(d)[0], 4)
    # 연말연시(12/20~1/3) 제외
    md = ((d["date"].dt.month == 12) & (d["date"].dt.day >= 20)) | \
         ((d["date"].dt.month == 1) & (d["date"].dt.day <= 3))
    out["no_yearend"] = round(main_f(df[~md.values])[0], 4)
    # S&P 참조 (판정 밖)
    try:
        d_, y_, m_ = load_sp()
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
    if f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "좁다(있음)"
    elif abs(f0) < DSTAR and MDEK * se <= DSTAR:
        judge = "같다(없음)"
    elif f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "넓다(반대)"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f=round(f0, 6), SE=round(se, 6), MDE=round(MDEK * se, 6), DSTAR=DSTAR,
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
    # (a) 손계산: 2시장 x 2년 장난감, 셀 더미 OLS 와 대조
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
    # (b) 독립 재계산: pandas 셀 평균으로 y와 mask를 따로 이중 변환한 뒤 한 변수 회귀
    f1 = main_f(dfi)[0]
    d = dfi.copy()
    d["rm"] = d["y"] - d.groupby("cell")["y"].transform("mean")
    d["mm"] = d["mask"].astype(float) - d.groupby("cell")["mask"].transform("mean")
    f_ind = float((d["rm"] * d["mm"]).sum() / (d["mm"] * d["mm"]).sum())
    res["b_indep"] = dict(f=round(f1, 8), within=round(f_ind, 8),
                          ok=bool(abs(f1 - f_ind) < 1e-9))
    # (c) 주입: mask일에 +10
    d3 = dfi.copy()
    d3.loc[d3["mask"], "y"] += 10.0
    f2 = main_f(d3)[0]
    res["c_inject"] = dict(base=round(f1, 6), inj=round(f2, 6), diff=round(f2 - f1, 6),
                           ok=bool(abs(f2 - f1 - 10.0) < 1e-9))
    # (d) 결정성
    r1 = boot_se(dfi, 50, SEED)
    r2 = boot_se(dfi, 50, SEED)
    res["d_determinism"] = dict(ok=bool(np.array_equal(r1, r2)))
    # (e) 마스크 구조
    bad = tot = adj = 0
    for sym in keep:
        d_, y_, eve, gap = load_panel_market(sym)
        m_ = ~np.isnan(y_)
        tot += int((eve & m_).sum())
        for i in np.where(eve & m_)[0]:
            g = gap[i + 1] if i + 1 < len(gap) else 9999
            if not (g == 2 or (GAP_LO <= g <= GAP_HI)):
                bad += 1
            if i + 1 < len(eve) and eve[i + 1]:
                adj += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, adjacent=adj, ok=bool(bad == 0))
    # (f) 마스크 비중
    sh = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(sh, 4), ok=bool(0.02 <= sh <= 0.08))
    # (g) 위약 중앙값
    nl = placebo(dfi, 200, SEED3)
    res["g_placebo"] = dict(median=round(float(np.median(nl)), 6), SD=round(float(np.std(nl, ddof=1)), 6),
                            ok=bool(abs(np.median(nl)) <= max(0.2 * abs(f1), 0.05)))
    # (h) 셀 크기
    cs = dfi.groupby("cell").size()
    res["h_cells"] = dict(cells=int(len(cs)), min=int(cs.min()), median=int(cs.median()),
                          ok=bool(cs.min() >= 20))
    # (i) 반쪽 합
    h1 = dfi[dfi["date"] < np.datetime64(HALF)]
    h2 = dfi[dfi["date"] >= np.datetime64(HALF)]
    res["i_halves"] = dict(n1=len(h1), n2=len(h2), total=len(dfi),
                           ok=bool(len(h1) + len(h2) == len(dfi)))
    # (j) y 결측·비양수 없음, 극단값
    res["j_y"] = dict(nan=int(dfi["y"].isna().sum()), neg=int((dfi["y"] <= 0).sum()),
                      p999=round(float(dfi["y"].quantile(.999)), 3),
                      ok=bool(dfi["y"].isna().sum() == 0 and (dfi["y"] <= 0).sum() == 0))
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
