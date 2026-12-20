"""e621 — Cc2 기업 공시: EDGAR 8-K 일별 공시 건수 급증(z)이 클수록 다음 21거래일 S&P 500 수익이 낮은가.

f = slope(y_t on z_t), bp per 1SD of z. y_t = 1e4*ln(C_{t+21}/C_t) bp (21거래일 누적).
z_t = (8-K 건수_t - 직전 252거래일 평균) / 직전 252거래일 SD (자기 제외).
S&P 500 sp500_yahoo_1d (가격지수 Close), 8-K 건수 주자료 edgar_8k_daily_20261221.csv(2004~2026Q4 form.idx).
표본 2004-01-02~2026-11-18 (z는 252일 뒤부터, y는 21일 앞까지).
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
SP = ROOT / "data/raw/sp500_yahoo_1d.csv"
ED = ROOT / "data/raw/edgar_8k_daily_20261221.csv"

START, END = "2004-01-02", "2026-11-18"
H = 21
LOOKBACK = 252
DELTA = 45.00
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 621001


def load(lookback=LOOKBACK, start=START, end=END):
    sp = pd.read_csv(SP, parse_dates=["date"])[["date", "close"]].dropna()
    sp = sp.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    sp = sp[sp["date"] >= pd.Timestamp("2004-01-02")].reset_index(drop=True)
    sp["y"] = 1e4 * (np.log(sp["close"].shift(-H)) - np.log(sp["close"]))

    ed = pd.read_csv(ED)
    ed["date"] = pd.to_datetime(ed["date"])
    ed = ed.groupby("date")["count_8k"].sum()
    sp["c"] = sp["date"].map(ed).fillna(0.0).astype(float)
    g = sp["c"].shift(1).rolling(lookback, min_periods=lookback)
    sp["m"] = g.mean()
    sp["s"] = g.std(ddof=1)
    sp["z"] = (sp["c"] - sp["m"]) / sp["s"]
    d = sp[(sp["date"] >= pd.Timestamp(start)) & (sp["date"] <= pd.Timestamp(end))]
    miss_z = int(d["z"].isna().sum())
    d = d.dropna(subset=["z", "y"]).reset_index(drop=True)
    return d["date"].to_numpy(), d["z"].to_numpy(float), d["y"].to_numpy(float), sp["c"].mean(), miss_z


def f_stat(z, y):
    v = np.var(z)
    if v == 0:
        return np.nan
    return float(np.mean((z - z.mean()) * (y - y.mean())) / v)


def pboot_val(z, y, f, seed, block=BLOCK, nb=2000):
    rng = np.random.default_rng(seed)
    n = len(y)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(z[ii], y[ii])
    p = float((np.sum(np.abs(out - f) >= abs(f)) + 1) / (nb + 1))
    return out, p


def main(mode="main"):
    dates, z, y, cmean, miss_z = load()
    n = len(y)
    if mode == "power":
        f = f_stat(z, y)
        out, _ = pboot_val(z, y, f, SEED_B, nb=400)
        se = float(np.nanstd(out, ddof=1))
        print(json.dumps({"experiment": "e621_cc2_8k_disclosure", "rows": n,
                          "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    if mode == "sens":
        f = f_stat(z, y)
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v, p = pboot_val(z, y, f, sd, block=blk, nb=1000)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4), "p": round(p, 4)}
        for lb in (126, 504):
            dt, zz, yy, _, _ = load(lookback=lb)
            out[f"lookback{lb}"] = {"f": round(f_stat(zz, yy), 4), "n": len(yy)}
        h = np.arange(n) < n // 2
        out["halves"] = {"f1": round(f_stat(z[h], y[h]), 4), "f2": round(f_stat(z[~h], y[~h]), 4)}
        q90, q10 = np.percentile(z, 90), np.percentile(z, 10)
        out["top10_bottom10"] = {"mean_y_top_bp": round(float(y[z >= q90].mean()), 2),
                                 "mean_y_bot_bp": round(float(y[z <= q10].mean()), 2),
                                 "n_top": int((z >= q90).sum()), "n_bot": int((z <= q10).sum())}
        out["rho1_z"] = round(float(pd.Series(z).autocorr(1)), 4)
        out["rho1_y"] = round(float(pd.Series(y).autocorr(1)), 4)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return
    if mode == "selftest":
        rng = np.random.default_rng(7)
        zz = rng.normal(size=1200); yy = -10.0 * zz + rng.normal(0, 40, size=1200)
        f = f_stat(zz, yy)
        v, p = pboot_val(zz, yy, f, 11, block=63, nb=200)
        chk = {"synthetic_f": round(f, 4), "expect": -10.0, "p_range": bool(0 <= p <= 1),
               "boot_size": [len(v), int(v.shape[0])], "f_zero": round(f_stat(np.ones(10), np.arange(10.0)), 4)}
        print(json.dumps(chk, ensure_ascii=False))
        (D / "selftest_out.txt").write_text(json.dumps(chk, ensure_ascii=False, indent=1))
        return

    f = f_stat(z, y)
    v, p = pboot_val(z, y, f, SEED_B, nb=B)
    se = float(np.nanstd(v, ddof=1))
    h = np.arange(n) < n // 2
    h1, h2 = f_stat(z[h], y[h]), f_stat(z[~h], y[~h])
    mid = str(dates[h][-1].astype('datetime64[D]'))
    res = {"experiment": "e621_cc2_8k_disclosure", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4), "half_cut": mid,
           "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))],
           "miss_z": miss_z, "cmean": round(float(cmean), 1)}
    if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        verdict = "규칙 1 — 공시 급증 뒤 수익이 낮다"
    elif abs(f) < DELTA and K_MDE * se <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    elif f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        verdict = "규칙 3 — 반대"
    else:
        verdict = "규칙 4 — 그 밖"
    res["verdict"] = verdict
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
