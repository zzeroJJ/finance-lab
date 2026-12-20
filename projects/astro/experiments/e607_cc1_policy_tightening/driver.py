"""e607 — Cc1 중앙은행: 연방기금 실효금리(DFF)의 12개월 변화(긴축 강도)가 클수록 다음 21거래일 S&P 500 총수익이 낮은가.

x_t = DFF_asof(t) - DFF_asof(t-252거래일)  (연방기금 실효금리 12개월 변화, %p).
y_t = 10000 * ln(SPTR_{t+21} / SPTR_t) / 21  (다음 21거래일 총수익의 일평균 bp/일).
f = slope(y on x) bp/일 per 1%p. 음수 = 긴축 강할수록 이후 수익 낮음.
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
DFF = ROOT / "data/raw/dff_fred_1d.csv"
SPTR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

HORIZON = 21
K_MDE = 2.8
BLOCK = 63
B = 2000
SEED = 607001
DELTA = 2.50  # bp/day per 1%p DFF 12-month change (locked in prereg after power run)


def read_dff(path):
    d, v = [], []
    with open(path) as f:
        for r in csv.DictReader(f):
            try:
                val = float(r["dff"])
            except (KeyError, TypeError, ValueError):
                continue
            d.append(r["date"])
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


def asof_series(sorted_dates, vals, query_dates):
    """마지막 관측일 <= query_date 인 값(달력일 as-of)."""
    out = []
    j = -1
    for q in query_dates:
        while j + 1 < len(sorted_dates) and sorted_dates[j + 1] <= q:
            j += 1
        out.append(vals[j] if j >= 0 else np.nan)
    return np.array(out, float)


def build_series(start_date="1990-01-02", horizon=HORIZON):
    dd, dv = read_dff(DFF)
    ds, sp = read_close(SPTR)
    # DFF는 날짜 오름차순 정렬돼 있으나 방어적으로 정렬
    order = np.argsort(np.array(dd))
    dd = [dd[i] for i in order]
    dv = dv[order]
    dates = [x for x in ds if x >= start_date]
    sp = np.array([s for d, s in zip(ds, sp) if d >= start_date], float)
    dff = asof_series(dd, dv, dates)
    n = len(dates)
    x, y, sig_dates, end_dates = [], [], [], []
    for t in range(252, n - horizon):
        x.append(dff[t] - dff[t - 252])
        y.append(10000.0 * np.log(sp[t + horizon] / sp[t]) / horizon)
        sig_dates.append(dates[t])
        end_dates.append(dates[t + horizon])
    return np.array(x), np.array(y), sig_dates, end_dates, dates, sp, dff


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
    x, y, sig_dates, end_dates, dates, sp, dff = build_series()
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
            "experiment": "e607_cc1_policy_tightening",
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
        subs = [("1991_1999", "1991-01-01", "1999-12-31"), ("2000_2009", "2000-01-01", "2009-12-31"),
                ("2010_2019", "2010-01-01", "2019-12-31"), ("2020_2026", "2020-01-01", "2026-12-31")]
        for name, a, b in subs:
            m = np.array([a <= d <= b for d in sig_dates])
            out[name] = {"n": int(m.sum()), "f": round(slope(x[m], y[m]), 4)}
        cr = np.array([("2008-09-01" <= d <= "2009-06-30") or ("2020-02-01" <= d <= "2020-06-30") for d in sig_dates])
        out["ex_crisis_f"] = round(slope(x[~cr], y[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        # 63-day horizon variant (같은 12m DFF 신호, 63거래일 결과)
        x2, y2, _, _, _, _, _ = build_series(horizon=63)
        out["horizon63_f"] = round(slope(x2, y2), 4)
        # 63-day DFF change variant (다른 신호 지평, 21일 결과)
        m = np.array([i + 252 < len(dates) and i + HORIZON < len(dates) for i in range(len(dates))])
        xs, ys = [], []
        for t in range(252, len(dates) - HORIZON):
            xs.append(dff[t] - dff[t - 63])
            ys.append(y[t - 252])
        out["x_lag63_f"] = round(slope(np.array(xs), np.array(ys)), 4)
        # level variant (DFF 수준 자체)
        xl, yl = [], []
        for t in range(252, len(dates) - HORIZON):
            xl.append(dff[t])
            yl.append(y[t - 252])
        out["x_level_f"] = round(slope(np.array(xl), np.array(yl)), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        xc = x - x.mean(); yc = y - y.mean()
        f2 = float((xc * yc).sum() / (xc * xc).sum())
        toy = slope(x, y + 0.5 * x)
        # 날짜 as-of 첫 신호 수동 확인
        first_d = sig_dates[0]
        first_x = float(x[0])
        print(json.dumps({
            "rows": n, "first": sig_dates[0], "last": sig_dates[-1], "window_end": end_dates[-1],
            "f_direct": round(f2, 4), "f_slope": round(f, 4), "match": abs(f2 - f) < 1e-12,
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "toy_inject_df": round(toy - f, 4),
            "first_signal_x": round(first_x, 4), "first_signal_date": first_d,
        }, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
