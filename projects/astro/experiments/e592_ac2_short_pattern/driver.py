"""e592 — Ac2 단기 트렌드·패턴: S&P 500의 최근 5거래일 수익이 높을수록 다음 날 수익이 높은가.

x_t = 100*ln(C_t/C_{t-5}) = 최근 5거래일 로그수익(%p).
y_{t+1} = 1e4*ln(C_{t+1}/C_t) bp = 다음 거래일 로그수익.
f = 10 * slope(y on x) bp per 10%p (단순 OLS, 절편 포함).
양수 = 최근 5일 상승 뒤 다음 날도 상승(단기 추세 지속).
S&P500 sp500_yahoo_1d_20261022 Close, 1927-12-30~2026-10-22.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

START, END = "1928-01-03", "2026-10-21"
HALF = "1977-01-01"
DELTA = 15.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 592001


def load():
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    lg = np.log(sp["Close"])
    sp["x"] = 100.0 * (lg - lg.shift(5))
    sp["y"] = 1e4 * (lg.shift(-1) - lg)
    d = sp[(sp["Date"] >= START) & (sp["Date"] <= END)].dropna(subset=["x", "y"]).reset_index(drop=True)
    x = d["x"].to_numpy(float)
    y = d["y"].to_numpy(float)
    return d["Date"].to_numpy(), y, x, sp


def f_stat(y, x):
    xm = x - x.mean()
    ym = y - y.mean()
    vx = float((xm * xm).sum())
    if vx <= 0:
        return np.nan
    b = float((xm * ym).sum()) / vx
    return 10.0 * b


def boot(y, x, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(y[ii], x[ii])
    return out


def bh(closes):
    tr = closes[-1] / closes[0]
    years = len(closes) / 252.0
    cagr = tr ** (1 / years) - 1
    peak = np.maximum.accumulate(closes)
    mdd = float((closes / peak - 1).min())
    return {"multiple": round(float(tr), 4), "cagr_pct": round(float(cagr * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4)}


def bh_tr(start, end):
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date")
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)]
    closes = tr["adjclose"].to_numpy(float)
    out = bh(closes)
    out["window"] = [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]
    return out


def main(mode="main"):
    dates, y, x, sp = load()
    n = len(y)
    if mode == "power":
        v = boot(y, x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e592_ac2_short_pattern", "rows": n,
                          "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        (D / "power_out.txt").write_text(json.dumps({"se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                                                      "rows": n, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return

    if mode == "sens":
        out = {}
        f = f_stat(y, x)
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(y, x, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        xr = pd.Series(x).rank(pct=True).to_numpy()
        out["x_rank_variant"] = {"f_per10pct_rank": round(f_stat(y, xr), 4)}
        lo, hi = np.percentile(x, 20), np.percentile(x, 80)
        out["top20_vs_bottom20"] = {"f_bp_per_day": round(float(y[x >= hi].mean() - y[x <= lo].mean()), 4),
                                     "n_top": int((x >= hi).sum()), "n_bottom": int((x <= lo).sum()),
                                     "mean_top_bp": round(float(y[x >= hi].mean()), 2),
                                     "mean_bottom_bp": round(float(y[x <= lo].mean()), 2)}
        yrs = pd.to_datetime(dates).year.to_numpy()
        for lo_y, hi_y in ((1928, 1959), (1960, 1989), (1990, 2009), (2010, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(y[m], x[m]), 4)}
        dt = pd.to_datetime(dates)
        crisis = ((dt >= "1973-01-01") & (dt <= "1974-12-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(y[cm], x[cm]), 4)}
        first = pd.Timestamp(dates[0]); last = pd.Timestamp("2026-10-22")
        cl = sp[(sp["Date"] >= first) & (sp["Date"] <= last)]["Close"].to_numpy(float)
        out["bh_price"] = bh(cl)
        out["bh_price"]["window"] = [str(first.date()), str(last.date())]
        out["bh_total_return"] = bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    if mode == "selftest":
        f = f_stat(y, x)
        xm = x - x.mean(); ym = y - y.mean()
        b_direct = float((xm * ym).sum()) / float((xm * xm).sum())
        f_direct = 10.0 * b_direct
        yt = y.copy(); yt += 2.1 * x  # adding 2.1bp per 1%p -> f +21.0 per 10%p? no: slope +2.1 bp per %p -> f=10*2.1
        print(json.dumps({"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-12),
                          "toy_shift_delta_f": round(f_stat(yt, x) - f, 4),
                          "toy_expected": round(10.0 * 2.1, 4),
                          "rows": n, "first": str(dates[0].astype('datetime64[D]')), "last": str(dates[-1].astype('datetime64[D]')),
                          "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4)}, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps({"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-12),
                                                         "rows": n}, indent=1))
        return

    f = f_stat(y, x)
    v = boot(y, x, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(y[h], x[h]); h2 = f_stat(y[~h], x[~h])
    lo, hi = np.percentile(x, 20), np.percentile(x, 80)
    first = pd.Timestamp(dates[0]); last = pd.Timestamp("2026-10-22")
    cl = sp[(sp["Date"] >= first) & (sp["Date"] <= last)]["Close"].to_numpy(float)
    res = {"experiment": "e592_ac2_short_pattern", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "mean_y_bp": round(float(y.mean()), 2),
           "mean_top20_bp": round(float(y[x >= hi].mean()), 2),
           "mean_bottom20_bp": round(float(y[x <= lo].mean()), 2),
           "n_top20": int((x >= hi).sum()), "n_bottom20": int((x <= lo).sum()),
           "first": str(dates[0].astype('datetime64[D]')), "last_signal": str(dates[-1].astype('datetime64[D]')),
           "bh_price": bh(cl)}
    res["bh_total_return"] = bh_tr(pd.Timestamp("1988-01-04"), pd.Timestamp("2026-09-23"))
    res["verdict"] = ("규칙 1 — 단기 추세 지속" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
