"""e708_csushpinsa_yoy — 주택가격: 케이스실러 주택가격지수 12개월 상승률이 높을수록 다음 달 S&P 500 총수익이 높은가

x_t = 100·ln(CSUSHPINSA_{t−2}/CSUSHPINSA_{t−14}) %p (2개월 발표 지연, 직전 관측)
y_t = 1e4·ln(TR_{t+1}/TR_t) bp/월 (S&P 500 총수익, t월 말 다음 달 수익)
f = OLS 기울기 slope(y on x), 단위 bp/월 per 1%p.
사용: python driver.py [power|main|sens|selftest]
"""
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
RAW = ROOT / "data" / "raw"
K_MDE, BLOCK, B = 2.8, 24, 2000
SEED = 708001
DELTA = 18.00
UNIT = "bp/월 per 1%p"
SIGN = 1
LAG = 2
FILE = "fred_csushpinsa_20261226.csv"


def signal():
    d = pd.read_csv(RAW / FILE)
    d.columns = ["date", "v"]
    d["date"] = pd.to_datetime(d["date"])
    d["v"] = pd.to_numeric(d["v"], errors="coerce")
    d = d.dropna().sort_values("date").reset_index(drop=True)
    g = 100.0 * (np.log(d["v"].to_numpy()) - np.log(d["v"].shift(12).to_numpy()))
    return pd.Series(g, index=d["date"].dt.strftime("%Y-%m"))


def sp_months():
    t = pd.read_csv(RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"])[["date", "adjclose"]].dropna()
    t = t.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    t["m"] = t["date"].dt.to_period("M")
    return t.groupby("m").agg(date=("date", "last"), tr=("adjclose", "last")).reset_index(drop=True)


def load():
    g = sp_months()
    g["ym"] = g["date"].dt.strftime("%Y-%m")
    vm = signal()
    dates, xs, ys = [], [], []
    for i in range(1, len(g) - 1):
        j = i - LAG
        if j < 0:
            continue
        km = g["ym"].iloc[j]
        if km not in vm.index:
            continue
        xv = vm.loc[km]
        if not np.isfinite(xv):
            continue
        dates.append(g["date"].iloc[i])
        xs.append(float(xv))
        ys.append(1e4 * np.log(g["tr"].iloc[i + 1] / g["tr"].iloc[i]))
    return pd.DataFrame({"date": dates, "x": xs, "y": ys})


def slope(y, x):
    xd = x - x.mean()
    return float((xd * (y - y.mean())).sum() / (xd * xd).sum())


def boot(y, x, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        st = rng.integers(0, n - block + 1, size=nb)
        sel = (st[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = slope(y[sel], x[sel])
    return out


def buyhold(d0, d1):
    px = pd.read_csv(RAW / "sp500_yahoo_1d.csv", parse_dates=["date"])[["date", "close"]].dropna()
    tr = pd.read_csv(RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"])[["date", "adjclose"]].dropna()
    out = {}
    for nm, dd in (("px", px), ("tr", tr)):
        c = "close" if nm == "px" else "adjclose"
        a = dd[(dd["date"] >= d0) & (dd["date"] <= d1)][c].to_numpy(float)
        m = a[-1] / a[0]
        yrs = len(a) / 252.0
        out[nm] = {"multiple": round(float(m), 4),
                   "cagr_pct": round(float((m ** (1 / yrs) - 1) * 100), 4),
                   "mdd_pct": round(float((a / np.maximum.accumulate(a) - 1).min() * 100), 4)}
    out["window"] = [str(d0.date()), str(d1.date())]
    return out


def main(mode="main"):
    d = load()
    y = d["y"].to_numpy(float)
    x = d["x"].to_numpy(float)
    dates = d["date"]
    n = len(y)
    f = slope(y, x)
    if mode == "power":
        bs = boot(y, x, BLOCK, 400, SEED)
        se = float(bs.std(ddof=1))
        out = {"experiment": "e708_csushpinsa_yoy", "rows": n,
               "dates": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
               "x_sd": round(float(x.std()), 4), "se_400": round(se, 4),
               "mde": round(K_MDE * se, 4), "delta": DELTA}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "selftest":
        ok = [abs(float(np.polyfit(x, y, 1)[0]) - f) < 1e-8,
              len(np.unique(dates)) == n,
              np.isfinite(x).all() and np.isfinite(y).all(),
              abs(slope(y + 0.5 * x, x) - f - 0.5) < 1e-8]
        out = {"selftest_ok": [bool(q) for q in ok], "all_ok": bool(all(ok)), "rows": n,
               "first": str(dates.iloc[0].date()), "last": str(dates.iloc[-1].date()),
               "x_range": [round(float(x.min()), 3), round(float(x.max()), 3)]}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "sens":
        out = {}
        for blk, sd in (6, SEED + 1), (12, SEED + 2), (24, SEED + 3), (36, SEED + 4):
            bs = boot(y, x, blk, 1000, sd)
            out["block%d" % blk] = {"se": round(float(bs.std(ddof=1)), 4),
                                     "p": round(float((np.sum(np.abs(bs - f) >= abs(f)) + 1) / (len(bs) + 1)), 4)}
        yy = dates.dt.year.to_numpy()
        for a, b in ((1959, 1979), (1980, 1999), (2000, 2026)):
            m = (yy >= a) & (yy <= b)
            if m.sum() > 30:
                out["%d_%d" % (a, b)] = {"n": int(m.sum()), "f": round(slope(y[m], x[m]), 4)}
        out["bh"] = buyhold(dates.iloc[0], dates.iloc[-1])
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    bs = boot(y, x, BLOCK, B, SEED)
    se = float(bs.std(ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(bs - f) >= abs(f)) + 1) / (len(bs) + 1))
    q = np.percentile(bs - f, [2.5, 97.5])
    mid = n // 2
    h1 = slope(y[:mid], x[:mid])
    h2 = slope(y[mid:], x[mid:])
    sign = SIGN
    if mde > DELTA:
        verdict = "검정력 폐기 — 판정 없음(MDE > δ*)"
    elif sign > 0 and f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        verdict = "규칙 1 — 가설 방향"
    elif sign < 0 and f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        verdict = "규칙 1 — 가설 방향"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    else:
        verdict = "규칙 4 — 그 밖"
    out = {"experiment": "e708_csushpinsa_yoy", "window": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
           "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
           "delta": DELTA, "unit": UNIT, "p_boot": round(p, 4),
           "ci95": [round(f + q[0], 4), round(f + q[1], 4)],
           "half": {"split": str(dates.iloc[mid].date()), "f1": round(h1, 4), "f2": round(h2, 4)},
           "x_sd": round(float(x.std()), 4), "mean_y_bp": round(float(y.mean()), 4),
           "verdict": verdict, "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
