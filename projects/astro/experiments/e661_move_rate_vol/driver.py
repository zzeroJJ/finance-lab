"""e661 — Bc3? 새 축(MOVE): 미국 금리 변동성(MOVE)이 높은 날일수록 다음 21거래일 S&P 500 총수익이 낮은가.

x_t = MOVE_t (ICE BofA MOVE 지수 종가, 2002-11-12~2026-12-21)
y_t = 1e4·ln(TR_{t+21}/TR_t)/21 bp/일, TR = sp500_tr_yahoo_1d adjclose (S&P 500 총수익)
f = 10·slope(y on x) bp/일 per 10 MOVE points (OLS, 절편 포함).
가설: f < 0 (금리 변동성 높을수록 다음 21거래일 주식 수익 낮다).
BLOCK=63, B=2000, seed=661001.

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
MOVE = ROOT / "data/raw/move_yahoo_1d.csv"
TR = ROOT / "data/raw/sp500_tr_yahoo_1d.csv"
SPX = ROOT / "data/raw/sp500_yahoo_1d.csv"

DELTA = 1.50
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 661001
HALF = "2014-01-01"
H = 21


def load():
    mv = pd.read_csv(MOVE, parse_dates=["date"])
    mv = mv.drop_duplicates("date").sort_values("date")
    mv = mv.dropna(subset=["close"])
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.drop_duplicates("date").sort_values("date")
    df = tr.merge(mv[["date", "close"]], on="date", how="inner").reset_index(drop=True)
    logc = np.log(df["adjclose"].to_numpy(float))
    n = len(df)
    y = np.full(n, np.nan)
    y[: n - H] = 1e4 * (logc[H:] - logc[: n - H]) / H
    x = df["close"].to_numpy(float)
    ok = np.isfinite(y) & np.isfinite(x)
    if ok.sum() != n:
        df = df.loc[ok].reset_index(drop=True)
        y = y[ok]
        x = x[ok]
    return df, x, y


def f_stat(x, y):
    xm = x - x.mean()
    ym = y - y.mean()
    vx = float(xm @ xm)
    if vx <= 0:
        return np.nan
    b = float(xm @ ym) / vx
    return 10.0 * b


def boot(x, y, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(x[ii], y[ii])
    return out


def bh_total(start, end):
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    tr = tr.sort_values("date").drop_duplicates("date")
    tr = tr[(tr["date"] >= start) & (tr["date"] <= end)]
    c = tr["adjclose"].to_numpy(float)
    mult = c[-1] / c[0]
    yrs = len(c) / 252.0
    cagr = mult ** (1 / yrs) - 1
    peak = np.maximum.accumulate(c)
    mdd = float((c / peak - 1).min())
    return {"multiple": round(float(mult), 4), "cagr_pct": round(float(cagr * 100), 4),
            "mdd_pct": round(float(mdd * 100), 4),
            "window": [str(tr["date"].iloc[0].date()), str(tr["date"].iloc[-1].date())]}


def main(mode="main"):
    df, x, y = load()
    n = len(x)
    if mode == "power":
        v = boot(x, y, n, 400, SEED_B)
        se = float(np.std(v, ddof=1))
        out = {"experiment": "e661_move_rate_vol", "rows": n,
               "dates": [str(df["date"].iloc[0].date()), str(df["date"].iloc[-1].date())],
               "x_range": [round(float(x.min()), 2), round(float(x.max()), 2)],
               "se_400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return

    f = f_stat(x, y)
    dts = df["date"]

    if mode == "selftest":
        xm = x - x.mean(); ym = y - y.mean()
        b_direct = float(xm @ ym / (xm @ xm))
        f_direct = 10.0 * b_direct
        rt = y + 0.01 * x  # +0.1 bp/day slope -> 10*0.01=0.1
        out = {"direct_f": round(f, 4), "match": bool(abs(f - f_direct) < 1e-9),
               "toy_shift_delta_f": round(f_stat(x, rt) - f, 4),
               "rows": n, "first": str(dts.iloc[0].date()), "last": str(dts.iloc[-1].date()),
               "x_min": round(float(x.min()), 2), "x_max": round(float(x.max()), 2)}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return

    if mode == "sens":
        out = {}
        for blk, sd in ((21, SEED_B + 1), (126, SEED_B + 2), (252, SEED_B + 3), (63, SEED_B + 4)):
            v = boot(x, y, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.std(v, ddof=1)), 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        q10, q90 = np.percentile(x, [10, 90])
        hi = x >= q90
        lo = x <= q10
        out["top10_vs_bottom10"] = {"n_hi": int(hi.sum()), "n_lo": int(lo.sum()),
                                     "f_diff_bp_day": round(float(y[hi].mean() - y[lo].mean()), 4)}
        q20, q80 = np.percentile(x, [20, 80])
        out["top20_vs_bottom20"] = {"f_diff_bp_day": round(float(y[x >= q80].mean() - y[x <= q20].mean()), 4)}
        d = dts.dt.year.to_numpy()
        for a, b in ((2003, 2012), (2013, 2019), (2020, 2026)):
            mm = (d >= a) & (d <= b)
            out[f"{a}_{b}"] = {"f": round(float(f_stat(x[mm], y[mm])), 4), "n": int(mm.sum())}
        cm = ~(((dts >= "2007-10-01") & (dts <= "2009-06-30")) | ((dts >= "2020-02-02") & (dts <= "2020-06-30")))
        out["excl_crisis"] = {"f": round(float(f_stat(x[cm], y[cm])), 4)}
        out["bh_tr"] = bh_total(dts.iloc[0], dts.iloc[-1] + pd.Timedelta(days=31))
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    v = boot(x, y, n, B, SEED_B)
    se = float(np.std(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    qlo, qhi = np.percentile(v - f, [2.5, 97.5])
    m1 = (dts < pd.Timestamp(HALF)).to_numpy()
    m2 = ~m1
    f1 = f_stat(x[m1], y[m1])
    f2 = f_stat(x[m2], y[m2])
    if f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 1 — 가설 방향(금리 변동성 높을수록 다음 21거래일 S&P 수익 낮음)"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 차이 없음"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 3 — 반대 방향"
    else:
        verdict = "규칙 4 — 그 밖"
    out = {"experiment": "e661_move_rate_vol",
           "window": [str(dts.iloc[0].date()), str(dts.iloc[-1].date())],
           "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4),
           "delta": DELTA, "p_boot": round(p, 4),
           "ci95": [round(f + qlo, 4), round(f + qhi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4),
                    "n1": int(m1.sum()), "n2": int(m2.sum())},
           "x_mean": round(float(x.mean()), 2), "x_sd": round(float(x.std(ddof=1)), 2),
           "mean_y_bp": round(float(y.mean()), 4),
           "verdict": verdict, "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
