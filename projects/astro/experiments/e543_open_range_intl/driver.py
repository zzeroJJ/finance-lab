"""e543 — 휴장 직후 첫 세션의 일중 고저 범위가 그 밖의 날보다 넓은가 (U03 계열의 세 번째 축: 수익·거래량에 이어 변동성).

prereg.md §e543_open_range_intl. 실행: python driver.py [power|main|selftest]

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
SEED, SEED2, SEED3 = 543001, 543002, 543003
MDEK = 2.8
MIN_EVE, MIN_ROWS = 100, 2000
# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e543 §3.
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
    opn = np.zeros(n, bool)
    opn[1:] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    return d, y, opn, gap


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
    opn = np.zeros(n, bool)
    opn[1:] = ((gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)) | (gap[:-1] == 2)
    return d, y, opn


def year_code(d, sym_i):
    yr = (d.astype("datetime64[Y]").astype(int) + 1970)
    return (yr - 1970) * 100 + sym_i


def build_panel(syms=None, gap_only=False):
    syms = SYMS if syms is None else syms
    rows, info = [], []
    for i, sym in enumerate(syms):
        d, y, opn, gap = load_panel_market(sym)
        mask = opn
        if gap_only:
            mask = np.zeros(len(d), bool)
            mask[1:] = (gap[:-1] >= GAP_LO) & (gap[:-1] <= GAP_HI)
        m = ~np.isnan(y)
        rows.append(pd.DataFrame(dict(date=d[m], sym=sym, y=y[m], mask=mask[m],
                                      cell=year_code(d[m], i))))
        info.append(dict(sym=sym, rows=int(m.sum()), eve=int((mask & m).sum()),
                         start=str(d[0]), end=str(d[-1]), gap_bad=int((~ok_gap(d, gap)).sum())))
    df = pd.concat(rows, ignore_index=True)
    df["cell"] = pd.factorize(df["cell"])[0]        # 셀 번호를 촘촘하게
    return df, info


def ok_gap(d, gap):
    return gap <= GAP_HI


def market_stat(y, mask, cell):
    cnt = np.bincount(cell).astype(float)
    ssum = np.bincount(cell, weights=y)
    cm = ssum / cnt
    r = y - cm[cell]
    n = len(y)
    p = mask.mean()
    a = r[mask].mean()
    b = r[~mask].mean() if (~mask).any() else np.nan
    return dict(n=n, p=p, a=a, b=b, w=n * p * (1 - p))


def f_stat(stats):
    w = np.array([s["w"] for s in stats])
    dv = np.array([s["a"] - s["b"] for s in stats])
    return float(np.sum(w * dv) / np.sum(w))


def cells(df):
    return [(g["y"].values, g["mask"].values.astype(bool), g["cell"].values.astype(int))
            for _, g in df.groupby("sym", sort=False)]


def main_f(df):
    st = [market_stat(y, m, c) for y, m, c in cells(df)]
    return f_stat(st), st


def boot_se(df, Bn, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    cl = cells(df)
    fs = np.empty(Bn)
    for b in range(Bn):
        st = []
        for y, m, c in cl:
            n = len(y)
            nb = int(np.ceil(n / block))
            starts = rng.integers(0, n, nb)
            idx = np.concatenate([(np.arange(s, s + block) % n) for s in starts])[:n]
            yy, mm, cc = y[idx], m[idx], c[idx]
            with np.errstate(divide="ignore", invalid="ignore"):
                cnt = np.bincount(cc).astype(float)
                cm = np.bincount(cc, weights=yy) / cnt
            r = yy - cm[cc]
            p = mm.mean()
            st.append(dict(n=n, p=p, a=r[mm].mean(),
                           b=r[~mm].mean() if (~mm).any() else np.nan, w=n * p * (1 - p)))
        fs[b] = f_stat(st)
    return fs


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
    for nm, s in [("asia", ASIA), ("europe", EUROPE)]:
        out[nm] = round(main_f(df[df["sym"].isin(s)])[0], 4)
    out["y2000_up"] = round(main_f(df[df["date"] >= np.datetime64("2000-01-01")])[0], 4)
    out["y2010_up"] = round(main_f(df[df["date"] >= np.datetime64("2010-01-01")])[0], 4)
    st = [market_stat(y, m, c) for y, m, c in cells(df)]
    out["equal_weight"] = round(float(np.mean([s["a"] - s["b"] for s in st])), 4)
    out["per_market_f"] = {s: round(v, 3) for s, v in
                           zip(df["sym"].unique(), [s["a"] - s["b"] for s in st])}
    # 표준화 검사: 연도별 SD로 나눈 y
    d = df.copy()
    yr = d["date"].values.astype("datetime64[Y]").astype(int) + 1970
    d["yr"] = yr
    sd = d.groupby("yr")["y"].transform("std")
    d["y"] = d["y"] / sd
    out["year_sd_norm"] = round(main_f(d)[0], 4)
    # 거래량 0 행 제외는 y 정의상 무관. 마스크일 중 연초 제외
    d2 = df[~(((df["date"].values >= np.datetime64("2026-12-20"))) | (df["date"].values < np.datetime64("2026-01-03")))]
    out["no_yearend"] = round(main_f(d2)[0], 4) if len(d2) else None
    # S&P 참조 (판정 밖)
    try:
        d_, y_, m_ = load_sp()
        good = ~np.isnan(y_)
        dfsp = pd.DataFrame(dict(date=d_[good], sym="spx", y=y_[good], mask=m_[good],
                                 cell=year_code(d_[good], 99)))
        out["spx_ref"] = round(main_f(dfsp)[0], 4)
        sp_pre = dfsp[dfsp["date"] < np.datetime64("1998-01-01")]
        sp_post = dfsp[dfsp["date"] >= np.datetime64("1998-01-01")]
        out["spx_pre1998"] = round(main_f(sp_pre)[0], 4)
        out["spx_post1998"] = round(main_f(sp_post)[0], 4)
    except Exception as e:  # pragma: no cover
        out["spx_ref"] = f"err:{e}"
    return out


def report_main():
    df, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = df[df["sym"].isin(keep)].reset_index(drop=True)
    f0, st = main_f(dfi)
    fs = boot_se(dfi, B, SEED)
    se = float(np.std(fs, ddof=1))
    p_boot = float(np.mean(np.abs(fs - np.median(fs)) >= abs(f0)))
    rng = np.random.default_rng(SEED2)
    cl = cells(dfi)
    nulls = np.empty(B_PERM)
    for b in range(B_PERM):
        s2 = []
        for y, m, c in cl:
            n = len(y)
            off = int(rng.integers(20, n - 20))
            mm = np.roll(m, off)
            p = mm.mean()
            # 고정효과 잔차는 마스크 이동에 불변이므로 셀 평균만 뺀다
            cnt = np.bincount(c).astype(float)
            r = y - (np.bincount(c, weights=y) / cnt)[c]
            s2.append(dict(n=n, p=p, a=r[mm].mean(), b=r[~mm].mean(), w=n * p * (1 - p)))
        nulls[b] = f_stat(s2)
    p_null = float(np.mean(np.abs(nulls) >= abs(f0)))
    p_main = max(p_boot, p_null)
    lo, hi = np.percentile(fs, [2.5, 97.5])
    halves, hv = {}, {}
    for tag, sub in [("h1", dfi[dfi["date"] < np.datetime64(HALF)]),
                     ("h2", dfi[dfi["date"] >= np.datetime64(HALF)])]:
        halves[tag] = round(float(main_f(sub)[0]), 4)
        hv[tag] = dict(rows=len(sub), eve=int(sub["mask"].sum()))
    if f0 >= DSTAR and p_main < .05 and halves["h1"] > 0 and halves["h2"] > 0:
        judge = "있음"
    elif abs(f0) < DSTAR and MDEK * se <= DSTAR:
        judge = "없음"
    elif f0 <= -DSTAR and p_main < .05 and halves["h1"] < 0 and halves["h2"] < 0:
        judge = "반대"
    else:
        judge = "판별 불가"
    out = dict(mode="main", f=round(f0, 4), SE=round(se, 4), MDE=round(MDEK * se, 4), DSTAR=DSTAR,
               p_boot=round(p_boot, 4), p_null=round(p_null, 4), p_main=round(p_main, 4),
               ci=[round(float(lo), 4), round(float(hi), 4)],
               boot_median=round(float(np.median(fs)), 4),
               placebo_median=round(float(np.median(nulls)), 4),
               halves=halves, halves_n=hv, judge=judge,
               markets=keep, rows=len(dfi), eve=int(dfi["mask"].sum()),
               share=round(float(dfi["mask"].mean()), 6),
               mask_a=round(float(dfi.loc[dfi["mask"], "y"].mean()), 4),
               mask_b=round(float(dfi.loc[~dfi["mask"], "y"].mean()), 4),
               per_market={s["sym"]: dict(n=s["n"], eve=s["eve"], a=round(s["a"], 3),
                                          b=round(s["b"], 3), d=round(s["a"] - s["b"], 3))
                           for s in st})
    out["sens"] = sens(dfi, f0)
    return out


def selftest():
    res = {}
    rng = np.random.default_rng(SEED3)
    # (a) 손계산: 2시장 x 2년 장난감, 셀 더미 OLS 와 대조
    df = pd.DataFrame(dict(sym=["a"] * 8 + ["b"] * 6,
                           cell=[1, 1, 1, 1, 2, 2, 2, 2, 3, 3, 3, 3, 4, 4],
                           y=[1., 2., 3., 4., 5., 6., 7., 8., 1.5, 2.5, 3.5, 1., 9., 10.],
                           mask=[True, False, False, False, False, True, False, False,
                                 False, True, False, False, True, False]))
    st = [market_stat(g["y"].values, g["mask"].values.astype(bool), g["cell"].values.astype(int))
          for _, g in df.groupby("sym", sort=False)]
    X = pd.get_dummies(df["cell"]).values.astype(float)
    A = np.column_stack([df["mask"].values.astype(float), X])
    beta, *_ = np.linalg.lstsq(A, df["y"].values, rcond=None)
    res["a_hand_calc"] = dict(f=round(f_stat(st), 8), ols=round(float(beta[0]), 8),
                              ok=bool(abs(f_stat(st) - beta[0]) < 1e-9))
    panel, info = build_panel()
    keep = [s["sym"] for s in info if s["eve"] >= MIN_EVE and s["rows"] >= MIN_ROWS]
    dfi = panel[panel["sym"].isin(keep)].reset_index(drop=True)
    # (b) 독립 재계산: pandas 셀 평균 뺀 뒤 시장 더미 OLS
    d = dfi.copy()
    d["r"] = d["y"] - d.groupby("cell")["y"].transform("mean")
    Xm = pd.get_dummies(d["sym"]).values.astype(float)
    Am = np.column_stack([d["mask"].values.astype(float), Xm])
    b2, *_ = np.linalg.lstsq(Am, d["r"].values, rcond=None)
    f1 = main_f(dfi)[0]
    res["b_indep"] = dict(f=round(f1, 8), ols=round(float(b2[0]), 8),
                          ok=bool(abs(f1 - b2[0]) < 1e-8))
    # (c) 주입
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
    bad = tot = 0
    for sym in keep:
        d_, y_, opn, gap = load_panel_market(sym)
        m_ = ~np.isnan(y_)
        tot += int((opn & m_).sum())
        for i in np.where(opn & m_)[0]:
            g = gap[i - 1]
            if not (g == 2 or (GAP_LO <= g <= GAP_HI)):
                bad += 1
    res["e_structure"] = dict(mask_days=tot, violations=bad, ok=bool(bad == 0))
    # (f) 마스크 비중
    sh = float(dfi["mask"].mean())
    res["f_share"] = dict(share=round(sh, 4), ok=bool(0.02 <= sh <= 0.08))
    # (g) 위약 중앙값
    cl = cells(dfi)
    nl = []
    rng2 = np.random.default_rng(SEED2)
    for _ in range(200):
        s2 = []
        for y, m, c in cl:
            n = len(y)
            off = int(rng2.integers(20, n - 20))
            mm = np.roll(m, off)
            p = mm.mean()
            cnt = np.bincount(c).astype(float)
            r = y - (np.bincount(c, weights=y) / cnt)[c]
            s2.append(dict(n=n, p=p, a=r[mm].mean(), b=r[~mm].mean(), w=n * p * (1 - p)))
        nl.append(f_stat(s2))
    nl = np.array(nl)
    res["g_placebo"] = dict(median=round(float(np.median(nl)), 4), SD=round(float(np.std(nl, ddof=1)), 4),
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
    # (j) y 결측·음수 없음, 극단값 비중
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
