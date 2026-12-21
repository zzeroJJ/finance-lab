"""e645 — TOM을 뺀 A9 8마스크 합집합 U8의 2013년 이후 S&P 500 총수익 프리미엄이
직전 21거래일 실현변동성 5분위·연도·요일 고정효과를 통제한 회귀계수로도 10.00bp/일 이상 남는가.

f = OLS 계수(U8) in y ~ 1 + U8 + vol21 5분위 + 연도 + 요일 더미, 2013-01-02~2026-11-12, bp/일.
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합.
y = 1e4·Δln(adjclose), sp500_tr_yahoo_1d(총수익 지수), 표본 1/99백분위 윈저화 후 평균 제거.
간격 10일 초과·|y|>2500 결측.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SPX = ROOT / "data/raw/sp500_yahoo_1d.csv"
SPXTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
E458 = D.parent / "e458_phpre_book_marginal"

START, HALF_CUT, END = "2013-01-02", "2019-07-01", "2026-11-12"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 645001
GAPMAX, RCLIP = 10, 2500.0
DELTA = 10.00
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def legs(path):
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[["date", "adjclose"]].dropna().sort_values("date")
    d = df["date"].values.astype("datetime64[D]")
    c = df["adjclose"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) <= RCLIP)
    return d[ok], y[ok]


def union8():
    spec = importlib.util.spec_from_file_location("e458", E458 / "driver.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, mm, rfb, sha, miss = m.build()
    dates = np.asarray(dates)
    if dates.dtype.kind == "i":
        dates = dates.astype("datetime64[D]")
    U = np.zeros(len(dates), bool)
    U9 = np.zeros(len(dates), bool)
    for k in M9:
        U9 |= np.asarray(mm[k], bool)
        if k == "TOM":
            continue
        U |= np.asarray(mm[k], bool)
    return pd.Series(U, index=pd.DatetimeIndex(dates)), pd.Series(U9, index=pd.DatetimeIndex(dates)), sha


def with_vol():
    df = pd.read_csv(SPXTR, usecols=["date", "adjclose"], parse_dates=["date"]).dropna().sort_values("date")
    d = df["date"].values.astype("datetime64[D]")
    c = df["adjclose"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    r = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(r) & (np.abs(np.nan_to_num(r)) <= RCLIP)
    d, r = d[ok], r[ok]
    s = pd.Series(r)
    vol = s.rolling(21).std(ddof=1).shift(1).to_numpy(float)
    return d, r, vol


def build():
    U8, U9, sha = union8()
    d, y, vol = with_vol()
    k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
    P = pd.DataFrame({"date": d[k], "y": y[k], "vol21": vol[k]})
    P = P[np.isfinite(P["vol21"])].reset_index(drop=True)
    lo, hi = np.percentile(P["y"].to_numpy(float), [1.0, 99.0])
    P["y"] = P["y"].clip(lower=lo, upper=hi)
    P["y"] = P["y"] - P["y"].mean()
    P["u8"] = U8.reindex(pd.DatetimeIndex(P["date"])).fillna(False).to_numpy(bool)
    q = pd.qcut(P["vol21"], 5, labels=False, duplicates="drop")
    P["vq"] = q.astype(int).to_numpy()
    P["year"] = pd.to_datetime(P["date"]).dt.year.to_numpy()
    return P, sha, U9


def design(P):
    wd = pd.to_datetime(P["date"]).dt.day_of_week.to_numpy()
    yr = pd.to_datetime(P["date"]).dt.year.to_numpy()
    vq = P["vq"].to_numpy(int)
    cols = [np.ones(len(P)), P["u8"].to_numpy(float)]
    for k in (1, 2, 3, 4):
        cols.append((wd == k).astype(float))
    for k in range(1, 5):
        cols.append((vq == k).astype(float))
    for k in sorted(set(yr))[1:]:
        cols.append((yr == k).astype(float))
    return np.column_stack(cols)


def f_stat(P):
    if len(P) < 30:
        return float("nan")
    X = design(P)
    y = P["y"].to_numpy(float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    coef = float(beta[1])
    return coef if np.isfinite(coef) else float("nan")


def boot(P, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    dates = np.unique(P["date"].to_numpy())
    n = len(dates)
    nb = int(np.ceil(n / block))
    pos = {d: i for i, d in enumerate(dates)}
    di = P["date"].map(pos).to_numpy()
    out = []
    Ar = np.asarray(P["date"])
    for _ in range(B):
        st = rng.integers(0, nb, nb)
        keep = np.zeros(n, bool)
        for s in st:
            keep[s * block:min(s * block + block, n)] = True
        Q = P[keep[di]]
        if len(Q) < 30:
            continue
        f = f_stat(Q)
        if np.isfinite(f):
            out.append(f)
    return np.array(out)


def bench():
    out = {}
    for nm, path, col in [("spx_price", SPX, "close"), ("spx_tr", SPXTR, "adjclose")]:
        df = pd.read_csv(path, parse_dates=["date"])
        df = df[["date", col]].dropna().sort_values("date")
        df = df[(df["date"] >= START) & (df["date"] <= END)]
        v = df[col].values.astype(float)
        d = df["date"].values
        mult = v[-1] / v[0]
        yrs = (d[-1] - d[0]).astype("timedelta64[D]").astype(int) / 365.25
        cagr = mult ** (1 / yrs) - 1
        mdd = float(np.min(v / np.maximum.accumulate(v) - 1))
        out[nm] = {"rows": int(len(v)), "first": str(d[0])[:10], "last": str(d[-1])[:10],
                   "multiple": round(float(mult), 4), "cagr_pct": round(100 * float(cagr), 4),
                   "mdd_pct": round(100 * mdd, 4)}
    return out


def main(mode="main"):
    P, sha, U9 = build()
    res = {"experiment": "e645_a9_union8_sp_tr_volctl", "window": [START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "n_u8": int(P["u8"].sum()), "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f = f_stat(P)
    v = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4),
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]})
    half = []
    for lo, hi in [(START, HALF_CUT), (HALF_CUT, "2027-01-01")]:
        m = (P["date"] >= np.datetime64(lo)) & (P["date"] < np.datetime64(hi))
        half.append(round(f_stat(P[m]), 4))
    res["half"] = half

    if mode == "sens":
        blk = {}
        for bk, sd in [(63, 645002), (126, 645003)]:
            vv = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        yr = pd.to_datetime(P["date"]).dt.year
        yrs = {}
        for y0, y1, lab in [(2013, 2019, "2013_2019"), (2020, 2026, "2020_2026")]:
            m = ((yr >= y0) & (yr <= y1)).to_numpy(bool)
            yrs[lab] = round(f_stat(P[m]), 4)
        res["periods"] = yrs
        m = (yr != 2020).to_numpy(bool)
        res["ex2020_f"] = round(f_stat(P[m]), 4)
        res["u8_dates"] = int(P.loc[P["u8"], "date"].nunique())
        res["share_u8_days_pct"] = round(100 * res["u8_dates"] / res["dates"], 4)
        res["bench"] = bench()
        res["feasible"] = bool(res["mde"] <= DELTA)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-02", periods=3500).values
    n = 3500
    wd = pd.to_datetime(days).day_of_week.to_numpy()
    yr = pd.DatetimeIndex(days).year.to_numpy()
    vq = rng.integers(0, 5, n)
    P = pd.DataFrame({"date": days,
                      "u8": rng.random(n) < 0.175,
                      "y": rng.normal(0, 5, n) + 0.5 * (wd >= 1) + 0.3 * vq + 0.05 * (yr - 2013)})
    P["date"] = pd.to_datetime(P["date"])
    P["vq"] = vq
    P.loc[P["u8"], "y"] += 11.0
    f = f_stat(P)
    P2, sha, U9 = build()
    U8, _, _ = union8()
    resid = float(abs(P2["y"].mean()))
    sub = bool(((U9 & ~U8).sum() > 0))
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(abs(f - 11.0) < 2.0),
                      "mean_resid": resid, "rows_full": int(len(P2)),
                      "dates_full": int(P2["date"].nunique()),
                      "n_u8": int(P2["u8"].sum()),
                      "u8_subset_of_u9": sub}, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    if m == "selftest":
        selftest()
    else:
        main(m)
