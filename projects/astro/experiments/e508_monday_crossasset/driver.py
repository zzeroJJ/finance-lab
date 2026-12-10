"""e508 — 월요일(주말) 수익이 그 밖의 요일보다 낮은가, 주식 밖(FX 5통화 + WTI + Brent)에서.

사전등록: projects/astro/prereg.md §e508_monday_crossasset
실행: python driver.py power     (SD·SE·MDE만 출력, 점값 없음)
      python driver.py run       (판정)
      python driver.py selftest
"""
import json
import os
import sys

import numpy as np
import pandas as pd

RAW = "/home/rakazo/shared/finance-lab-data/raw"
HERE = os.path.dirname(os.path.abspath(__file__))

START = "1999-01-04"
END = "2026-10-22"
HALF = "2012-01-01"
DELTA = None          # 검정력 점검 뒤 잠근다
SEED_BOOT = 508001
SEED_SHIFT = 508002
SEED_PLACEBO = 508003
B_BOOT = 2000
BLOCK = 21
N_SHIFT = 2000
MON = 0               # 요일 번호(월=0)
GLOBAL_DATES = None   # 공통 달력(S&P 거래일). 날짜 단위 마스크 매핑에 쓴다.

# (이름, 파일, 값 열, 역수 여부)  역수=True면 1/값 → 모든 계열을 "통화 per USD"로 맞춘다
ASSETS = [
    ("EUR", "dexuseu_fred_1d.csv", "DEXUSEU", True),
    ("GBP", "dexusuk_fred_1d.csv", "DEXUSUK", True),
    ("JPY", "dexjpus_fred_1d.csv", "DEXJPUS", False),
    ("CHF", "dexszus_fred_1d.csv", "DEXSZUS", False),
    ("CAD", "dexcaus_fred_1d.csv", "DEXCAUS", False),
    ("WTI", "dcoilwtico_fred_1d.csv", "DCOILWTICO", False),
    ("BRENT", "global_index_bundle_20261022/brent.csv", "DCOILBRENTEU", False),
]
SP = ("S&P", "sp500_yahoo_1d_20261022.csv", "Close", False)


def load_series(fname, col, invert=False):
    df = pd.read_csv(os.path.join(RAW, fname))
    dcol = df.columns[0]
    df[dcol] = pd.to_datetime(df[dcol])
    s = pd.to_numeric(df[col], errors="coerce")
    out = pd.Series(s.values, index=df[dcol].values).dropna()
    out = out[out > 0]
    if invert:
        out = 1.0 / out
    return out.sort_index()


def sp_dates():
    sp = load_series(SP[1], SP[2])
    d = sp.index[(sp.index >= START) & (sp.index <= END)]
    return np.array(d)


def monday_mask(dates):
    d = pd.DatetimeIndex(dates)
    return (d.dayofweek == MON).astype(float)


def build_panel(dates):
    """각 자산의 전일대비 로그수익(bp)을 S&P 거래일 달력에 맞춘다. gap = 직전 관측과의 달력일 차."""
    rows = []
    dateset = pd.DatetimeIndex(dates)
    for name, fname, col, inv in ASSETS:
        s = load_series(fname, col, inv)
        lv = np.log(s.values)
        idx = pd.DatetimeIndex(s.index)
        gap = np.r_[np.nan, np.diff(idx.values.astype("datetime64[D]").astype(int))]
        r = pd.Series(1e4 * np.r_[np.nan, np.diff(lv)], index=idx)
        g = pd.Series(gap, index=idx)
        keep = idx.isin(dateset)
        r = r[keep].dropna()
        g = g[keep].dropna()
        if len(r) == 0:
            continue
        rows.append(pd.DataFrame({"date": r.index, "asset": name, "y": r.values, "gap": g.values}))
    df = pd.concat(rows, ignore_index=True)
    df = df.sort_values(["date", "asset"]).reset_index(drop=True)
    return df


def masked(df, m, dates):
    mp = pd.Series(np.asarray(m, dtype=float), index=pd.DatetimeIndex(dates))
    d = df.copy()
    d["mask"] = d["date"].map(mp).astype(float)
    return d


