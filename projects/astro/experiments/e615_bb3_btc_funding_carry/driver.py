"""e615 — Bb3 캐리 · 롤수익 > 크립토 캐리: BTC 무기한 펀딩비(일별 연환산, 직전 21일 평균)가
높을수록(롱 쏠림) 다음 21거래일 BTCUSDT 현물 수익이 낮은가.

x_t = 직전 21일(당일 포함) 일별 펀딩 합계의 연환산(%/년) 평균. 일별 펀딩 = 당일 8시간 펀딩 rate 합.
y_t = 10000 * ln(C_{t+21} / C_t) / 21, bp/일.
f = slope(y on x), bp/일 per 1 %/년 펀딩. 음수 = 펀딩 높을수록 다음 수익 낮다(가설 방향).

사용: python3 driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
BTC = ROOT / "data/raw/btcusdt_binance_1d.csv"
FUND = ROOT / "data/raw/btcusdt_funding.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

LOOKBACK, HORIZON = 21, 21
DELTA = None  # power 후 잠근다
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 615001


def load_btc():
    d, c = [], []
    with open(BTC) as f:
        for r in csv.DictReader(f):
            d.append(r["date"]); c.append(float(r["close"]))
    return d, np.array(c, float)


def load_fund_daily():
    s = {}
    with open(FUND) as f:
        for r in csv.DictReader(f):
            day = r["dt"][:10]
            s[day] = s.get(day, 0.0) + float(r["rate"])
    return {k: 100.0 * 365.0 * v for k, v in s.items()}


def build(lookback=LOOKBACK, horizon=HORIZON):
    d, c = load_btc()
    fd = load_fund_daily()
    arr = np.array([fd.get(day, np.nan) for day in d], float)
    x, y, sig, end = [], [], [], []
    for t in range(lookback - 1, len(d) - horizon):
        w = arr[t - lookback + 1:t + 1]
        if not np.all(np.isfinite(w)):
            continue
        x.append(float(w.mean()))
        y.append(10000.0 * np.log(c[t + horizon] / c[t]) / horizon)
        sig.append(d[t]); end.append(d[t + horizon])
    return np.array(x), np.array(y), sig, end, d, c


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


def buy_hold(d, c, d0, d1):
    a = [(di, ci) for di, ci in zip(d, c) if d0 <= di <= d1]
    if len(a) < 2:
        return None
    p0, p1 = a[0][1], a[-1][1]
    yrs = (np.datetime64(a[-1][0]) - np.datetime64(a[0][0])).astype(int) / 365.25
    peak, mdd = p0, 0.0
    for _, v in a:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {"multiple": round(p1 / p0, 4),
            "cagr_pct": round(100.0 * ((p1 / p0) ** (1.0 / yrs) - 1.0), 4),
            "mdd_pct": round(100.0 * mdd, 4), "window": [a[0][0], a[-1][0]]}


def main(mode):
    x, y, sig, end, d, c = build()
    n = len(x)
    if mode == "power":
        bs = boot_slopes(x, y, BLOCK, 400, SEED_B)
        se = float(bs.std(ddof=1))
        print(json.dumps({
            "rows": n, "se_400": round(se, 4), "mde": round(K_MDE * se, 4),
            "first_signal": sig[0], "last_signal": sig[-1], "window_end": end[-1],
            "x_sd": round(float(x.std()), 4), "y_sd": round(float(y.std()), 4),
        }, indent=1))
        return
    f = slope(x, y)
    if mode == "main":
        se, p, ci = boot_stat(x, y, BLOCK, B, SEED_B, f)
        mde = K_MDE * se
        mid = sig[n // 2]
        m1 = np.array([s < mid for s in sig])
        h1, h2 = slope(x[m1], y[m1]), slope(x[~m1], y[~m1])
        q20, q80 = np.quantile(x, [0.2, 0.8])
        top, bot = y[x >= q80], y[x <= q20]
        td, tc = [], []
        with open(TR) as fh:
            for r in csv.DictReader(fh):
                try:
                    td.append(r["date"]); tc.append(float(r["adjclose"]))
                except (KeyError, TypeError, ValueError):
                    continue
        out = {
            "experiment": "e615_bb3_btc_funding_carry",
            "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
            "delta": DELTA, "p": p, "ci": [round(v, 4) for v in ci],
            "half_split": mid, "half1": round(h1, 4), "half2": round(h2, 4),
            "mean_x": round(float(x.mean()), 4), "mean_y": round(float(y.mean()), 4),
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "n_top20": int(len(top)), "mean_top20": round(float(top.mean()), 4),
            "n_bottom20": int(len(bot)), "mean_bottom20": round(float(bot.mean()), 4),
            "first_signal": sig[0], "last_signal": sig[-1], "window_end": end[-1],
            "bh_btc": buy_hold(d, c, sig[0], end[-1]),
            "bh_sp500_tr": buy_hold(td, tc, sig[0], end[-1]),
        }
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            se, p, _ = boot_stat(x, y, blk, 1000, SEED_B, f)
            out[f"block{blk}"] = {"se": round(se, 4), "p": round(p, 4)}
        rx = np.argsort(np.argsort(x)).astype(float)
        out["rank_f"] = round(slope(rx, y), 4)
        zx = (x - x.mean()) / x.std()
        out["z_f_per_sd"] = round(slope(zx, y), 4)
        for name, a, b in (("2019_2021", "2019-01-01", "2021-12-31"),
                           ("2022_2023", "2022-01-01", "2023-12-31"),
                           ("2024_2026", "2024-01-01", "2026-12-31")):
            m = np.array([a <= s <= b for s in sig])
            out[name] = {"n": int(m.sum()), "f": round(slope(x[m], y[m]), 4) if m.sum() > 2 else None}
        # 극단 1% 제외
        lo, hi = np.quantile(x, [0.01, 0.99])
        m = (x >= lo) & (x <= hi)
        out["trim1pct_f"] = round(slope(x[m], y[m]), 4)
        out["trim1pct_n"] = int(m.sum())
        # horizon 42일
        x2, y2, _, _, _, _ = build(LOOKBACK, 42)
        se2, p2, _ = boot_stat(x2, y2, BLOCK, 1000, SEED_B, slope(x2, y2))
        out["horizon42"] = {"n": len(x2), "f": round(slope(x2, y2), 4), "se": round(se2, 4), "p": p2}
        # 선행 창 7일, 63일
        for lb in (7, 63):
            x3, y3, s3, _, _, _ = build(lb, HORIZON)
            se3, p3, _ = boot_stat(x3, y3, BLOCK, 1000, SEED_B, slope(x3, y3))
            out[f"lookback{lb}"] = {"n": len(x3), "first": s3[0], "f": round(slope(x3, y3), 4),
                                    "se": round(se3, 4), "p": p3}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        ols = slope(x, y)
        num = ((x - x.mean()) * (y - y.mean())).sum()
        den = ((x - x.mean()) ** 2).sum()
        direct = float(num / den)
        rng = np.random.default_rng(1)
        xt = x + 0.0
        yt = y + 0.5 * xt
        dslope = slope(xt, yt) - slope(xt, y)
        print(json.dumps({
            "slope": round(ols, 8), "direct": round(direct, 8),
            "abs_diff": abs(ols - direct),
            "rows": n, "first_signal": sig[0], "last_signal": sig[-1], "window_end": end[-1],
            "all_finite": bool(np.all(np.isfinite(x)) and np.all(np.isfinite(y))),
            "toy_inject_delta": round(dslope, 4),
            "first_close": sig[0], "last_close_end": end[-1],
        }, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "power")
