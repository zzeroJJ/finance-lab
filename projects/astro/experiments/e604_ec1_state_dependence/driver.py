"""e604 — Ec1 상태의존 추정: 10년 금리 12개월 변화가 클수록(오를수록) 그 달 말 주식-채권 63일 상관이 높은가.

x_m = DGS10(월말 m) - DGS10(월말 m-12개월) (%p).
y_m = 월말 m까지 63거래일 일별 S&P 500 로그수익과 합성 10년물 일별 총수익의 피어슨 상관.
합성 10년물 일별 총수익 rb_i = 100*(y10_{i-1}/252 - 8.0*(y10_i - y10_{i-1})) bp (e475·e594 규약).
f = slope(y on x) 상관 단위 per 1%p. 양수 = 금리 오른 국면에 주식-채권 상관이 더 높다.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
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

START, END = "1963-04-30", "2026-09-30"
HALF = "1994-01-01"
DUR = 8.0
K_MDE, BLOCK, B = 2.8, 12, 2000
SEED_B = 604001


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
    m0 = (cal >= np.datetime64("1962-01-02", "D").astype("int64"))
    m1 = (cal <= np.datetime64("2026-10-22", "D").astype("int64"))
    cal, cl = cal[m0 & m1], cl[m0 & m1]
    y10, stale = asof(cal, *read_series(DGS_PATH, "DGS10"))
    n = len(cal)
    rs = np.full(n, np.nan)
    rs[1:] = 1e4 * np.log(cl[1:] / cl[:-1])
    rb = np.full(n, np.nan)
    rb[1:] = 100.0 * (y10[:-1] / 252.0 - DUR * (y10[1:] - y10[:-1]))
    corr = np.full(n, np.nan)
    for i in range(63, n):
        a = rs[i - 62:i + 1]; b = rb[i - 62:i + 1]
        if np.isfinite(a).all() and np.isfinite(b).all() and a.std() > 0 and b.std() > 0:
            corr[i] = float(np.corrcoef(a, b)[0, 1])
    dt = pd.to_datetime(cal, unit="D")
    months = pd.PeriodIndex(dt, freq="M")
    # last trading day index per month
    last_idx = []
    for k in range(len(cal)):
        if k == len(cal) - 1 or months[k] != months[k + 1]:
            last_idx.append(k)
    last_idx = np.array(last_idx)
    mdates = cal[last_idx]
    mcorr = corr[last_idx]
    my10 = y10[last_idx]
    x = np.full(len(last_idx), np.nan)
    x[12:] = my10[12:] - my10[:-12]
    ds = np.datetime64(START, "D").astype("int64"); de = np.datetime64(END, "D").astype("int64")
    keep = (mdates >= ds) & (mdates <= de) & np.isfinite(mcorr) & np.isfinite(x)
    return mdates[keep], mcorr[keep], x[keep], cal, cl, rs, rb, y10, stale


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
    out = bh(c[m])
    out["window"] = [start, end]
    return out


def main(mode="main"):
    dates, y, x, cal, cl, rs, rb, y10, stale = load()
    n = len(y)
    if mode == "power":
        v = boot(y, x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e604_ec1_state_dependence", "rows": n,
               "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
               "sd_y": round(float(y.std(ddof=1)), 4), "sd_x": round(float(x.std(ddof=1)), 4),
               "se_boot400": round(se, 5), "mde": round(K_MDE * se, 5),
               "max_stale_dgs10": float(stale.max())}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "selftest":
        f = f_stat(y, x)
        xm = x - x.mean(); ym = y - y.mean()
        b_direct = float((xm * ym).sum()) / float((xm * xm).sum())
        yt = y + 0.5 * x
        out = {"direct_f": round(f, 5), "match": bool(abs(f - b_direct) < 1e-12),
               "toy_shift_delta_f": round(f_stat(yt, x) - f, 5), "toy_expected": 0.5,
               "rows": n, "first": str(dates[0].astype("datetime64[D]")),
               "last": str(dates[-1].astype("datetime64[D]")),
               "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
               "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
               "rho1_rs": round(float(np.corrcoef(rs[1:-1], rs[2:])[0, 1]), 4),
               "rho1_rb": round(float(np.corrcoef(rb[1:-1], rb[2:])[0, 1]), 4)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "sens":
        out = {}
        f = f_stat(y, x)
        for blk, sd in ((6, SEED_B + 1), (24, SEED_B + 2), (36, SEED_B + 3), (12, SEED_B + 4)):
            v = boot(y, x, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 5),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        xr = pd.Series(x).rank(pct=True).to_numpy()
        out["x_rank_variant"] = {"f_rank": round(f_stat(y, xr), 5)}
        lo, hi = np.percentile(x, 20), np.percentile(x, 80)
        out["top20_vs_bottom20"] = {"f_corr": round(float(y[x >= hi].mean() - y[x <= lo].mean()), 4),
                                     "n_top": int((x >= hi).sum()), "n_bottom": int((x <= lo).sum()),
                                     "mean_top": round(float(y[x >= hi].mean()), 4),
                                     "mean_bottom": round(float(y[x <= lo].mean()), 4)}
        yrs = pd.to_datetime(dates, unit="D").year.to_numpy()
        for lo_y, hi_y in ((1963, 1989), (1990, 2009), (2010, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(y[m], x[m]), 5)}
        dt = pd.to_datetime(dates, unit="D")
        crisis = ((dt >= "1973-01-01") & (dt <= "1974-12-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(y[cm], x[cm]), 5)}
        first = int(np.datetime64("1962-01-02", "D").astype("int64"))
        last = int(np.datetime64("2026-10-22", "D").astype("int64"))
        outc = bh(cl[(cal >= first) & (cal <= last)])
        outc["window"] = ["1962-01-02", "2026-10-22"]
        out["bh_price"] = outc
        out["bh_total_return"] = bh_tr("1988-01-04", "2026-09-23")
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    DELTA = float(json.loads((D / "delta.json").read_text())["delta"])
    f = f_stat(y, x)
    v = boot(y, x, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF, "D").astype("int64")
    h1 = f_stat(y[h], x[h]); h2 = f_stat(y[~h], x[~h])
    lo, hi = np.percentile(x, 20), np.percentile(x, 80)
    first = int(np.datetime64("1962-01-02", "D").astype("int64"))
    last = int(np.datetime64("2026-10-22", "D").astype("int64"))
    outc = bh(cl[(cal >= first) & (cal <= last)])
    outc["window"] = ["1962-01-02", "2026-10-22"]
    res = {"experiment": "e604_ec1_state_dependence", "rows": n, "f": round(f, 5), "se": round(se, 5),
           "mde": round(K_MDE * se, 5), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 5), round(float(np.percentile(v, 97.5)), 5)],
           "half1": round(h1, 5), "half2": round(h2, 5),
           "mean_y": round(float(y.mean()), 4), "mean_x_pp": round(float(x.mean()), 3),
           "mean_top20": round(float(y[x >= hi].mean()), 4),
           "mean_bottom20": round(float(y[x <= lo].mean()), 4),
           "n_top20": int((x >= hi).sum()), "n_bottom20": int((x <= lo).sum()),
           "first": str(dates[0].astype("datetime64[D]")), "last": str(dates[-1].astype("datetime64[D]")),
           "bh_price": outc, "bh_total_return": bh_tr("1988-01-04", "2026-09-23")}
    if f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        res["verdict"] = "규칙 1 — 금리 오른 국면에 주식-채권 상관이 높다"
    elif abs(f) < DELTA and K_MDE * se <= DELTA:
        res["verdict"] = "규칙 2 — 차이 없음"
    elif f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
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
