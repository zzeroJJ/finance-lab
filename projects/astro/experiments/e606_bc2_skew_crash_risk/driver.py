"""e606 — Bc2 함정·무력: CBOE SKEW 지수(꼬리 위험 내재 가격)가 높을수록 다음 21거래일 S&P 500 수익이 낮은가.

x_t = SKEW_t / 10  (SKEW 10포인트 단위).
y_t = 10000 * ln(SPTR_{t+21} / SPTR_t) / 21  (다음 21거래일 총수익의 일평균 bp/일).
f = slope(y on x) bp/일 per 10 SKEW 포인트. 음수 = SKEW 높을수록 이후 수익 낮음.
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
SKEW = ROOT / "data/raw/skew_cboe_1d.csv"
SPTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

HORIZON = 21
K_MDE = 2.8
BLOCK = 63
B = 2000
SEED = 606001
DELTA = 2.50  # bp/day per 10 SKEW points (locked in prereg after power run)


def read_skew(path):
    d, v = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                mm, dd, yy = r["DATE"].split("/")
                val = float(r["SKEW"])
            except (KeyError, TypeError, ValueError):
                continue
            d.append(f"{yy}-{mm}-{dd}")
            v.append(val)
    return d, np.array(v, float)


def read_close(path):
    d, c = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                v = float(r["adjclose"])
            except (KeyError, TypeError, ValueError):
                continue
            d.append(r["date"])
            c.append(v)
    return d, np.array(c, float)


def load_pair():
    dsk, vsk = read_skew(SKEW)
    ds, cs = read_close(SPTR)
    msk = dict(zip(dsk, vsk))
    ms = dict(zip(ds, cs))
    common = sorted(set(msk) & set(ms))
    sk = np.array([msk[x] for x in common], float)
    sp = np.array([ms[x] for x in common], float)
    n = len(common)
    x, y, idx = [], [], []
    for t in range(0, n - HORIZON):
        x.append(sk[t] / 10.0)
        y.append(10000.0 * np.log(sp[t + HORIZON] / sp[t]) / HORIZON)
        idx.append(t)
    return np.array(x), np.array(y), [common[i] for i in idx], [common[i + HORIZON] for i in idx]


def slope(x, y):
    xc = x - x.mean()
    den = (xc * xc).sum()
    if den <= 0:
        return float("nan")
    return float((xc * (y - y.mean())).sum() / den)


def boot_slopes(x, y, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(x)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(x[sel], y[sel])
    return out


def boot_stat(x, y, block, b, seed, f):
    bs = boot_slopes(x, y, block, b, seed)
    se = float(bs.std(ddof=1))
    p = float(np.mean(np.abs(bs - f) >= abs(f)))
    ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
    return se, p, ci


def buy_hold(d0, d1):
    d, c = read_close(SPTR)
    a = [(di, ci) for di, ci in zip(d, c) if d0 <= di <= d1]
    if len(a) < 2:
        return None
    p0, p1 = a[0][1], a[-1][1]
    yrs = (np.datetime64(a[-1][0]) - np.datetime64(a[0][0])).astype(int) / 365.25
    peak = p0
    mdd = 0.0
    for _, v in a:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {
        "multiple": round(p1 / p0, 4),
        "cagr_pct": round(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0), 4),
        "mdd_pct": round(100.0 * mdd, 4),
        "window": [a[0][0], a[-1][0]],
    }


def main(mode):
    x, y, sig_dates, end_dates = load_pair()
    n = len(x)
    if mode == "power":
        bs = boot_slopes(x, y, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        print(json.dumps({
            "rows": n, "se_400": round(se, 4), "mde": round(K_MDE * se, 4),
            "first_signal": sig_dates[0], "last_signal": sig_dates[-1],
            "window_end": end_dates[-1],
            "x_sd": round(float(x.std()), 4), "y_sd": round(float(y.std()), 4),
        }, indent=1))
        return
    f = slope(x, y)
    if mode == "main":
        se, p, ci = boot_stat(x, y, BLOCK, B, SEED, f)
        mde = K_MDE * se
        mid_date = sig_dates[n // 2]
        i1 = np.array([d < mid_date for d in sig_dates])
        h1, h2 = slope(x[i1], y[i1]), slope(x[~i1], y[~i1])
        q20, q80 = np.quantile(x, [0.2, 0.8])
        top = y[x >= q80]
        bot = y[x <= q20]
        out = {
            "experiment": "e606_bc2_skew_crash_risk",
            "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
            "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
            "half_split": mid_date, "half1": round(h1, 4), "half2": round(h2, 4),
            "mean_x": round(float(x.mean()), 4), "mean_y": round(float(y.mean()), 4),
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "n_top20": int(len(top)), "mean_top20": round(float(top.mean()), 4),
            "n_bottom20": int(len(bot)), "mean_bottom20": round(float(bot.mean()), 4),
            "first_signal": sig_dates[0], "last_signal": sig_dates[-1],
            "window_end": end_dates[-1],
            "bh_total_return": buy_hold(sig_dates[0], end_dates[-1]),
        }
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            se, p, _ = boot_stat(x, y, blk, 1000, SEED, f)
            out[f"block{blk}"] = {"se": round(se, 4), "p": round(p, 4)}
        rx = np.argsort(np.argsort(x)).astype(float)
        out["rank_f"] = round(slope(rx, y), 4)
        zx = (x - x.mean()) / x.std()
        out["z_f_per_sd"] = round(slope(zx, y), 4)
        subs = [("1990_1999", "1990-01-01", "1999-12-31"), ("2000_2009", "2000-01-01", "2009-12-31"),
                ("2010_2019", "2010-01-01", "2019-12-31"), ("2020_2026", "2020-01-01", "2026-12-31")]
        for name, a, b in subs:
            m = np.array([a <= d <= b for d in sig_dates])
            out[name] = {"n": int(m.sum()), "f": round(slope(x[m], y[m]), 4)}
        cr = np.array([("2008-09-01" <= d <= "2009-06-30") or ("2020-02-01" <= d <= "2020-06-30") for d in sig_dates])
        out["ex_crisis_f"] = round(slope(x[~cr], y[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        # 63-day horizon variant
        dsk, vsk = read_skew(SKEW)
        ds, cs = read_close(SPTR)
        msk = dict(zip(dsk, vsk)); ms = dict(zip(ds, cs))
        common = sorted(set(msk) & set(ms))
        sk = np.array([msk[d] for d in common]); sp = np.array([ms[d] for d in common])
        x2, y2 = [], []
        for t in range(0, len(common) - 63):
            x2.append(sk[t] / 10.0)
            y2.append(10000.0 * np.log(sp[t + 63] / sp[t]) / 63.0)
        out["horizon63_f"] = round(slope(np.array(x2), np.array(y2)), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        xc = x - x.mean(); yc = y - y.mean()
        f2 = float((xc * yc).sum() / (xc * xc).sum())
        toy = slope(x, y + 0.5 * x)
        print(json.dumps({
            "rows": n, "first": sig_dates[0], "last": sig_dates[-1], "window_end": end_dates[-1],
            "f_direct": round(f2, 4), "f_slope": round(f, 4), "match": abs(f2 - f) < 1e-12,
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "toy_inject_df": round(toy - f, 4),
        }, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