def demean(df):
    y = df["y"].values.astype(float).copy()
    a = df["asset"].values
    for name in np.unique(a):
        sel = a == name
        y[sel] = y[sel] - y[sel].mean()
    return y


def date_vectors(yd, mask):
    """날짜 위치별 S1,N1,S0,N0 (자산 고정효과 제거된 y)."""
    d = pd.DatetimeIndex(yd.index) if hasattr(yd, "index") else None
    return None


def vecs(df, m):
    """mask가 0/1 배열일 때 날짜별 S1,N1,S0,N0. m은 행 길이 또는 날짜 길이."""
    dates = np.sort(df["date"].unique())
    pos = np.searchsorted(dates, df["date"].values)
    nd = len(dates)
    m = np.asarray(m, dtype=float)
    if len(m) != len(df) and GLOBAL_DATES is not None:   # 날짜 단위 마스크면 행 단위로 펼친다
        m = (pd.Series(m, index=pd.DatetimeIndex(GLOBAL_DATES))
             .reindex(pd.DatetimeIndex(df["date"].values)).values)
        assert not np.isnan(m).any(), "마스크 매핑 실패"
    yd = demean(df)
    s1 = np.bincount(pos[m == 1], weights=yd[m == 1], minlength=nd)
    n1 = np.bincount(pos[m == 1], minlength=nd).astype(float)
    s0 = np.bincount(pos[m == 0], weights=yd[m == 0], minlength=nd)
    n0 = np.bincount(pos[m == 0], minlength=nd).astype(float)
    return s1, n1, s0, n0, nd


def f_of(s1, n1, s0, n0):
    a, b = n1.sum(), n0.sum()
    if a == 0 or b == 0:
        return np.nan
    return float(s1.sum() / a - s0.sum() / b)


def f_stat(df, m=None, dates=None):
    mask = m if m is not None else df["mask"].values.astype(float)
    s1, n1, s0, n0, nd = vecs(df, mask)
    return f_of(s1, n1, s0, n0), float(n1.sum()), float(n0.sum())


def boot_f(s1, n1, s0, n0, nd, seed=SEED_BOOT, B=B_BOOT, block=BLOCK, chunk=200):
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(nd / block))
    st = np.arange(block)

    def cs(x):
        x2 = np.concatenate([x, x])
        return np.concatenate([[0.0], np.cumsum(x2)])

    c1, cn1, c0, cn0 = cs(s1), cs(n1), cs(s0), cs(n0)
    out = np.empty(B)
    done = 0
    while done < B:
        c = min(chunk, B - done)
        starts = rng.integers(0, nd, size=(c, nb))
        idx = (starts[:, :, None] + st[None, None, :]).reshape(c, -1)
        a1 = (c1[idx + block] - c1[idx]).sum(1)
        an1 = (cn1[idx + block] - cn1[idx]).sum(1)
        a0 = (c0[idx + block] - c0[idx]).sum(1)
        an0 = (cn0[idx + block] - cn0[idx]).sum(1)
        out[done:done + c] = a1 / an1 - a0 / an0
        done += c
    return out


def shift_p(df, dates, seed=SEED_SHIFT, N=N_SHIFT):
    """마스크를 거래일 단위로 원형 이동(k mod 5 != 0). 월요일이 다른 요일로 바뀐다."""
    f0, _, _ = f_stat(df)
    mask = monday_mask(dates)
    nd = len(mask)
    rng = np.random.default_rng(seed)
    lo, hi = 252, nd - 252
    vals = np.empty(N)
    for i in range(N):
        while True:
            k = int(rng.integers(lo, hi))
            if k % 5 != 0:
                break
        vals[i] = f_stat(df, np.roll(mask, k))[0]
    p = float(np.mean(np.abs(vals) >= abs(f0)))
    return p, vals


def half_split(df, m=None):
    """행 단위 마스크를 구간별로 잘라 반쪽 f를 낸다."""
    out = {}
    for tag, lo, hi in (("H1", START, HALF), ("H2", HALF, "2100-01-01")):
        keep = ((df["date"] >= lo) & (df["date"] < hi)).values
        d = df[keep]
        mm = m[keep] if m is not None else None
        out[tag] = f_stat(d, mm)[0] if len(d) else float("nan")
    return out


