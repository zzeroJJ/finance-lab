"""e605 — Ab2 페어·유동성: 금/은(GLD·SLV) 로그 비율의 63일 이탈이 다음 21거래일 상대수익으로 되돌아오는가.

r_t = 100*ln(SLV_t / GLD_t) (%).
x_t = (r_t - mean(r_{t-62..t})) / 10  (10%p 이탈 단위).
y_t = r_{t+21} - r_t  (다음 21거래일 은-금 상대 로그수익, %p).
f = slope(y on x) %p per 10%p. 음수 = 평균회귀(비싼 쪽이 뒤처짐).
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
GLD = ROOT / "data/raw/gld_yahoo_1d.csv"
SLV = ROOT / "data/raw/slv_yahoo_1d.csv"
SPTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

HORIZON = 21
LOOKBACK = 63
K_MDE = 2.8
BLOCK = 63
B = 2000
SEED = 605001
DELTA = 2.50  # %p per 10%p over 21 days (locked in prereg after power run)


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
    dg, cg = read_close(GLD)
    ds, cs = read_close(SLV)
    mg = dict(zip(dg, cg))
    ms = dict(zip(ds, cs))
    common = sorted(set(mg) & set(ms))
    g = np.array([mg[x] for x in common], float)
    s = np.array([ms[x] for x in common], float)
    ratio = 100.0 * np.log(s / g)
    n = len(common)
    x, y, idx = [], [], []
    for t in range(LOOKBACK - 1, n - HORIZON):
        seg = ratio[t - LOOKBACK + 1:t + 1]
        xt = (ratio[t] - seg.mean()) / 10.0
        yt = ratio[t + HORIZON] - ratio[t]
        idx.append(t)
        x.append(xt)
        y.append(yt)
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
        # halves by calendar midpoint of signal dates
        mid_date = sig_dates[n // 2]
        i1 = np.array([d < mid_date for d in sig_dates])
        h1, h2 = slope(x[i1], y[i1]), slope(x[~i1], y[~i1])
        q20, q80 = np.quantile(x, [0.2, 0.8])
        top = y[x >= q80]
        bot = y[x <= q20]
        out = {
            "experiment": "e605_ab2_gold_silver_pair",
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
        # rank variant
        rx = np.argsort(np.argsort(x)).astype(float)
        out["rank_f"] = round(slope(rx, y), 4)
        # z-score variant (per 1 SD)
        zx = (x - x.mean()) / x.std()
        out["z_f_per_sd"] = round(slope(zx, y), 4)
        # subperiods
        subs = [("2006_2012", "2006-01-01", "2012-12-31"), ("2013_2019", "2013-01-01", "2019-12-31"),
                ("2020_2026", "2020-01-01", "2026-12-31")]
        for name, a, b in subs:
            m = np.array([a <= d <= b for d in sig_dates])
            out[name] = {"n": int(m.sum()), "f": round(slope(x[m], y[m]), 4)}
        # crisis exclusion
        cr = np.array([("2008-09-01" <= d <= "2009-06-30") or ("2020-02-01" <= d <= "2020-06-30") for d in sig_dates])
        out["ex_crisis_f"] = round(slope(x[~cr], y[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        # 126d lookback variant
        dg, cg = read_close(GLD); ds, cs = read_close(SLV)
        mg = dict(zip(dg, cg)); ms = dict(zip(ds, cs))
        common = sorted(set(mg) & set(ms))
        ratio = 100.0 * np.log(np.array([ms[d] for d in common]) / np.array([mg[d] for d in common]))
        x2, y2 = [], []
        for t in range(125, len(common) - HORIZON):
            seg = ratio[t - 125:t + 1]
            x2.append((ratio[t] - seg.mean()) / 10.0)
            y2.append(ratio[t + HORIZON] - ratio[t])
        out["lookback126_f"] = round(slope(np.array(x2), np.array(y2)), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        # (a) direct recompute
        xc = x - x.mean(); yc = y - y.mean()
        f2 = float((xc * yc).sum() / (xc * xc).sum())
        # (b) data checks
        # (c) toy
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
