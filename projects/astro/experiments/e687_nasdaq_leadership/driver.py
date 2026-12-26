"""e687_nasdaq_leadership — 나스닥 리더십: 나스닥종합 21일 수익이 S&P 500보다 클수록 다음 21거래일 S&P 500 총수익이 높은가

x_t = 100·ln(나스닥종합 21일 수익 / S&P 500 가격 21일 수익) %p
y_t = 1e4·ln(TR_{t+22}/TR_{t+1})/21 bp/일 (S&P 500 총수익, t+1 종가 진입 t+22 종가 청산)
f = OLS 기울기 slope(y on x), 단위 bp/일 per 1%p.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import json, sys, zipfile
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
RAW = ROOT / "data" / "raw"
H, ENTRY = 21, 1
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED = 687001
DELTA = 0.80
UNIT = "bp/일 per 1%p"

def signal():
    nq = pd.read_csv(RAW / "nasdaq_comp_yahoo_1d.csv", parse_dates=["date"])[["date", "adjclose"]].dropna()
    nq = nq.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    sp = pd.read_csv(RAW / "sp500_yahoo_1d.csv", parse_dates=["date"])[["date", "close"]].dropna()
    sp = sp.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    m = nq.merge(sp, on="date", suffixes=("_nq", "_sp")).sort_values("date").reset_index(drop=True)
    r_nq = 100.0 * (np.log(m["adjclose"]) - np.log(m["adjclose"].shift(21)))
    r_sp = 100.0 * (np.log(m["close"]) - np.log(m["close"].shift(21)))
    return pd.Series((r_nq - r_sp).to_numpy(), index=m["date"])


def sp_tr():
    d = pd.read_csv(RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"])[["date", "adjclose"]].dropna()
    d = d.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    return d


def load():
    t = sp_tr()
    n = len(t)
    lc = np.log(t["adjclose"].to_numpy(float))
    y = np.full(n, np.nan)
    y[: n - ENTRY - H] = 1e4 * (lc[ENTRY + H:] - lc[ENTRY: n - H]) / H
    t["y"] = y
    x = signal()
    d = t.merge(x.rename("x"), left_on="date", right_index=True, how="inner")
    d = d.dropna(subset=["x", "y"]).sort_values("date").reset_index(drop=True)
    return d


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
    tr = sp_tr()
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
        out = {"experiment": "e687_nasdaq_leadership", "rows": n,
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
        for blk, sd in ((21, SEED + 1), (63, SEED + 2), (126, SEED + 3), (252, SEED + 4)):
            bs = boot(y, x, blk, 1000, sd)
            out["block%d" % blk] = {"se": round(float(bs.std(ddof=1)), 4),
                                     "p": round(float((np.sum(np.abs(bs - f) >= abs(f)) + 1) / (len(bs) + 1)), 4)}
        yy = dates.dt.year.to_numpy()
        edges = np.linspace(dates.dt.year.min(), dates.dt.year.max() + 1, 5).astype(int)
        for a, b in zip(edges[:-1], edges[1:]):
            m = (yy >= a) & (yy < b)
            if m.sum() > 30:
                out["%d_%d" % (a, b - 1)] = {"n": int(m.sum()), "f": round(slope(y[m], x[m]), 4)}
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
    sign = 1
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
    out = {"experiment": "e687_nasdaq_leadership", "window": [str(dates.iloc[0].date()), str(dates.iloc[-1].date())],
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
