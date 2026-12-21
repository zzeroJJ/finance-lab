"""e637 — TOM을 뺀 A9 8마스크 합집합의 2013년 이후 ETF 마스크일 프리미엄은
같은 날 S&P 500 수익을 빼도 남는가.

f = mean(z|U8) − mean(z|¬U8) on 2013-01-02~2026-11-12, bp/일.
z = y_etf − s_spx, y_etf = 1e4·Δln(ETF Close), s_spx = 1e4·Δln(S&P 500 Close) 같은 날짜.
U8 = e458 A9 9마스크 중 TOM을 뺀 8개 합집합.
시장별 전 기간(1996-03-18~2026-11-12) 평균 제거, 미국 상장 국가 ETF 20종 패널(e634와 같은 표본).
간격 10일 초과·|y|>2500 결측. S&P 500 일별 수익이 없는 ETF 날짜는 뺀다.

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
BUNDLE = ROOT / "data/raw/e307_ew_20261113"
SPX = ROOT / "data/raw/sp500_yahoo_1d.csv"
SPXTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
E458 = D.parent / "e458_phpre_book_marginal"

START, POST_START, HALF_CUT, END = "1996-03-18", "2013-01-02", "2019-07-01", "2026-11-12"
K_MDE, BLOCK, B_BOOT = 2.8, 21, 2000
SEED_B = 637001
GAPMAX, RCLIP = 10, 2500.0
DELTA = 12.00
NAMES = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWK", "EWL", "EWM",
         "EWN", "EWO", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ"]
M9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]


def rets_close(path):
    df = pd.read_csv(path, parse_dates=["Date"])
    df = df[["Date", "Close"]].dropna().sort_values("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    y = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(y) & (np.abs(np.nan_to_num(y)) <= RCLIP)
    return d[ok], y[ok]


def spy_series(path=SPX, col="close"):
    df = pd.read_csv(path, parse_dates=["date"])
    df = df[["date", col]].dropna().sort_values("date")
    d = df["date"].values.astype("datetime64[D]")
    c = df[col].values.astype(float)
    gap = np.r_[99, np.diff(d.astype("int64"))]
    s = np.r_[np.nan, 1e4 * np.diff(np.log(c))]
    ok = (gap <= GAPMAX) & np.isfinite(s) & (np.abs(np.nan_to_num(s)) <= RCLIP)
    return pd.Series(s[ok], index=pd.DatetimeIndex(d[ok]))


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


def build(names=NAMES):
    U8, _, sha = union8()
    spy = spy_series()
    frames = []
    for nm in names:
        d, y = rets_close(BUNDLE / f"{nm}.csv")
        k = (d >= np.datetime64(START)) & (d <= np.datetime64(END))
        d, y = d[k], y[k]
        s = spy.reindex(pd.DatetimeIndex(d)).to_numpy(float)
        ok = np.isfinite(s)
        d, y, s = d[ok], y[ok], s[ok]
        f = pd.DataFrame({"date": d, "market": nm, "y": y, "s": s, "z": y - s})
        f["u8"] = U8.reindex(pd.DatetimeIndex(d)).fillna(False).to_numpy(bool)
        frames.append(f)
    P = pd.concat(frames, ignore_index=True)
    for col in ("y", "z"):
        P[col] = P[col] - P.groupby("market")[col].transform("mean")
    return P, sha


def f_stat(P, col="z"):
    a = P[P["u8"].to_numpy(bool)]
    b = P[~P["u8"].to_numpy(bool)]
    return float(a[col].mean() - b[col].mean()), int(len(a)), int(len(b))


def boot(P, B, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    dates = np.unique(P["date"].to_numpy())
    n = len(dates)
    nb = int(np.ceil(n / block))
    pos = {d: i for i, d in enumerate(dates)}
    di = P["date"].map(pos).to_numpy()
    out = []
    for _ in range(B):
        st = rng.integers(0, nb, nb)
        keep = np.zeros(n, bool)
        for s in st:
            keep[s * block:min(s * block + block, n)] = True
        Q = P[keep[di]]
        if Q.empty:
            continue
        f, _, _ = f_stat(Q)
        if np.isfinite(f):
            out.append(f)
    return np.array(out)


def bh_stats(path, col, lo, hi):
    df = pd.read_csv(path, parse_dates=["date"])
    q = df[(df["date"] >= lo) & (df["date"] <= hi)].sort_values("date")
    c = q[col].values.astype(float)
    mult = float(c[-1] / c[0])
    yrs = (q["date"].iloc[-1] - q["date"].iloc[0]).days / 365.25
    cagr = float(mult ** (1 / yrs) - 1)
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    return {"rows": int(len(q)), "start": str(q["date"].iloc[0].date()),
            "end": str(q["date"].iloc[-1].date()), "mult": round(mult, 4),
            "cagr_pct": round(cagr * 100, 4), "mdd_pct": round(mdd * 100, 4)}


def main(mode="main"):
    P, sha = build()
    P = P[P["date"] >= np.datetime64(POST_START)].reset_index(drop=True)
    res = {"experiment": "e637_a9_union8_etf_spy_adj", "window": [POST_START, END],
           "rows": int(len(P)), "dates": int(P["date"].nunique()),
           "markets": len(NAMES), "n_u8": int(P["u8"].sum()),
           "sha": sha[:16] if isinstance(sha, str) else sha}

    if mode == "power":
        v = boot(P, 400, SEED_B)
        se = float(v.std(ddof=1)) if len(v) > 5 else float("nan")
        res.update({"se": round(se, 4), "mde": round(K_MDE * se, 4) if np.isfinite(se) else None,
                    "n_u8_post": int(P["u8"].sum()), "n_non_post": int((~P["u8"]).sum()), "f_hidden": True})
        print(json.dumps(res, indent=1, ensure_ascii=False))
        return res

    f, n1, n0 = f_stat(P)
    v = boot(P, B_BOOT, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    res.update({"f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
                "p_boot": round(p, 4), "n_u8_post": n1, "n_non_post": n0,
                "ci95": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)]})
    half = []
    for lo, hi in [(POST_START, HALF_CUT), (HALF_CUT, "2027-01-01")]:
        m = (P["date"] >= np.datetime64(lo)) & (P["date"] < np.datetime64(hi))
        half.append(round(f_stat(P[m])[0], 4))
    res["half"] = half

    if mode == "sens":
        blk = {}
        for bk, sd in [(63, 637002), (126, 637003)]:
            vv = boot(P, 1000, sd, block=bk)
            blk[str(bk)] = {"se": round(float(vv.std(ddof=1)), 4),
                            "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        res["blocks"] = blk
        pm = {}
        for nm in NAMES:
            Q = P[P.market == nm]
            pm[nm] = round(f_stat(Q)[0], 3)
        res["per_market"] = pm
        res["n_positive"] = int(sum(1 for x in pm.values() if x > 0))
        f_y, _, _ = f_stat(P, "y")
        f_s, _, _ = f_stat(P, "s")
        res["raw_etf_premium"] = round(f_y, 4)
        res["spx_premium_same_days"] = round(f_s, 4)
        res["mean_s_u8"] = round(float(P[P["u8"]]["s"].mean()), 4)
        res["mean_s_non"] = round(float(P[~P["u8"]]["s"].mean()), 4)
        res["baseline_price"] = bh_stats(SPX, "close", POST_START, END)
        res["baseline_tr"] = bh_stats(SPXTR, "adjclose", POST_START, END)
        res["feasible"] = bool(res["mde"] <= DELTA)

    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    rng = np.random.default_rng(7)
    days = pd.date_range("2013-01-01", periods=4000).values
    n = 4000 * 4
    P = pd.DataFrame({"date": np.repeat(days, 4),
                      "market": np.tile(["a", "b", "c", "d"], 4000),
                      "u8": rng.random(n) < 0.25,
                      "z": rng.normal(0, 50, n)})
    P.loc[P["u8"], "z"] += 8.5
    f, _, _ = f_stat(P)

    P2, sha = build()
    resid = float(P2.groupby("market")[["y", "z"]].mean().abs().to_numpy().max())
    U8, U9, _ = union8()
    sub = bool((U9 & ~U8).sum() > 0)
    Pp = P2[P2["date"] >= np.datetime64(POST_START)].reset_index(drop=True)
    f_raw, _, _ = f_stat(Pp, "y")
    v1 = boot(Pp.head(20000), 30, 637001)
    v2 = boot(Pp.head(20000), 30, 637001)
    print(json.dumps({"selftest_f": round(f, 4), "ok": bool(f > 0),
                      "mean_resid": resid, "rows_full": int(len(P2)),
                      "dates_full": int(P2["date"].nunique()),
                      "rows_post": int(len(Pp)), "n_u8_post": int(Pp["u8"].sum()),
                      "u8_subset_of_u9": sub, "raw_etf_premium_post": round(f_raw, 4),
                      "boot_deterministic": bool(np.array_equal(v1, v2))}, ensure_ascii=False))


if __name__ == "__main__":
    m = sys.argv[1] if len(sys.argv) > 1 else "main"
    selftest() if m == "selftest" else main(m)
