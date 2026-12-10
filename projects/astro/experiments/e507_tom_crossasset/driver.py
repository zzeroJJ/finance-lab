"""e507 — 월말·월초 3일(TOM) 프리미엄이 주식 밖(FX 5통화 + WTI + Brent)에서도 있는가.

사전등록: projects/astro/prereg.md §e507_tom_crossasset
실행: python driver.py power   (SD·SE·MDE만 출력, 점값 없음)
      python driver.py run     (판정)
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
SEED_BOOT = 507001
SEED_SHIFT = 507002
SEED_PLACEBO = 507003
B_BOOT = 2000
BLOCK = 21
N_SHIFT = 2000
TOM_EDGE = 3          # 월말 3거래일 + 월초 3거래일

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


def tom_mask(dates):
    """dates: 정렬된 거래일. 그 달의 마지막 3거래일과 첫 3거래일."""
    d = pd.DatetimeIndex(dates)
    ym = d.year * 100 + d.month
    rank_first = np.zeros(len(d), dtype=int)
    rank_last = np.zeros(len(d), dtype=int)
    for code in np.unique(ym):
        idx = np.where(ym == code)[0]
        for k, i in enumerate(idx):
            rank_first[i] = k
            rank_last[i] = len(idx) - 1 - k
    m = (rank_first < TOM_EDGE) | (rank_last < TOM_EDGE)
    return m.astype(float)


def build_panel(dates):
    rows = []
    dateset = pd.DatetimeIndex(dates)
    for name, fname, col, inv in ASSETS:
        s = load_series(fname, col, inv)
        r = 10000.0 * np.log(s).diff()
        r = r.dropna()
        r = r[r.index.isin(dateset)]
        if len(r) == 0:
            continue
        rows.append(pd.DataFrame({"date": r.index, "asset": name, "y": r.values}))
    df = pd.concat(rows, ignore_index=True)
    df = df.sort_values(["date", "asset"]).reset_index(drop=True)
    return df


def add_mask(df, dates):
    mask_map = pd.Series(tom_mask(dates), index=pd.DatetimeIndex(dates))
    df = df.copy()
    df["mask"] = df["date"].map(mask_map).astype(float)
    return df


def f_stat(df, ycol="y", maskcol="mask"):
    """자산 고정효과 제거 후 mask 행 평균 − 비mask 행 평균 (bp)."""
    y = df[ycol].values.astype(float)
    m = df[maskcol].values.astype(float)
    a = df["asset"].values
    yt = y.copy()
    for name in np.unique(a):
        sel = a == name
        yt[sel] = y[sel] - y[sel].mean()
    n1 = m.sum()
    n0 = len(m) - n1
    f = yt[m == 1].sum() / n1 - yt[m == 0].sum() / n0
    return f, n1, n0


def masked(df, m, dates):
    """날짜 단위 마스크 벡터를 행 단위로 붙인다."""
    mp = pd.Series(np.asarray(m, dtype=float), index=pd.DatetimeIndex(dates))
    d = df.copy()
    d["mask"] = d["date"].map(mp).astype(float)
    return d


def boot_p(df, dates, seed=SEED_BOOT, B=B_BOOT, block=BLOCK):
    f0, _, _ = f_stat(df)
    rng = np.random.default_rng(seed)
    nd = len(dates)
    per_day = {d: g for d, g in df.groupby("date")}
    nb = int(np.ceil(nd / block))
    out = np.empty(B)
    for b in range(B):
        starts = rng.integers(0, nd, size=nb)
        picks = []
        for s in starts:
            idx = (np.arange(block) + s) % nd
            picks.extend(dates[idx])
        picks = picks[:nd]
        parts = [per_day[d] for d in picks if d in per_day]
        d2 = pd.concat(parts, ignore_index=True)
        out[b], _, _ = f_stat(d2)
    p = float(np.mean(np.abs(out - f0) >= np.abs(f0)))
    return p, float(out.std(ddof=1))


def shift_p(df, dates, seed=SEED_SHIFT, N=N_SHIFT):
    f0, _, _ = f_stat(df)
    mask = tom_mask(dates)
    nd = len(mask)
    rng = np.random.default_rng(seed)
    lo, hi = 252, nd - 252
    cnt = 0
    vals = np.empty(N)
    for i in range(N):
        k = int(rng.integers(lo, hi))
        vals[i] = f_stat(masked(df, np.roll(mask, k), dates))[0]
    p = float(np.mean(np.abs(vals) >= np.abs(f0)))
    return p, vals


def half_split(df):
    out = {}
    for tag, lo, hi in (("H1", START, HALF), ("H2", HALF, "2100-01-01")):
        d = df[(df["date"] >= lo) & (df["date"] < hi)]
        out[tag] = f_stat(d)[0] if len(d) else float("nan")
    return out


def per_asset(df, assets):
    rows = {}
    for name in assets:
        d = df[df["asset"] == name]
        f, n1, n0 = f_stat(d)
        rows[name] = {"f": f, "n_mask": int(n1), "n_other": int(n0)}
    return rows


def main(mode):
    dates = sp_dates()
    df = add_mask(build_panel(dates), dates)
    print("dates", len(dates), dates[0], dates[-1])
    print("rows", len(df), "assets", df["asset"].nunique(),
          "mask rows", int(df["mask"].sum()),
          f"({df['mask'].mean()*100:.3f}%)")

    if mode == "power":
        f, n1, n0 = f_stat(df)          # 점값은 출력하지 않는다
        achk = {}
        for name in df["asset"].unique():
            d = df[df["asset"] == name]
            achk[name] = (len(d), float(d["y"].std(ddof=1)),
                          float(d["mask"].mean()), float((d["date"].diff().dt.days.fillna(1)).max()))
        _, se = boot_p(df, dates)
        mde = 2.8 * se
        print("SD_y", round(float(df["y"].std(ddof=1)), 4))
        print("SE_boot", round(se, 4), "MDE", round(mde, 4))
        print("asset rows/SD/maskfrac/maxgap")
        for k, v in achk.items():
            print(" ", k, v[0], round(v[1], 2), round(v[2], 4), int(v[3]))
        json.dump({"se": se, "mde": mde,
                   "sd": float(df["y"].std(ddof=1)),
                   "rows": int(len(df)), "mask_rows": int(df["mask"].sum()),
                   "dates": int(len(dates)), "assets": achk},
                  open(os.path.join(HERE, "power.json"), "w"), indent=1)
        return

    if mode == "selftest":
        res = {}
        # (a) 행 회계
        res["a_rows"] = int(df.groupby("asset").size().sum() - len(df)) == 0
        # (b) 독립 재계산 (dict 루프)
        f0, n1, n0 = f_stat(df)
        ay = df.groupby("asset")["y"].mean().to_dict()
        s1 = s0 = 0.0
        c1 = c0 = 0
        for d_, a_, y_, m_ in zip(df["date"], df["asset"], df["y"], df["mask"]):
            v = y_ - ay[a_]
            if m_ == 1:
                s1 += v
                c1 += 1
            else:
                s0 += v
                c0 += 1
        fb = s1 / c1 - s0 / c0
        res["b_indep_diff"] = abs(fb - f0)
        # (c) 주입
        d2 = df.copy()
        d2.loc[d2["mask"] == 1, "y"] = d2.loc[d2["mask"] == 1, "y"] + 10.0
        res["c_inject"] = f_stat(d2)[0] - f0
        # (d) 부호 반전
        d3 = df.copy()
        d3["y"] = -d3["y"]
        res["d_flip"] = f_stat(d3)[0] + f0
        # (e) TOM 구조: 달마다 마스크 6일 (창 안 모든 달이 6거래일 이상일 때)
        dts = pd.DatetimeIndex(dates)
        ym = pd.Series(dts.year * 100 + dts.month, index=dts)
        mser = pd.Series(tom_mask(dates), index=dts)
        per_month = mser.groupby(ym).sum()
        days_per_month = ym.value_counts().sort_index()
        full = days_per_month >= 6
        res["e_months"] = int(len(per_month))
        res["e_full_months_mask6"] = bool((per_month[full] == 6).all())
        res["e_partial_months"] = int((~full).sum())
        # (f) 위약 오검출 40회 (무작위 이동)
        rng = np.random.default_rng(SEED_PLACEBO)
        mask = tom_mask(dates)
        nd = len(mask)
        cnt = 0
        for _ in range(40):
            k = int(rng.integers(252, nd - 252))
            fs = f_stat(masked(df, np.roll(mask, k), dates))[0]
            if abs(fs) >= abs(f0):
                cnt += 1
        res["f_placebo_40"] = cnt
        # (g) 부트 중앙값
        p, se = boot_p(df, dates)
        res["g_boot_se"] = se
        # (h) 날짜·결측
        res["h_date_sorted"] = bool(df["date"].is_monotonic_increasing)
        res["h_max_gap"] = int(df["date"].diff().dt.days.fillna(1).max())
        # (i) 자산별 마스크 비율
        fr = df.groupby("asset")["mask"].mean()
        res["i_mask_frac"] = {k: round(float(v), 4) for k, v in fr.items()}
        res["i_ok"] = bool(((fr > 0.25) & (fr < 0.32)).all())
        json.dump(res, open(os.path.join(HERE, "selftest.json"), "w"), indent=1)
        print(json.dumps(res, indent=1))
        return

    # run
    f, n1, n0 = f_stat(df)
    p_boot, se = boot_p(df, dates)
    p_null, _ = shift_p(df, dates)
    p_main = max(p_boot, p_null)
    hs = half_split(df)
    ci = (f - 1.96 * se, f + 1.96 * se)
    pa = per_asset(df, [a[0] for a in ASSETS])
    # S&P 참조 (판정 밖)
    sp = load_series(SP[1], SP[2]).loc[START:END]
    spm = pd.DataFrame({"date": sp.index, "asset": "SP", "y": 10000 * np.log(sp).diff()})
    spm = spm.dropna()
    spm = add_mask(spm, dates)
    sp_f = f_stat(spm)[0]
    res = {
        "experiment": "e507_tom_crossasset", "window": [START, END],
        "delta": DELTA, "f_bp": f, "se_boot": se, "mde": 2.8 * se,
        "p_boot": p_boot, "p_null": p_null, "p_main": p_main,
        "ci95": list(ci), "halves": hs, "n_mask_rows": int(n1),
        "n_other_rows": int(n0), "rows": int(len(df)),
        "mask_frac": float(df["mask"].mean()), "dates": int(len(dates)),
        "dates_first": str(dates[0]), "dates_last": str(dates[-1]),
        "per_asset": pa, "sp_reference_f": sp_f,
    }
    json.dump(res, open(os.path.join(HERE, "result_raw.json"), "w"), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "power")
