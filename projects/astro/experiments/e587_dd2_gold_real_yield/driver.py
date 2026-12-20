"""e587 — Dd2 금·원자재 > 전략적 가치: 실질금리 상승일 금 수익이 하락일보다 낮은가.

f = mean(r_gold | ΔDFII10 상위 20%) - mean(r_gold | ΔDFII10 하위 20%), bp/일.
r_gold = 1e4*ln(C_t/C_{t-1}) (LBMA 금 오후 고시, bp).
ΔDFII10 = 당일 DFII10 - 이전 관측 DFII10, %p. 문턱은 해마다 그 해 이전 ΔDFII10의 20·80 백분위(확장).
LBMA 1968-04-01~2026-02-25, DFII10 2003-01-02~2026-12-17. 표본 2004-01-02~2026-02-25.
BLOCK=63 메인, 21·126·252 강건성.

사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
AU = ROOT / "data/raw/lbma_gold_pm_1d.csv"
RY = ROOT / "data/raw/dfii10_fred.csv"
SPT = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"

START, END = "2004-01-02", "2026-02-25"
HALF = "2015-01-28"
DELTA = 25.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 587001


def load():
    au = pd.read_csv(AU, parse_dates=["date"]).rename(columns={"date": "Date", "close": "gold"}).dropna()
    au = au.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    au["r_gold"] = 1e4 * (np.log(au["gold"]) - np.log(au["gold"].shift(1)))
    au = au[["Date", "r_gold"]].dropna()

    ry = pd.read_csv(RY, parse_dates=["observation_date"]).rename(
        columns={"observation_date": "Date", "DFII10": "ry"}).dropna()
    ry = ry.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)

    d = ry.merge(au, on="Date", how="inner").sort_values("Date").reset_index(drop=True)
    d["dy"] = 100.0 * (d["ry"] - d["ry"].shift(1))
    gap = d["Date"].diff().dt.days
    d["gap"] = gap
    d = d[(d["gap"] <= 7)].dropna(subset=["r_gold", "dy"]).reset_index(drop=True)

    d["year"] = d["Date"].dt.year
    q20, q80 = {}, {}
    for y in sorted(d["year"].unique()):
        past = d.loc[d["year"] < y, "dy"].to_numpy(float)
        if len(past) >= 50:
            q20[y], q80[y] = float(np.percentile(past, 20)), float(np.percentile(past, 80))

    d = d[(d["Date"] >= START) & (d["Date"] <= END)].reset_index(drop=True)
    y = d["Date"].dt.year.to_numpy()
    lo = np.array([q20.get(yy, np.nan) for yy in y])
    hi = np.array([q80.get(yy, np.nan) for yy in y])
    v = d["dy"].to_numpy(float)
    top = (v >= hi) & ~np.isnan(hi)
    bot = (v <= lo) & ~np.isnan(lo)
    return d["Date"].to_numpy(), d["r_gold"].to_numpy(float), top, bot


def f_stat(r, top, bot):
    if top.sum() == 0 or bot.sum() == 0:
        return np.nan
    return float(r[top].mean() - r[bot].mean())


def boot(r, top, bot, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(r[ii], top[ii], bot[ii])
    return out


def bh():
    sp = pd.read_csv(SPT, parse_dates=["date"]).rename(columns={"date": "Date"})[["Date", "adjclose"]].dropna()
    sp = sp.sort_values("Date")
    sp = sp[(sp["Date"] >= pd.Timestamp(START)) & (sp["Date"] <= pd.Timestamp(END))]
    s = sp["adjclose"].to_numpy(float)
    yrs = (sp["Date"].iloc[-1] - sp["Date"].iloc[0]).days / 365.25
    cagr = (s[-1] / s[0]) ** (1 / yrs) - 1
    ret = s / s[0]
    mdd = float(np.min(ret / np.maximum.accumulate(ret) - 1))
    return {"mult": round(float(s[-1] / s[0]), 4), "cagr_pct": round(100 * float(cagr), 4),
            "mdd_pct": round(100 * mdd, 4), "start": str(sp["Date"].iloc[0].date()),
            "end": str(sp["Date"].iloc[-1].date())}


def main(mode="main"):
    dates, r, top, bot = load()
    n = len(r)
    n_top, n_bot = int(top.sum()), int(bot.sum())
    med = str(dates[n // 2].astype("datetime64[D]"))
    if mode == "power":
        v = boot(r, top, bot, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e587_dd2_gold_real_yield", "rows": n,
                          "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
                          "n_top": n_top, "n_bot": n_bot, "median_date": med,
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return

    if mode == "sens":
        out = {}
        f = f_stat(r, top, bot)
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(r, top, bot, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"f": round(f, 4), "se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    f = f_stat(r, top, bot)
    v = boot(r, top, bot, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(r[h], top[h], bot[h]); h2 = f_stat(r[~h], top[~h], bot[~h])
    res = {"experiment": "e587_dd2_gold_real_yield", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4), "half_date": HALF,
           "n_top": n_top, "n_bot": n_bot,
           "mean_top_bp": round(float(r[top].mean()), 2), "mean_bot_bp": round(float(r[bot].mean()), 2),
           "dates": [str(dates[0].astype("datetime64[D]")), str(dates[-1].astype("datetime64[D]"))],
           "sp500_bh_same_window": bh()}
    res["verdict"] = ("규칙 1 — 금리가 오른 날 금 수익이 낮다" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
