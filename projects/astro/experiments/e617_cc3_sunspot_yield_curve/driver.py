"""e617 — Cc3 천문·달력(참고): 월별 흑점 활동 12개월 변화가 36개월 뒤 10년물-1년물 국채 기간스프레드 변화를 양의 방향으로 선행하는가.

x_t = sunspot_t - sunspot_{t-12} (월평균 흑점수 12개월 변화, 흑점수 단위)
spread_m = 100*(mean(DGS10_m) - mean(DGS1_m)) bp
y_t = spread_{t+36} - spread_t bp (36개월 기간스프레드 변화)
f = OLS slope(y on x), bp per 1 sunspot unit. 양수 = 흑점 활동 증가가 3년 뒤 스프레드 확대를 선행(가설 방향).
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
SUN = ROOT / "data/raw/silso_sunspots_m.csv"
D10 = ROOT / "data/raw/DGS10.csv"
D1 = ROOT / "data/raw/dgs1_fred_20261220.csv"
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"

START_YM, END_YM = 1963 * 12, 2023 * 12 + 10  # 1963-01 .. 2023-11
BLOCK, B, SEED = 36, 2000, 617001
K_MDE = 2.8
DELTA = None  # delta.json에서 잠근 값을 읽는다


def ym_key(y, m):
    return y * 12 + (m - 1)


def month_label(ym):
    y, m = ym // 12, ym % 12 + 1
    return f"{y:04d}-{m:02d}"


def month_end(ym):
    y, m = ym // 12, ym % 12 + 1
    if m == 12:
        return f"{y:04d}-12-31"
    nx = np.datetime64(f"{y:04d}-{m+1:02d}-01", "D") - np.timedelta64(1, "D")
    return str(nx)


def load_sun():
    out = {}
    with open(SUN) as f:
        for line in f:
            p = line.strip().split(";")
            if len(p) < 4:
                continue
            y, m, v = int(p[0]), int(p[1]), float(p[3])
            out[ym_key(y, m)] = v
    return out


def monthly_avg(path):
    acc = {}
    with open(path) as f:
        for r in csv.DictReader(f):
            v = (r.get("DGS10") if "DGS10" in r else r.get("DGS1")) or ""
            v = v.strip()
            if v in ("", ".", "NA"):
                continue
            d = r["observation_date"]
            y, m = int(d[:4]), int(d[5:7])
            acc.setdefault(ym_key(y, m), []).append(float(v))
    return {k: float(np.mean(v)) for k, v in acc.items()}


def load():
    sun = load_sun()
    d10 = monthly_avg(D10)
    d1 = monthly_avg(D1)
    spread = {}
    for k in set(d10) & set(d1):
        if k <= 2026 * 12 + 10:  # 마지막 완결 월 2026-11까지만 쓴다(2026-12는 부분 월)
            spread[k] = 100.0 * (d10[k] - d1[k])
    rows = []
    for ym in range(START_YM, END_YM + 1):
        if (ym in sun and (ym - 12) in sun) and (ym in spread and (ym + 36) in spread):
            x = sun[ym] - sun[ym - 12]
            y = spread[ym + 36] - spread[ym]
            rows.append((ym, x, y, spread[ym], spread[ym + 36]))
    return rows, len(sun), len(spread)


def slope(y, x):
    xd = x - x.mean()
    return float((xd * (y - y.mean())).sum() / (xd * xd).sum())


def boot_f(y, x, block, b, seed, null_center=None):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(y[sel], x[sel])
    return out


def boot_stats(y, x, block, b, seed, f_obs):
    v = boot_f(y, x, block, b, seed)
    p = float(np.mean(np.abs(v - f_obs) >= abs(f_obs)))
    se = float(np.std(v, ddof=1))
    ci = [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
    return se, p, ci


def buy_hold(d0, d1):
    dates, closes = [], []
    with open(SP) as f:
        for r in csv.DictReader(f):
            if d0 <= r["Date"] <= d1:
                dates.append(r["Date"])
                closes.append(float(r["Close"]))
    c = np.array(closes, float)
    d = np.array(dates)
    if len(c) < 2:
        return None
    p0, p1 = c[0], c[-1]
    yrs = (np.datetime64(d[-1]) - np.datetime64(d[0])).astype(int) / 365.25
    peak, mdd = p0, 0.0
    for v in c:
        peak = max(peak, v)
        mdd = min(mdd, v / peak - 1.0)
    return {
        "multiple": round(float(p1 / p0), 4),
        "cagr_pct": round(float((p1 / p0) ** (1.0 / yrs) - 1.0) * 100.0, 4),
        "mdd_pct": round(float(mdd * 100.0), 4),
        "window": [str(d[0]), str(d[-1])],
    }


def delta_val():
    p = D / "delta.json"
    if p.exists():
        return float(json.load(open(p))["delta"])
    return DELTA


def do_power():
    rows, n_sun, n_sp = load()
    ym = np.array([r[0] for r in rows])
    x = np.array([r[1] for r in rows])
    y = np.array([r[2] for r in rows])
    v = boot_f(y, x, BLOCK, 400, SEED)
    se = float(np.std(v, ddof=1))
    mde = K_MDE * se
    out = {
        "rows": int(len(rows)),
        "first": month_label(int(ym[0])),
        "last": month_label(int(ym[-1])),
        "window_end": month_end(int(ym[-1])),
        "se_400": round(se, 4),
        "mde": round(mde, 4),
        "seed": SEED,
        "block": BLOCK,
        "sun_months": n_sun,
        "spread_months": n_sp,
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))
    (D / "power_out.txt").write_text(json.dumps(out, ensure_ascii=False) + "\n")


def do_main():
    rows, _, _ = load()
    ym = np.array([r[0] for r in rows])
    x = np.array([r[1] for r in rows])
    y = np.array([r[2] for r in rows])
    n = len(rows)
    f = slope(y, x)
    se, p, ci = boot_stats(y, x, BLOCK, B, SEED, f)
    mde = K_MDE * se
    delta = delta_val()
    mid = n // 2
    half_date = month_end(int(ym[mid]))
    h1 = slope(y[:mid], x[:mid])
    h2 = slope(y[mid:], x[mid:])
    if mde > delta:
        verdict = "검정력 폐기 — 판정 없음"
    elif abs(f) < delta:
        verdict = "규칙 2 — 차이 없음"
    elif f >= delta and p < 0.05 and h1 > 0 and h2 > 0:
        verdict = "규칙 1 — 양의 선행"
    elif f <= -delta and p < 0.05 and h1 < 0 and h2 < 0:
        verdict = "규칙 3 — 음의 선행"
    else:
        verdict = "규칙 4 — 그 밖"
    q_hi = x > np.percentile(x, 66.6667)
    q_lo = x < np.percentile(x, 33.3333)
    bh = buy_hold("1963-01-01", "2023-11-30")
    res = {
        "experiment": "e617_cc3_sunspot_yield_curve",
        "cell": "Cc3 천문·달력(참고)",
        "rows": n,
        "window": [month_end(int(ym[0])), month_end(int(ym[-1]))],
        "outcome_end": month_end(int(ym[-1]) + 36),
        "window_end": month_end(int(ym[-1])),
        "f": round(f, 4),
        "se": round(se, 4),
        "mde": round(mde, 4),
        "delta": delta,
        "p": round(p, 4),
        "ci": [round(ci[0], 4), round(ci[1], 4)],
        "half_split": half_date,
        "half1": round(h1, 4),
        "half2": round(h2, 4),
        "x_mean": round(float(x.mean()), 4),
        "x_sd": round(float(x.std(ddof=1)), 4),
        "y_mean": round(float(y.mean()), 4),
        "y_sd": round(float(y.std(ddof=1)), 4),
        "x_hi_tercile_mean_y": round(float(y[q_hi].mean()), 4),
        "x_lo_tercile_mean_y": round(float(y[q_lo].mean()), 4),
        "bh": bh,
        "verdict": verdict,
    }
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))


def do_sens():
    rows, _, _ = load()
    ym = np.array([r[0] for r in rows])
    x = np.array([r[1] for r in rows])
    y = np.array([r[2] for r in rows])
    f = slope(y, x)
    out = {}
    for bl in (12, 24, 60, 72):
        se, p, _ = boot_stats(y, x, bl, 1000, SEED, f)
        out[f"block{bl}"] = {"se": round(se, 4), "p": round(p, 4)}
    for sd in (617002, 617003):
        se, p, _ = boot_stats(y, x, BLOCK, 2000, sd, f)
        out[f"seed{sd}"] = {"se": round(se, 4), "p": round(p, 4)}
    # rank transform
    rx = np.argsort(np.argsort(x)).astype(float)
    out["rank_f"] = round(slope(y, rx), 4)
    # subperiods
    for name, y0, y1 in (("1963_1993", 1963, 1993), ("1994_2023", 1994, 2023)):
        m = (ym >= y0 * 12) & (ym <= y1 * 12 + 11)
        out[name] = {"n": int(m.sum()), "f": round(slope(y[m], x[m]), 4)}
    # exclude crisis months
    crisis = np.zeros(len(ym), bool)
    for y, m in ((2008, 9), (2009, 6), (2020, 2), (2020, 6)):
        pass
    def in_crisis(k):
        return (2008 * 12 + 8 <= k <= 2009 * 12 + 5) or (2020 * 12 + 1 <= k <= 2020 * 12 + 5)
    crisis = np.array([in_crisis(int(k)) for k in ym])
    out["ex_crisis_f"] = round(slope(y[~crisis], x[~crisis]), 4)
    out["ex_crisis_n"] = int((~crisis).sum())
    (D / "sens_out.txt").write_text(json.dumps(out, ensure_ascii=False) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


def do_selftest():
    rows, _, _ = load()
    ym = np.array([r[0] for r in rows])
    x = np.array([r[1] for r in rows])
    y = np.array([r[2] for r in rows])
    f = slope(y, x)
    checks = []
    # (a) polyfit
    coef = np.polyfit(x, y, 1)[0]
    checks.append(("polyfit", abs(coef - f) < 1e-6))
    # (b) rows/dates/finite
    checks.append(("rows_dates", len(rows) == 731 and month_label(int(ym[0])) == "1963-01" and month_label(int(ym[-1])) == "2023-11"))
    checks.append(("finite", bool(np.isfinite(x).all() and np.isfinite(y).all())))
    # (c) toy injection
    f2 = slope(y + 0.2 * x, x)
    checks.append(("toy_0.2", abs((f2 - f) - 0.2) < 1e-6))
    # (d) no missing months in sample
    checks.append(("continuous_months", bool((np.diff(ym) == 1).all())))
    # (e) reconstructed spread check vs raw means: y equals spread[t+36]-spread[t]
    spread = {r[0]: r[3] for r in rows}
    spread2 = {r[0]: r[4] for r in rows}
    yk = int(ym[100])
    checks.append(("spread_diff", abs((spread2[yk] - spread[yk]) - y[100]) < 1e-6))
    # (f) rerun slope equality
    checks.append(("rerun", abs(slope(y, x) - f) < 1e-12))
    out = {"checks": checks, "passed": int(sum(1 for _, ok in checks if ok)), "total": len(checks)}
    (D / "selftest_out.txt").write_text(json.dumps(out, ensure_ascii=False) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": do_power, "main": do_main, "sens": do_sens, "selftest": do_selftest}[mode]()
