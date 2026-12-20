"""e588 — Dc2 옵션 구조: VIX/VIX3M 기간구조 역전(상위 20%) 다음 21거래일 S&P500 수익이 정상 기간구조(하위 20%)보다 높은가.

f = [mean(r21 | ratio 상위 20%) − mean(r21 | ratio 하위 20%)] / 21, bp/일.
ratio_t = VIX_t / VIX3M_t (둘 다 당일 종가). r21_t = 1e4*ln(C_{t+21}/C_t), 21거래일 누적 로그수익(bp).
문턱: 해마다 그 해 이전 ratio 종가의 20·80 백분위(확장, 최소 50값).
S&P500 sp500_yahoo_1d_20261022, VIX cboe_vix_history, VIX3M vix3m_cboe_1d (2009-09-18~).
표본 2010-01-04~2026-10-22.
BLOCK=63 메인(겹치는 21일 앞수익), 21·126 강건성.

사용: python driver.py [power|main|sens]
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
VX = ROOT / "data/raw/cboe_vix_history.csv"
VM = ROOT / "data/raw/vix3m_cboe_1d.csv"

START, END = "2010-01-04", "2026-10-22"
HALF = "2018-05-01"
H = 21
DELTA = 7.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 588001


def load():
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    sp["r21"] = 1e4 * (np.log(sp["Close"].shift(-H)) - np.log(sp["Close"]))

    vx = pd.read_csv(VX)
    vx["Date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y")
    vx = vx[["Date", "CLOSE"]].rename(columns={"CLOSE": "vix"}).drop_duplicates("Date")
    vx = vx.sort_values("Date").reset_index(drop=True)

    vm = pd.read_csv(VM)
    vm["Date"] = pd.to_datetime(vm["DATE"], format="%m/%d/%Y")
    vm = vm[["Date", "CLOSE"]].rename(columns={"CLOSE": "vix3m"}).drop_duplicates("Date")
    vm = vm.sort_values("Date").reset_index(drop=True)

    v = vx.merge(vm, on="Date", how="inner")
    v["ratio"] = v["vix"] / v["vix3m"]
    v["year"] = v["Date"].dt.year
    q20, q80 = {}, {}
    for y in sorted(v["year"].unique()):
        past = v.loc[v["year"] < y, "ratio"].to_numpy(float)
        if len(past) >= 50:
            q20[y], q80[y] = float(np.percentile(past, 20)), float(np.percentile(past, 80))

    d = sp[(sp["Date"] >= START) & (sp["Date"] <= END)].merge(
        v[["Date", "ratio"]], on="Date", how="left")
    d = d.reset_index(drop=True)
    miss = int(d["ratio"].isna().sum())
    d = d.dropna(subset=["ratio", "r21"]).reset_index(drop=True)

    y = d["Date"].dt.year.to_numpy()
    lo = np.array([q20.get(yy, np.nan) for yy in y])
    hi = np.array([q80.get(yy, np.nan) for yy in y])
    r = d["ratio"].to_numpy(float)
    top = (r >= hi) & ~np.isnan(hi)
    bot = (r <= lo) & ~np.isnan(lo)
    return d["Date"].to_numpy(), d["r21"].to_numpy(float), top, bot, miss


def f_stat(r, top, bot):
    if top.sum() == 0 or bot.sum() == 0:
        return np.nan
    return float((r[top].mean() - r[bot].mean()) / H)


def boot(r, top, bot, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(r[ii], top[ii], bot[ii])
    return out


def main(mode="main"):
    dates, r, top, bot, miss = load()
    n = len(r)
    n_top, n_bot = int(top.sum()), int(bot.sum())
    if mode == "power":
        v = boot(r, top, bot, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e588_dc2_vix_term_structure", "rows": n,
                          "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
                          "n_top": n_top, "n_bot": n_bot, "miss_ratio": miss,
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return

    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(r, top, bot, n, 1000, sd, block=blk)
            f = f_stat(r, top, bot)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        q10, q90 = np.nanpercentile(r[(dates >= np.datetime64(START))], [10, 90])
        t10 = r >= q90; b10 = r <= q10
        out["top_bottom_10_global"] = {"f": round(f_stat(r, t10, b10), 4),
                                        "n_top": int(t10.sum()), "n_bot": int(b10.sum())}
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    f = f_stat(r, top, bot)
    v = boot(r, top, bot, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(r[h], top[h], bot[h]); h2 = f_stat(r[~h], top[~h], bot[~h])
    res = {"experiment": "e588_dc2_vix_term_structure", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "n_top": n_top, "n_bot": n_bot, "miss_ratio": miss,
           "mean_top_bp": round(float(r[top].mean()), 2), "mean_bot_bp": round(float(r[bot].mean()), 2)}
    res["verdict"] = ("규칙 1 — 역전 뒤 수익이 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
