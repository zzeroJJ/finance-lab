"""e579 — Dc3 VIX 예측: VIX 수준이 다음 달 S&P 500 수익을 예측하는가.

f = [mean(r21 | VIX 상위 20%) − mean(r21 | VIX 하위 20%)] / 21, bp/일.
r21_t = 1e4*ln(C_{t+21}/C_t) (21거래일 누적 로그수익, bp).
VIX 문턱: 해마다 그 해 이전 VIX 종가의 20·80 백분위(확장).
S&P500 1991-01-02~2026-10-22 (VIX cboe_vix_history 1990-01-02~).
BLOCK=63 메인(겹치는 21일 앞수익), 21·126 강건성.

사용: python driver.py [power|sens]
power 모드는 SE·MDE·일수만 출력하고 f 점값은 내지 않는다.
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

START, END = "1991-01-02", "2026-10-22"
HALF = "2009-01-01"
H = 21
DELTA = 7.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 579001


def load():
    sp = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    sp = sp.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    sp["r21"] = 1e4 * (np.log(sp["Close"].shift(-H)) - np.log(sp["Close"]))

    vx = pd.read_csv(VX)
    vx["Date"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y")
    vx = vx[["Date", "CLOSE"]].rename(columns={"CLOSE": "vix"}).drop_duplicates("Date")
    vx = vx.sort_values("Date").reset_index(drop=True)

    vx["year"] = vx["Date"].dt.year
    q20, q80 = {}, {}
    for y in sorted(vx["year"].unique()):
        past = vx.loc[vx["year"] < y, "vix"].to_numpy(float)
        if len(past) >= 50:
            q20[y], q80[y] = float(np.percentile(past, 20)), float(np.percentile(past, 80))

    d = sp[(sp["Date"] >= START) & (sp["Date"] <= END)].merge(vx[["Date", "vix"]], on="Date", how="left")
    d = d.reset_index(drop=True)
    miss_vix = int(d["vix"].isna().sum())
    d = d.dropna(subset=["vix", "r21"]).reset_index(drop=True)

    y = d["Date"].dt.year.to_numpy()
    lo = np.array([q20.get(yy, np.nan) for yy in y])
    hi = np.array([q80.get(yy, np.nan) for yy in y])
    v = d["vix"].to_numpy(float)
    top = v >= hi
    bot = v <= lo
    return d["Date"].to_numpy(), d["r21"].to_numpy(float), top, bot, miss_vix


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
    dates, r, top, bot, miss_vix = load()
    n = len(r)
    n_top, n_bot = int(top.sum()), int(bot.sum())
    if mode == "power":
        v = boot(r, top, bot, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e579_vix_forward", "rows": n,
                          "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
                          "n_top": n_top, "n_bot": n_bot, "miss_vix": miss_vix,
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return

    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (63, SEED_B + 3)):
            v = boot(r, top, bot, n, 1000, sd, block=blk)
            f = f_stat(r, top, bot)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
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
    res = {"experiment": "e579_vix_forward", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "n_top": n_top, "n_bot": n_bot,
           "mean_top_bp": round(float(r[top].mean()), 2), "mean_bot_bp": round(float(r[bot].mean()), 2),
           "miss_vix": miss_vix}
    res["verdict"] = ("규칙 1 — VIX 높은 날 뒤 수익이 높다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
