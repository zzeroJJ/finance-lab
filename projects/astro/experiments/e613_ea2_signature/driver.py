"""e613 — Ea2 머신러닝·시그니처: S&P500과 10년 국채 수익 경로의 리드-래그 시그니처(Lévy area)가
다음 21거래일 S&P500 수익을 예측하는가.

일별 주식 로그수익 r_e(가격지수, bp)와 합성 10년 국채 총수익 r_b(bp, DGS10 듀레이션 8.0)를
각각 직전 252일 표준편차로 표준화한 뒤, 최근 21거래일 경로의 ordered level-2 signature 차이
A_t = 0.5 * sum_{i<j} (dx_i dy_j - dy_i dx_j) = 0.5*(S^{x,y}-S^{y,x})를 계산한다.
x_t = A_t / 직전 252거래일 A 표준편차(당일 제외), y_t = 다음 21거래일 S&P500 일평균 로그수익(bp/일).
f = slope(y on x), bp/일 per 1SD 시그니처. 양수 = 시그니처가 클수록 다음 수익 높다.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP_PATH = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
TR_PATH = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
DGS_PATH = ROOT / "data/raw/DGS10.csv"

START, END = "1964-01-02", "2026-09-23"
HALF = "1995-01-01"
H = 21
DUR = 8.0
DELTA = None  # power 후 잠근다
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 613001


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
    m = (cal >= np.datetime64("1962-01-02", "D").astype("int64")) & (cal <= np.datetime64("2026-10-22", "D").astype("int64"))
    cal, cl = cal[m], cl[m]
    y10, _ = asof(cal, *read_series(DGS_PATH, "DGS10"))
    yp = np.r_[y10[0], y10[:-1]]
    rb = 100.0 * (yp / 252.0 - DUR * (y10 - yp))
    rb[0] = np.nan
    re = np.full(len(cl), np.nan)
    re[1:] = 1e4 * np.log(cl[1:] / cl[:-1])

    se = pd.Series(re).rolling(252, min_periods=252).std(ddof=1).to_numpy()
    sb = pd.Series(rb).rolling(252, min_periods=252).std(ddof=1).to_numpy()
    ze = np.where(np.isfinite(se) & (se > 0), re / se, np.nan)
    zb = np.where(np.isfinite(sb) & (sb > 0), rb / sb, np.nan)

    n = len(cal)
    A = np.full(n, np.nan)
    for t in range(20, n):
        xe = ze[t - 20:t + 1]
        xb = zb[t - 20:t + 1]
        if not (np.isfinite(xe).all() and np.isfinite(xb).all()):
            continue
        # prefix sums through j-1
        px = np.r_[0.0, np.cumsum(xe)[:-1]]
        py = np.r_[0.0, np.cumsum(xb)[:-1]]
        A[t] = 0.5 * float(np.sum(xb * px - xe * py))
    sA = pd.Series(A).shift(1).rolling(252, min_periods=252).std(ddof=1).to_numpy()
    xall = np.where(np.isfinite(sA) & (sA > 0), A / sA, np.nan)
    yall = np.full(n, np.nan)
    for t in range(n - H):
        yall[t] = 1e4 * (np.log(cl[t + H] / cl[t]) / H)
    keep = ((cal >= np.datetime64(START, "D").astype("int64")) &
            (cal <= np.datetime64(END, "D").astype("int64")) &
            np.isfinite(xall) & np.isfinite(yall))
    dates, x, y = cal[keep], xall[keep].astype(float), yall[keep].astype(float)
    return dates, x, y, cal, cl


def f_stat(y, x):
    xm = x - x.mean(); ym = y - y.mean()
    vx = float((xm * xm).sum())
    if vx <= 0:
        return np.nan
    return float((xm * ym).sum()) / vx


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
    d, c = read_dates_close(TR_PATH, "date", "adjclose")
    m = (d >= np.datetime64(start, "D").astype("int64")) & (d <= np.datetime64(end, "D").astype("int64"))
    out = bh(c[m]); out["window"] = [start, end]
    return out


def main(mode="main"):
    dates, x, y, cal, cl = load()
    n = len(y)
    if mode == "power":
        v = boot(y, x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e613_ea2_signature", "rows": n,
               "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
               "feasible_against_suggested_delta": None}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "sens":
        out = {}
        f = f_stat(y, x)
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(y, x, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        xr = pd.Series(x).rank(pct=True).to_numpy()
        out["x_rank_variant"] = {"f_rank": round(f_stat(y, xr), 4)}
        lo, hi = np.percentile(x, 20), np.percentile(x, 80)
        out["top20_vs_bottom20"] = {"f_bp_per_day": round(float(y[x >= hi].mean() - y[x <= lo].mean()), 4),
                                     "n_top": int((x >= hi).sum()), "n_bottom": int((x <= lo).sum()),
                                     "mean_top_bp": round(float(y[x >= hi].mean()), 2),
                                     "mean_bottom_bp": round(float(y[x <= lo].mean()), 2)}
        yrs = pd.to_datetime(dates, unit="D").year.to_numpy()
        for lo_y, hi_y in ((1964, 1979), (1980, 1999), (2000, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(y[m], x[m]), 4), "n": int(m.sum())}
        dt = pd.to_datetime(dates, unit="D")
        crisis = (((dt >= "1973-01-01") & (dt <= "1974-12-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30")))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(y[cm], x[cm]), 4)}
        first = int(np.datetime64("1964-01-02", "D").astype("int64"))
        last = int(np.datetime64("2026-10-22", "D").astype("int64"))
        outc = bh(cl[(cal >= first) & (cal <= last)])
        outc["window"] = ["1964-01-02", "2026-10-22"]
        out["bh_price"] = outc
        out["bh_total_return"] = bh_tr("1988-01-04", "2026-10-22")
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        f = f_stat(y, x)
        xm = x - x.mean(); ym = y - y.mean()
        b_direct = float((xm * ym).sum()) / float((xm * xm).sum())
        yt = y + 0.5 * x
        xe = np.array([1.0, 0.0]); xb = np.array([0.0, 1.0])
        px = np.r_[0.0, np.cumsum(xe)[:-1]]; py = np.r_[0.0, np.cumsum(xb)[:-1]]
        toyA = 0.5 * float(np.sum(xb * px - xe * py))
        out = {"direct_f": round(f, 4), "match": bool(abs(f - b_direct) < 1e-12),
               "toy_shift_delta_f": round(f_stat(yt, x) - f, 4), "toy_expected": 0.5,
               "toy_area_equity_leads": round(toyA, 4),
               "rows": n, "first": str(dates[0].astype("datetime64[D]")), "last": str(dates[-1].astype("datetime64[D]")),
               "x_mean": round(float(x.mean()), 4), "x_sd": round(float(x.std(ddof=1)), 4),
               "y_mean_bp": round(float(y.mean()), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    # main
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
    first = int(np.datetime64("1964-01-02", "D").astype("int64"))
    last = int(np.datetime64("2026-10-22", "D").astype("int64"))
    outc = bh(cl[(cal >= first) & (cal <= last)])
    outc["window"] = ["1964-01-02", "2026-10-22"]
    res = {"experiment": "e613_ea2_signature", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "n_top20": int((x >= hi).sum()), "n_bottom20": int((x <= lo).sum()),
           "mean_y_top20_bp": round(float(y[x >= hi].mean()), 2),
           "mean_y_bottom20_bp": round(float(y[x <= lo].mean()), 2),
           "first_signal": str(dates[0].astype("datetime64[D]")), "last_signal": str(dates[-1].astype("datetime64[D]")),
           "window_end": "2026-10-22",
           "bh_price": outc,
           "bh_total_return": bh_tr("1988-01-04", "2026-10-22")}
    res["verdict"] = ("규칙 1 — 양의 예측력" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 음의 예측력" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