def per_asset(df):
    rows = {}
    for name, _, _, _ in ASSETS:
        d = df[df["asset"] == name]
        if len(d) == 0:
            continue
        f, n1, n0 = f_stat(d)
        rows[name] = {"f": f, "n_mask": int(n1), "n_other": int(n0),
                      "sd": float(d["y"].std(ddof=1))}
    return rows


def load_all():
    global GLOBAL_DATES
    dates = sp_dates()
    GLOBAL_DATES = dates
    df = masked(build_panel(dates), monday_mask(dates), dates)
    return dates, df


def main(mode):
    dates, df = load_all()
    print("dates", len(dates), dates[0], dates[-1])
    print("rows", len(df), "assets", df["asset"].nunique(),
          "mask rows", int(df["mask"].sum()), f"({df['mask'].mean()*100:.3f}%)")

    if mode == "power":
        m = df["mask"].values.astype(float)
        s1, n1, s0, n0, nd = vecs(df, m)
        fs = boot_f(s1, n1, s0, n0, nd)
        se = float(np.std(fs, ddof=1))
        mde = 2.8 * se
        achk = {}
        for name in df["asset"].unique():
            d = df[df["asset"] == name]
            achk[name] = (int(len(d)), round(float(d["y"].std(ddof=1)), 2),
                          round(float(d["mask"].mean()), 4), int(d["gap"].max()))
        print("SD_y", round(float(df["y"].std(ddof=1)), 4))
        print("SE_boot", round(se, 4), "MDE", round(mde, 4))
        print("asset rows/SD/maskfrac/maxgap")
        for k, v in achk.items():
            print(" ", k, v[0], v[1], v[2], v[3])
        json.dump({"se": se, "mde": mde, "sd": float(df["y"].std(ddof=1)),
                   "rows": int(len(df)), "mask_rows": int(df["mask"].sum()),
                   "dates": int(len(dates)), "assets": achk},
                  open(os.path.join(HERE, "power.json"), "w"), indent=1)
        return

    if mode == "selftest":
        res = {}
        m = df["mask"].values.astype(float)
        f0, n1, n0 = f_stat(df, m)
        # (a) 행 회계
        res["a_rows"] = int(df.groupby("asset").size().sum() - len(df)) == 0
        # (b) 독립 재계산 (dict 루프)
        ay = df.groupby("asset")["y"].mean().to_dict()
        s1_ = s0_ = 0.0
        c1_ = c0_ = 0
        for d_, a_, y_, m_ in zip(df["date"], df["asset"], df["y"], m):
            v = y_ - ay[a_]
            if m_ == 1:
                s1_ += v; c1_ += 1
            else:
                s0_ += v; c0_ += 1
        fb = s1_ / c1_ - s0_ / c0_
        res["b_indep_diff"] = abs(fb - f0)
        # (c) 주입: mask 행에 +10bp
        d2 = df.copy()
        d2.loc[m == 1, "y"] = d2.loc[m == 1, "y"] + 10.0
        res["c_inject"] = f_stat(d2, m)[0] - f0
        # (d) 부호 반전
        d3 = df.copy()
        d3["y"] = -d3["y"]
        res["d_flip"] = f_stat(d3, m)[0] + f0
        # (e) 구조: ISO 주마다 월요일 정확히 1개
        dts = pd.DatetimeIndex(dates)
        mon = pd.Series(monday_mask(dates), index=dts)
        per_week = mon.groupby([dts.isocalendar().year.values, dts.isocalendar().week.values]).sum()
        res["e_weeks"] = int(len(per_week))
        res["e_weeks_mask1"] = bool((per_week == 1).all())
        res["e_weeks_not1"] = int((per_week != 1).sum())
        # (f) 위약 오검출 40회
        rng = np.random.default_rng(SEED_PLACEBO)
        mask = monday_mask(dates)
        nd = len(mask)
        cnt = 0
        for _ in range(40):
            while True:
                k = int(rng.integers(252, nd - 252))
                if k % 5 != 0:
                    break
            if abs(f_stat(df, np.roll(mask, k))[0]) >= abs(f0):
                cnt += 1
        res["f_placebo_40"] = cnt
        # (g) 부트 SE·중앙값
        s1, n1v, s0, n0v, ndv = vecs(df, m)
        fs = boot_f(s1, n1v, s0, n0v, ndv, B=500)
        res["g_boot_se"] = float(np.std(fs, ddof=1))
        res["g_boot_median_minus_f"] = float(np.median(fs) - f0)
        # (h) 날짜·결측
        res["h_date_sorted"] = bool(df["date"].is_monotonic_increasing)
        res["h_max_gap"] = int(df["gap"].max())
        # (i) 자산별 마스크 비율
        fr = df.groupby("asset")["mask"].mean()
        res["i_mask_frac"] = {k: round(float(v), 4) for k, v in fr.items()}
        res["i_ok"] = bool(((fr > 0.17) & (fr < 0.23)).all())
        json.dump(res, open(os.path.join(HERE, "selftest.json"), "w"), indent=1)
        print(json.dumps(res, indent=1))
        return

    # run
    m = df["mask"].values.astype(float)
    f, n1, n0 = f_stat(df, m)
    s1, n1v, s0, n0v, nd = vecs(df, m)
    fs = boot_f(s1, n1v, s0, n0v, nd)
    p_boot = float(np.mean(np.abs(fs - f) >= abs(f)))
    se = float(np.std(fs, ddof=1))
    p_null, vals = shift_p(df, dates)
    p_main = max(p_boot, p_null)
    hs = half_split(df, m)
    ci = (f - 1.96 * se, f + 1.96 * se)
    pa = per_asset(df)

    # 민감도(보고만): 달력일 정규화 y/gap, gap<=3 행만, 요일별 f(5행)
    dn = df.copy()
    dn["y"] = dn["y"] / dn["gap"].clip(lower=1)
    f_norm, nn1, nn0 = f_stat(dn, m)
    keep_g3 = (df["gap"].values <= 3)
    dfx = df[keep_g3]
    f_g3, gn1, gn0 = f_stat(dfx, m[keep_g3])
    dow = {}
    dd = pd.DatetimeIndex(dates)
    for k, nm in enumerate(["MON", "TUE", "WED", "THU", "FRI"]):
        mk = (dd.dayofweek == k).astype(float)
        dow[nm] = f_stat(df, mk)[0]

    # S&P 참조 (판정 밖)
    sp = load_series(SP[1], SP[2]).loc[START:END]
    spm = pd.DataFrame({"date": sp.index, "asset": "SP", "y": 1e4 * np.log(sp).diff()})
    spm["gap"] = pd.Series(spm["date"].diff().dt.days.fillna(1).values)
    spm = spm.dropna().reset_index(drop=True)
    spm = masked(spm, monday_mask(dates), dates)
    sp_f = f_stat(spm)[0]

    # S&P 사고보유(창 끝 2026-10-22)
    lev = sp.values
    yrs = (sp.index[-1] - sp.index[0]).days / 365.25
    tot = float(lev[-1] / lev[0])
    cagr = float(tot ** (1 / yrs) - 1)
    mdd = float((pd.Series(lev / np.maximum.accumulate(lev)) - 1).min())

    res = {
        "experiment": "e508_monday_crossasset", "window": [START, END],
        "delta": DELTA, "f_bp": f, "se_boot": se, "mde": 2.8 * se,
        "p_boot": p_boot, "p_null": p_null, "p_main": p_main,
        "ci95": list(ci), "halves": hs, "n_mask_rows": int(n1),
        "n_other_rows": int(n0), "rows": int(len(df)),
        "mask_frac": float(m.mean()), "dates": int(len(dates)),
        "dates_first": str(dates[0]), "dates_last": str(dates[-1]),
        "per_asset": pa,
        "sens_f_norm": f_norm, "sens_f_gap_le3": f_g3,
        "sens_gap_le3_rows": int(len(dfx)),
        "dow_f": dow, "sp_reference_f": sp_f,
        "sp_buyhold": {"cagr": cagr, "total": tot, "mdd": mdd, "years": yrs},
        "boot_median": float(np.median(fs)),
    }
    json.dump(res, open(os.path.join(HERE, "result_raw.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "power")
