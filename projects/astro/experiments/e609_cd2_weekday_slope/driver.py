"""e609 — Cd2 달력·요일: S&P 500 일별 수익이 주중이 진행될수록(월→금) 높아지는가.

w_t = 요일 번호 (월=0, 화=1, 수=2, 목=3, 금=4).
y_t = 10000·ln(Close_t/Close_{t-1}) bp/일 (S&P 500 가격지수).
f = OLS slope(y on w) bp/일 per 요일.
양수 = 주중이 진행될수록 높다(월요일이 가장 낮고 금요일이 가장 높다).
사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import datetime as dt
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"

START, END = "1928-01-03", "2026-10-22"
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED = 609001
DELTA = 1.50  # bp/day per weekday (검정력 확인 뒤 잠금)


def load():
    dates, closes = [], []
    with open(SP) as f:
        for r in csv.DictReader(f):
            dates.append(r["Date"])
            closes.append(float(r["Close"]))
    dates = np.array(dates)
    c = np.array(closes, float)
    y = np.full(len(c), np.nan)
    y[1:] = 10000.0 * np.log(c[1:] / c[:-1])
    keep = (dates >= START) & (dates <= END) & ~np.isnan(y)
    dates, y = dates[keep], y[keep]
    c = c[keep]
    w = np.array([dt.date(int(d[:4]), int(d[5:7]), int(d[8:10])).weekday() for d in dates])
    return dates, y, w, c


def slope(y, w):
    wd = w - w.mean()
    return float((wd * (y - y.mean())).sum() / (wd * wd).sum())


def boot_f(y, w, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(y[sel], w[sel])
    return out


def buy_hold(dates, close, d0, d1):
    m = (dates >= d0) & (dates <= d1)
    a_d, a_c = dates[m], close[m]
    if len(a_c) < 2:
        return None
    p0, p1 = a_c[0], a_c[-1]
    yrs = (np.datetime64(a_d[-1]) - np.datetime64(a_d[0])).astype(int) / 365.25
    peak, mdd = p0, 0.0
    for v in a_c:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {
        "multiple": round(float(p1 / p0), 4),
        "cagr_pct": round(float(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0)), 4),
        "mdd_pct": round(float(100.0 * mdd), 4),
        "window": [str(a_d[0]), str(a_d[-1])],
    }


def main(mode):
    dates, y, w, close = load()
    n = len(y)
    f = slope(y, w)
    if mode == "power":
        bs = boot_f(y, w, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        print(json.dumps({
            "rows": n, "first": str(dates[0]), "last": str(dates[-1]),
            "window_end": str(dates[-1]),
            "y_sd": round(float(y.std()), 4),
            "counts": {int(k): int((w == k).sum()) for k in range(5)},
            "se_400": round(se, 4), "mde": round(K_MDE * se, 4),
        }, indent=1))
        return
    if mode == "main":
        bs = boot_f(y, w, BLOCK, B, SEED)
        se = float(bs.std(ddof=1))
        mde = K_MDE * se
        p = float(np.mean(np.abs(bs - f) >= abs(f)))
        ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        mid_i = n // 2
        h1 = slope(y[:mid_i], w[:mid_i])
        h2 = slope(y[mid_i:], w[mid_i:])
        means = {int(k): round(float(y[w == k].mean()), 4) for k in range(5)}
        out = {
            "experiment": "e609_cd2_weekday_slope",
            "rows": n, "window": [str(dates[0]), str(dates[-1])],
            "window_end": str(dates[-1]),
            "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
            "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
            "half_split": str(dates[mid_i]),
            "half1": round(h1, 4), "half2": round(h2, 4),
            "weekday_means": means,
            "counts": {int(k): int((w == k).sum()) for k in range(5)},
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "bh": buy_hold(dates, close, START, END),
        }
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            bs = boot_f(y, w, blk, 1000, SEED)
            out[f"block{blk}"] = {
                "se": round(float(bs.std(ddof=1)), 4),
                "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4),
            }
        for sd in (609002, 609003):
            bs = boot_f(y, w, BLOCK, 1000, sd)
            out[f"seed{sd}"] = {
                "se": round(float(bs.std(ddof=1)), 4),
                "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4),
            }
        # 월요일 대 금요일 차이 (판정 밖 보조)
        out["mon_vs_fri"] = round(float(y[w == 4].mean() - y[w == 0].mean()), 4)
        # 요일별 평균
        for k in range(5):
            out[f"mean_w{k}"] = round(float(y[w == k].mean()), 4)
        # 구간별
        for name, a, b in (("1928_1959", "1928-01-01", "1959-12-31"),
                           ("1960_1989", "1960-01-01", "1989-12-31"),
                           ("1990_2009", "1990-01-01", "2009-12-31"),
                           ("2010_2026", "2010-01-01", "2026-12-31")):
            m = (dates >= a) & (dates <= b)
            out[name] = {"n": int(m.sum()), "f": round(slope(y[m], w[m]), 4)}
        cr = ((dates >= "2008-09-01") & (dates <= "2009-06-30")) | \
             ((dates >= "2020-02-01") & (dates <= "2020-06-30"))
        out["ex_crisis_f"] = round(slope(y[~cr], w[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        ok = []
        direct = float(np.polyfit(w.astype(float), y, 1)[0])
        ok.append(abs(direct - f) < 1e-9)
        ok.append(len(y) == len(dates) and len(np.unique(dates)) == len(dates))
        ok.append(str(dates[0]) == START and str(dates[-1]) == END)
        ok.append(np.isfinite(y).all())
        ok.append(abs((slope(y + 1.0 * w, w) - f) - 1.0) < 1e-9)
        print(json.dumps({"selftest_ok": [bool(x) for x in ok],
                          "all_ok": bool(all(ok)), "rows": n,
                          "first": str(dates[0]), "last": str(dates[-1]),
                          "counts": {int(k): int((w == k).sum()) for k in range(5)},
                          "toy_df": round(slope(y + 1.0 * w, w) - f, 6)}, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
