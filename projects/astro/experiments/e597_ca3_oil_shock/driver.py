"""e597 — Ca3 충격 반응: 지난 21거래일 유가 급등(브렌트 로그수익)이 클수록 다음 21거래일 S&P 500 수익이 낮은가.

x_t = 100*ln(B_t/B_{t-21}) (%p) = 지난 21거래일 브렌트유 로그수익(FRED DCOILBRENTEU asof).
y_t = mean(1e4*ln(C_{t+i+1}/C_{t+i}) for i=0..20) bp/일 = 다음 21거래일 평균 일별 S&P 500 로그수익.
f = slope(y on x) bp/일 per 10%p. 음수 = 유가 급등 뒤 주식 수익이 낮다.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP_PATH = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
TR_PATH = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
BRENT_PATH = ROOT / "data/raw/brent_fred_1d_20261113.csv"

START, END = "1987-06-18", "2026-09-23"
HALF = "2007-01-02"
DELTA = None  # power 후 잠근다
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 597001


def read_dates_close(path, dcol, ccol):
    d, c = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                v = float(r[ccol])
            except (KeyError, TypeError, ValueError):
                continue
            d.append(r[dcol]); c.append(v)
    return np.array(d, dtype="datetime64[D]").astype("int64"), np.array(c, float)


def read_series(path, col):
    d, v = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            s = r.get(col)
            if s in ("", ".", None):
                continue
            d.append(r["observation_date"]); v.append(float(s))
    return np.array(d, dtype="datetime64[D]").astype("int64"), np.array(v, float)


def asof(dates, sd, sv):
    idx = np.searchsorted(sd, dates, side="right") - 1
    idx = np.clip(idx, 0, len(sd) - 1)
    return sv[idx], (dates - sd[idx]).astype(float)


def load():
    cal, cl = read_dates_close(SP_PATH, "Date", "Close")
    m = (cal >= np.datetime64("1987-05-20", "D").astype("int64")) & (cal <= np.datetime64("2026-10-22", "D").astype("int64"))
    cal, cl = cal[m], cl[m]
    br, stale = asof(cal, *read_series(BRENT_PATH, "DCOILBRENTEU"))
    n = len(cal)
    y = np.full(n, np.nan)
    for i in range(n - 21):
        r = 1e4 * np.log(cl[i + 1:i + 22] / cl[i:i + 21])
        y[i] = r.mean()
    x = np.full(n, np.nan)
    x[21:] = 100.0 * np.log(br[21:] / br[:-21])
    keep = (cal >= np.datetime64(START, "D").astype("int64")) & (cal <= np.datetime64(END, "D").astype("int64")) & np.isfinite(y) & np.isfinite(x)
    dates, y, x = cal[keep], y[keep], x[keep]
    st = stale[keep]
    return dates, y, x, cal, cl, st, br, stale


def f_stat(y, x):
    xm = x - x.mean(); ym = y - y.mean()
    vx = float((xm * xm).sum())
    if vx <= 0:
        return np.nan
    return float((xm * ym).sum()) / vx * 10.0  # per 10%p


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
    tr = read_dates_close(TR_PATH, "date", "adjclose")
    d, c = tr
    m = (d >= np.datetime64(start, "D").astype("int64")) & (d <= np.datetime64(end, "D").astype("int64"))
    out = bh(c[m])
    out["window"] = [start, end]
    return out


def main(mode="main"):
    dates, y, x, cal, cl, st, br, stale = load()
    n = len(y)
    if mode == "power":
        v = boot(y, x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e597_ca3_oil_shock", "rows": n,
                          "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "max_stale_brent": float(st.max()),
                          "feasible_against_suggested_delta": None}, indent=1))
        (D / "power_out.txt").write_text(json.dumps({"se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                                                      "rows": n}, indent=1))
        return

    if mode == "sens":
        out = {}
        f = f_stat(y, x)
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(y, x, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        xr = __import__("pandas").Series(x).rank(pct=True).to_numpy()
        out["x_rank_variant"] = {"f_rank": round(f_stat(y, xr), 4)}
        lo, hi = np.percentile(x, 20), np.percentile(x, 80)
        out["top20_vs_bottom20"] = {"f_bp_per_day": round(float(y[x >= hi].mean() - y[x <= lo].mean()), 4),
                                     "n_top": int((x >= hi).sum()), "n_bottom": int((x <= lo).sum()),
                                     "mean_top_bp": round(float(y[x >= hi].mean()), 2),
                                     "mean_bottom_bp": round(float(y[x <= lo].mean()), 2)}
        yrs = __import__("pandas").to_datetime(dates, unit="D").year.to_numpy()
        for lo_y, hi_y in ((1987, 1999), (2000, 2012), (2013, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(y[m], x[m]), 4)}
        dt = __import__("pandas").to_datetime(dates, unit="D")
        crisis = ((dt >= "1990-07-01") & (dt <= "1990-10-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(y[cm], x[cm]), 4)}
        first = int(np.datetime64("1987-05-20", "D").astype("int64"))
        last = int(np.datetime64("2026-10-22", "D").astype("int64"))
        outc = bh(cl[(cal >= first) & (cal <= last)])
        outc["window"] = ["1987-05-20", "2026-10-22"]
        out["bh_price"] = outc
        out["bh_total_return"] = bh_tr("1988-01-04", "2026-09-23")
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    if mode == "selftest":
        f = f_stat(y, x)
        xm = x - x.mean(); ym = y - y.mean()
        b_direct = float((xm * ym).sum()) / float((xm * xm).sum()) * 10.0
        yt = y + 0.5 * (x / 10.0)   # slope +0.5 bp/day per 10%p
        print(json.dumps({"direct_f": round(f, 4), "match": bool(abs(f - b_direct) < 1e-12),
                          "toy_shift_delta_f": round(f_stat(yt, x) - f, 4), "toy_expected": 0.5,
                          "rows": n, "first": str(dates[0].astype('datetime64[D]')), "last": str(dates[-1].astype('datetime64[D]')),
                          "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
                          "y_mean_bp": round(float(y.mean()), 4),
                          "rho1_y": round(float(np.corrcoef(y[:-1], y[1:])[0, 1]), 4)}, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps({"direct_f": round(f, 4), "match": bool(abs(f - b_direct) < 1e-12), "rows": n}, indent=1))
        return

    global DELTA
    if DELTA is None:
        DELTA = float(json.loads((D / "delta.json").read_text())["delta"])
    f = f_stat(y, x)
    v = boot(y, x, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF, "D").astype("int64")
    h1 = f_stat(y[h], x[h]); h2 = f_stat(y[~h], x[~h])
    lo, hi = np.percentile(x, 20), np.percentile(x, 80)
    first = int(np.datetime64("1987-05-20", "D").astype("int64"))
    last = int(np.datetime64("2026-10-22", "D").astype("int64"))
    outc = bh(cl[(cal >= first) & (cal <= last)])
    outc["window"] = ["1987-05-20", "2026-10-22"]
    res = {"experiment": "e597_ca3_oil_shock", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "mean_y_bp": round(float(y.mean()), 2), "mean_x_pct": round(float(x.mean()), 3),
           "mean_top20_bp": round(float(y[x >= hi].mean()), 2),
           "mean_bottom20_bp": round(float(y[x <= lo].mean()), 2),
           "n_top20": int((x >= hi).sum()), "n_bottom20": int((x <= lo).sum()),
           "first": str(dates[0].astype('datetime64[D]')), "last_signal": str(dates[-1].astype('datetime64[D]')),
           "bh_price": outc, "bh_total_return": bh_tr("1988-01-04", "2026-09-23")}
    if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        res["verdict"] = "규칙 1 — 유가 급등 뒤 주식 수익 낮음"
    elif abs(f) < DELTA and K_MDE * se <= DELTA:
        res["verdict"] = "규칙 2 — 차이 없음"
    elif f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        res["verdict"] = "규칙 3 — 반대"
    elif K_MDE * se > DELTA:
        res["verdict"] = "검정력 폐기 — 판정 없음"
    else:
        res["verdict"] = "규칙 4 — 그 밖"
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
