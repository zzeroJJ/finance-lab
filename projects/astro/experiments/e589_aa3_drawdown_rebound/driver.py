"""e589 — Aa3 전환점·크래시: 52주 고점 대비 더 깊게 빠진 날일수록 다음 21거래일 S&P500 수익이 높은가.

x_t = −DD_t = 1 − C_t / max(C_{t-251..t}) ≥ 0 (252거래일 창, t 포함).
r21_t = 1e4*ln(C_{t+21}/C_t) bp (21거래일 누적 로그수익).
f = 0.10 * slope(r21 on x) / 21, bp/일 per 10%p 깊은 하락(단순 OLS, 절편 포함).
양수 = 더 깊게 빠진 날일수록 다음 21거래일 수익이 높다(반등).
S&P500 sp500_yahoo_1d_20261022 Close, 1928-01-03~2026-10-22.
BLOCK=63 메인(겹치는 21일 앞수익), 21·126·252 강건성.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"

START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
H = 21
DELTA = 5.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 589001


def load():
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    sp["max252"] = sp["Close"].rolling(252, min_periods=252).max()
    sp["depth"] = 1.0 - sp["Close"] / sp["max252"]
    sp["r21"] = 1e4 * (np.log(sp["Close"].shift(-H)) - np.log(sp["Close"]))
    d = sp[(sp["Date"] >= START) & (sp["Date"] <= END)].dropna(subset=["depth", "r21"]).reset_index(drop=True)
    x = d["depth"].to_numpy(float)
    r = d["r21"].to_numpy(float)
    return d["Date"].to_numpy(), r, x, d["Close"].to_numpy(float)


def f_stat(r, x):
    xm = x - x.mean()
    ym = r - r.mean()
    vx = float((xm * xm).sum())
    if vx <= 0:
        return np.nan
    b = float((xm * ym).sum()) / vx
    return 0.10 * b / H


def boot(r, x, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(r[ii], x[ii])
    return out


def bh(closes):
    tr = closes[-1] / closes[0]
    years = len(closes) / 252.0
    cagr = tr ** (1 / years) - 1
    peak = np.maximum.accumulate(closes)
    mdd = float((closes / peak - 1).min())
    return {"multiple": round(float(tr), 4), "cagr_pct": round(float(cagr * 100), 4),
            "mdd_pct": round(mdd * 100, 4)}


def main(mode="main"):
    dates, r, x, closes = load()
    n = len(r)
    if mode == "power":
        v = boot(r, x, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e589_aa3_drawdown_rebound", "rows": n,
                          "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return

    if mode == "sens":
        out = {}
        f = f_stat(r, x)
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(r, x, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        # rank transform variant: Spearman-ish, depth percentile
        xr = pd.Series(x).rank(pct=True).to_numpy()
        out["depth_rank_variant"] = {"f_per10pct_rank": round(f_stat(r, xr), 4)}
        # deep group: depth >= 10% vs near-high depth < 5%
        out["deep10_vs_high5"] = {"f": round(float((r[x >= 0.10].mean() - r[x < 0.05].mean()) / H), 4),
                                  "n_deep": int((x >= 0.10).sum()), "n_high": int((x < 0.05).sum())}
        yrs = pd.to_datetime(dates).year.to_numpy()
        for lo_y, hi_y in ((1930, 1959), (1960, 1989), (1990, 2009), (2010, 2026)):
            m = (yrs >= lo_y) & (yrs <= hi_y)
            out[f"{lo_y}_{hi_y}"] = {"f": round(f_stat(r[m], x[m]), 4)}
        dt = pd.to_datetime(dates)
        crisis = ((dt >= "1973-01-01") & (dt <= "1974-12-31")) | ((dt >= "2007-10-01") & (dt <= "2009-06-30")) | ((dt >= "2020-02-01") & (dt <= "2020-06-30"))
        cm = ~np.asarray(crisis)
        out["excl_crisis"] = {"f": round(f_stat(r[cm], x[cm]), 4)}
        out["bh_price"] = bh(closes)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    if mode == "selftest":
        f = f_stat(r, x)
        xm = x - x.mean(); ym = r - r.mean()
        b_direct = float((xm * ym).sum()) / float((xm * xm).sum())
        f_direct = 0.10 * b_direct / H
        rt = r.copy(); rt += 21.0 * x  # adding 21bp per unit depth -> +1.00 per 10%p * 21 / H
        print(json.dumps({"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-12),
                          "toy_shift_delta_f": round(f_stat(rt, x) - f, 4),
                          "toy_expected": round(0.10 * 21.0 / H, 4),
                          "rows": n, "first": str(dates[0].astype('datetime64[D]')), "last": str(dates[-1].astype('datetime64[D]')),
                          "x_min": round(float(x.min()), 4), "x_max": round(float(x.max()), 4),
                          "share_x_ge_10": round(float((x >= 0.10).mean()), 4)}, indent=1))
        return

    f = f_stat(r, x)
    v = boot(r, x, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(r[h], x[h]); h2 = f_stat(r[~h], x[~h])
    res = {"experiment": "e589_aa3_drawdown_rebound", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "mean_r21_bp": round(float(r.mean()), 2),
           "mean_r21_deep10_bp": round(float(r[x >= 0.10].mean()), 2),
           "mean_r21_high5_bp": round(float(r[x < 0.05].mean()), 2),
           "n_deep10": int((x >= 0.10).sum()), "n_high5": int((x < 0.05).sum()),
           "first": str(dates[0].astype('datetime64[D]')), "last_signal": str(dates[-1].astype('datetime64[D]')),
           "bh_price": bh(closes)}
    res["verdict"] = ("규칙 1 — 하락 뒤 반등이 더 크다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
