"""e678 — Ba2 팩터 타이밍·밸류: SMB(소형주 팩터)의 과거 12-1개월 수익이 낮을수록 다음 21거래일 SMB 수익이 높은가

f = f=mean(y|과거 12-1 SMB 수익 하위 20%)−mean(y|상위 20%), y=다음 21거래일 평균 SMB 일수익 bp/일
자료: ff_factors_daily(1926-07-01~2026-09-30)
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data/raw"
SPTR = RAW / "sp500_tr_yahoo_1d.csv"
SPX = RAW / "sp500_yahoo_1d_20261022.csv"

DELTA = 4.0
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 678001
HALF = "1977-01-01"
H = 21


def fwd_daily(lp, H=H, off=1):
    n = len(lp)
    y = np.full(n, np.nan)
    if n > off + H:
        y[: n - off - H] = 1e4 * (lp[off + H:] - lp[off: n - H]) / H
    return y


def read_sp():
    sp = pd.read_csv(SPTR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    sp = sp.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    sp["lp"] = np.log(sp["adjclose"].to_numpy(float))
    return sp


def read_fred(path, col, dc=None):
    d = pd.read_csv(path)
    dc = dc or d.columns[0]
    d = d.rename(columns={dc: "date", col: "v"})[["date", "v"]]
    d["date"] = pd.to_datetime(d["date"], errors="coerce")
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    return d.dropna().sort_values("date").drop_duplicates("date").reset_index(drop=True)


def asof(sp, d, tol_days=7):
    return pd.merge_asof(sp.sort_values("date"), d.sort_values("date"), on="date",
                         direction="backward", tolerance=pd.Timedelta(days=tol_days))


def bh(dates, which="tr"):
    if which == "tr":
        d = pd.read_csv(SPTR, parse_dates=["date"])[["date", "adjclose"]].dropna()
        col = "adjclose"
    else:
        d = pd.read_csv(SPX, parse_dates=["Date"])[["Date", "Close"]].dropna()
        d = d.rename(columns={"Date": "date", "Close": "adjclose"})
        col = "adjclose"
    d = d.sort_values("date").drop_duplicates("date")
    d = d[(d["date"] >= dates[0]) & (d["date"] <= dates[-1])]
    c = d[col].to_numpy(float)
    yrs = len(c) / 252.0
    mult = c[-1] / c[0]
    mdd = float((c / np.maximum.accumulate(c) - 1).min())
    return {"multiple": round(float(mult), 4), "cagr_pct": round(float((mult ** (1 / yrs) - 1) * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4), "window": [str(d["date"].iloc[0].date()), str(d["date"].iloc[-1].date())]}


def boot_diff(y, top, bot, nb, seed, block=BLOCK):
    ok = np.isfinite(y)
    idx = np.where(ok)[0]
    m = len(idx)
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, m, int(np.ceil(m / block)))
        ii = idx[((st[:, None] + np.arange(block)[None, :]) % m).ravel()[:m]]
        t = top[ii]
        bt = bot[ii]
        out[b] = (y[ii][t].mean() - y[ii][bt].mean()) if t.any() and bt.any() else np.nan
    return out


def boot_slope(y, x, nb, seed, block=BLOCK):
    ok = np.isfinite(y) & np.isfinite(x)
    idx = np.where(ok)[0]
    m = len(idx)
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, m, int(np.ceil(m / block)))
        ii = idx[((st[:, None] + np.arange(block)[None, :]) % m).ravel()[:m]]
        xx = x[ii]
        yy = y[ii]
        xm = xx - xx.mean()
        vx = float((xm * xm).sum())
        out[b] = float((xm * (yy - yy.mean())).sum() / vx) if vx > 0 else np.nan
    return out


def expanding_topbot(x, years, lo=20, hi=80, min_prev=50):
    n = len(x)
    top = np.zeros(n, bool)
    bot = np.zeros(n, bool)
    for yy in np.unique(years):
        prev = x[(years < yy) & np.isfinite(x)]
        if len(prev) < min_prev:
            continue
        a, b = np.percentile(prev, [lo, hi])
        m = years == yy
        top[m & (x >= b)] = True
        bot[m & (x <= a)] = True
    return top, bot


def f_stats(df, kind):
    y = df["y"].to_numpy(float)
    if kind == "diff":
        top, bot = df["top"].to_numpy(bool), df["bot"].to_numpy(bool)
        ok = np.isfinite(y)
        return float(y[ok & top].mean() - y[ok & bot].mean())
    x = df["x"].to_numpy(float)
    ok = np.isfinite(y) & np.isfinite(x)
    xm = x[ok] - x[ok].mean()
    return float((xm * (y[ok] - y[ok].mean())).sum() / (xm * xm).sum())


def prep(df, kind):
    ok = np.isfinite(df["y"].to_numpy(float)) & np.isfinite(df["x"].to_numpy(float))
    df = df[ok].reset_index(drop=True)
    if kind == "diff":
        top, bot = expanding_topbot(df["x"].to_numpy(float), df["date"].dt.year.to_numpy())
        df["top"] = top
        df["bot"] = bot
    return df


def load():
    ff = pd.read_csv(RAW / "ff_factors_daily.csv", skiprows=4)
    ff.columns = [c.strip() for c in ff.columns]
    ff = ff.rename(columns={ff.columns[0]: "Date"})
    ff["Date"] = pd.to_datetime(ff["Date"].astype(str), format="%Y%m%d", errors="coerce")
    ff["SMB"] = pd.to_numeric(ff["SMB"], errors="coerce")
    ff = ff.dropna(subset=["Date", "SMB"]).sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    ok = (ff["SMB"].to_numpy(float) > -50) & (ff["SMB"].to_numpy(float) < 50)
    ff = ff.loc[ok].reset_index(drop=True)
    r = ff["SMB"].to_numpy(float)
    n = len(r)
    x = np.full(n, np.nan)
    y = np.full(n, np.nan)
    if n > 252:
        x[252:] = pd.Series(r).rolling(231).sum().to_numpy()[21:n - 231 + 21] if False else np.nan
    # past 12-1: sum r[t-251 .. t-21]
    cs = np.concatenate([[0.0], np.cumsum(r)])
    for t in range(252, n):
        x[t] = cs[t - 20] - cs[t - 251]
    for t in range(n - 22):
        y[t] = 100.0 * float(r[t + 1: t + 22].mean())
    df = pd.DataFrame({"date": ff["Date"], "x": x, "y": y}).dropna().reset_index(drop=True)
    return df, "diff"


def main(mode="main"):
    df, kind = load()
    df = prep(df, kind)
    dates = df["date"]
    y = df["y"].to_numpy(float)
    x = df["x"].to_numpy(float)
    n = len(df)

    def boot(nb, seed, block=BLOCK):
        if kind == "diff":
            return boot_diff(y, df["top"].to_numpy(bool), df["bot"].to_numpy(bool), nb, seed, block)
        return boot_slope(y, x, nb, seed, block)

    if mode == "power":
        v = boot(400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e678", "rows": n,
               "dates": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
               "x_sd": round(float(np.nanstd(x, ddof=1)), 4),
               "se_400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        if kind == "diff":
            out["top"] = int(df["top"].sum())
            out["bot"] = int(df["bot"].sum())
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "selftest":
        f = f_stats(df, kind)
        out = {"rows": n, "first": str(dates.iloc[0].date()), "last": str(dates.iloc[-1].date()),
               "f": round(f, 4), "x_range": [round(float(np.nanmin(x)), 3), round(float(np.nanmax(x)), 3)]}
        if kind == "diff":
            out["top"] = int(df["top"].sum()); out["bot"] = int(df["bot"].sum())
            toy = df.copy(); toy["y"] = toy["y"] + 5.0 * toy["top"].astype(float)
            td = f_stats(toy, kind) - f
            out["toy_delta"] = round(td, 4); out["toy_ok"] = bool(abs(td - 5.0) < 1e-9)
            out["direct_ok"] = bool(abs(f - (df.loc[df["top"], "y"].mean() - df.loc[df["bot"], "y"].mean())) < 1e-9)
        else:
            ok = np.isfinite(y) & np.isfinite(x)
            c = float(np.polyfit(x[ok], y[ok], 1)[0])
            out["direct_ok"] = bool(abs(f - c) < 1e-9)
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stats(df, kind)
    v = boot(B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    lo, hi = np.percentile(v - f, [2.5, 97.5])
    dd = dates
    m1 = np.asarray(dd < pd.Timestamp(HALF))
    m2 = ~m1

    def sf(mask):
        if kind == "diff":
            tt = df["top"].to_numpy(bool); bb = df["bot"].to_numpy(bool)
            return float(y[mask & tt].mean() - y[mask & bb].mean())
        xx = x[mask]; yy = y[mask]
        xm = xx - xx.mean()
        return float((xm * (yy - yy.mean())).sum() / (xm * xm).sum())

    f1 = sf(m1); f2 = sf(m2)
    if mde > DELTA:
        verdict = "검정력 폐기 — 판정 없음(MDE > δ*)"; rule = "폐기"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 1 — 가설 방향"; rule = "1"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"; rule = "2"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 3 — 반대 방향"; rule = "3"
    else:
        verdict = "규칙 4 — 그 밖"; rule = "4"

    out = {"experiment": "e678", "window": [str(dd.iloc[0].date()), str(dd.iloc[-1].date())],
           "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "verdict": verdict, "rule": rule, "feasible": bool(mde <= DELTA)}
    if kind == "diff":
        tt = df["top"].to_numpy(bool); bb = df["bot"].to_numpy(bool)
        out["top"] = int(tt.sum()); out["bot"] = int(bb.sum())
        out["mean_top"] = round(float(y[tt].mean()), 4)
        out["mean_bot"] = round(float(y[bb].mean()), 4)
        out["mean_all"] = round(float(y.mean()), 4)
    else:
        out["x_sd"] = round(float(np.nanstd(x, ddof=1)), 4)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))

    if mode == "sens":
        s = {}
        for blk, sd in ((21, SEED_B + 1), (63, SEED_B + 4), (126, SEED_B + 2), (252, SEED_B + 3)):
            vv = boot(1000, sd, block=blk)
            s["block%d" % blk] = {"se": round(float(np.nanstd(vv, ddof=1)), 4),
                                    "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        yrs = dd.dt.year.to_numpy()
        for a, b in [(1960, 1979), (1980, 1999), (2000, 2012), (2013, 2026)]:
            mm = (yrs >= a) & (yrs <= b)
            if mm.sum() > 100:
                s[f"{a}_{b}"] = round(sf(mm), 4)
        s["bh_tr"] = bh(dd.to_numpy(), "tr")
        s["bh_px"] = bh(dd.to_numpy(), "px")
        print(json.dumps(s, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(s, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
