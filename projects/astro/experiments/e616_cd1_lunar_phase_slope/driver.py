"""e616 — Cd1 천체: 달 위상각(달-태양 황경차)의 cos이 S&P 500 다음 거래일 수익과 기울기를 갖는가.

x_t = cos(Δ_t), Δ_t = (λ_moon − λ_sun) mod 360, x=+1이면 삭, −1이면 보름.
y_t = 10000·ln(Close_t/Close_{t-1}) bp/일 (S&P 500 가격지수).
f = OLS slope(y on x) bp/일 per 1 cos. 양수 = 삭 부근 수익이 높다(가설 방향).
사용: python3 driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
E336 = D.parent / "e336_calendar_astro_space_audit/run.py"

START, END = "1928-01-03", "2026-10-22"
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED = 616001
DELTA = 3.00  # bp/day per 1 cos (검정력 확인 뒤 잠금)


def eph():
    # e336이 만든 천문 표 캐시(npz). 이 환경에 pandas/ephem이 없어 캐시를 직접 읽는다.
    z = np.load("/home/rakazo/tmp/eph21_e336.npz")
    return {k: z[k] for k in z.files}, np.datetime64("1926-01-01", "D").astype("int64")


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
    dates, y, c = dates[keep], y[keep], c[keep]
    E, CAL0 = eph()
    ii = dates.astype("datetime64[D]").astype("int64") - CAL0
    delta = (E["Moon"][ii] - E["Sun"][ii]) % 360.0
    x = np.cos(np.deg2rad(delta))
    return dates, y, x, c


def slope(y, x):
    xd = x - x.mean()
    return float((xd * (y - y.mean())).sum() / (xd * xd).sum())


def boot_f(y, x, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(y[sel], x[sel])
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
    dates, y, x, close = load()
    n = len(y)
    f = slope(y, x)
    if mode == "power":
        bs = boot_f(y, x, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        print(json.dumps({
            "rows": n, "first": str(dates[0]), "last": str(dates[-1]),
            "window_end": str(dates[-1]),
            "x_sd": round(float(x.std()), 4), "y_sd": round(float(y.std()), 4),
            "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
            "se_400": round(se, 4), "mde": round(K_MDE * se, 4),
        }, indent=1))
        return
    if mode == "main":
        bs = boot_f(y, x, BLOCK, B, SEED)
        se = float(bs.std(ddof=1))
        mde = K_MDE * se
        p = float(np.mean(np.abs(bs - f) >= abs(f)))
        ci = [float(np.quantile(bs, 0.025)), float(np.quantile(bs, 0.975))]
        mid_i = n // 2
        h1 = slope(y[:mid_i], x[:mid_i])
        h2 = slope(y[mid_i:], x[mid_i:])
        out = {
            "experiment": "e616_cd1_lunar_phase_slope",
            "cell": "Cd1 천체",
            "rows": n, "window": [str(dates[0]), str(dates[-1])],
            "window_end": str(dates[-1]),
            "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
            "delta": DELTA, "p": p, "ci": [round(c, 4) for c in ci],
            "half_split": str(dates[mid_i]),
            "half1": round(h1, 4), "half2": round(h2, 4),
            "x_mean": round(float(x.mean()), 4),
            "new_quartile_mean": round(float(y[x > 0.7071].mean()), 4),
            "full_quartile_mean": round(float(y[x < -0.7071].mean()), 4),
            "y_min": round(float(y.min()), 4), "y_max": round(float(y.max()), 4),
            "bh": buy_hold(dates, close, START, END),
        }
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "sens":
        out = {}
        for blk in (21, 63, 126, 252):
            bs = boot_f(y, x, blk, 1000, SEED)
            out[f"block{blk}"] = {
                "se": round(float(bs.std(ddof=1)), 4),
                "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4),
            }
        for sd in (616002, 616003):
            bs = boot_f(y, x, BLOCK, 1000, sd)
            out[f"seed{sd}"] = {
                "se": round(float(bs.std(ddof=1)), 4),
                "p": round(float(np.mean(np.abs(bs - f) >= abs(f))), 4),
            }
        # 순위 변형(cos 순위)
        r = np.argsort(np.argsort(x)).astype(float)
        out["rank_f"] = round(slope(y, r), 6)
        # sin(Δ) 보조(위상이 오르는 방향)
        # 구간별
        for name, a, b in (("1928_1959", "1928-01-01", "1959-12-31"),
                           ("1960_1989", "1960-01-01", "1989-12-31"),
                           ("1990_2009", "1990-01-01", "2009-12-31"),
                           ("2010_2026", "2010-01-01", "2026-12-31")):
            m = (dates >= a) & (dates <= b)
            out[name] = {"n": int(m.sum()), "f": round(slope(y[m], x[m]), 4)}
        cr = ((dates >= "2008-09-01") & (dates <= "2009-06-30")) | \
             ((dates >= "2020-02-01") & (dates <= "2020-06-30"))
        out["ex_crisis_f"] = round(slope(y[~cr], x[~cr]), 4)
        out["ex_crisis_n"] = int((~cr).sum())
        out["new_q_mean"] = round(float(y[x > 0.7071].mean()), 4)
        out["full_q_mean"] = round(float(y[x < -0.7071].mean()), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        ok = []
        direct = float(np.polyfit(x, y, 1)[0])
        ok.append(abs(direct - f) < 1e-9)
        ok.append(len(y) == len(dates) and len(np.unique(dates)) == len(dates))
        ok.append(str(dates[0]) == START and str(dates[-1]) == END)
        ok.append(np.isfinite(y).all() and np.isfinite(x).all())
        ok.append(abs((slope(y + 0.5 * x, x) - f) - 0.5) < 1e-9)
        ok.append(bool((x.min() >= -1 - 1e-9) and (x.max() <= 1 + 1e-9)))
        print(json.dumps({"selftest_ok": [bool(q) for q in ok],
                          "all_ok": bool(all(ok)), "rows": n,
                          "first": str(dates[0]), "last": str(dates[-1]),
                          "x_range": [round(float(x.min()), 4), round(float(x.max()), 4)],
                          "toy_df": round(slope(y + 0.5 * x, x) - f, 6)}, indent=1))
        return


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
