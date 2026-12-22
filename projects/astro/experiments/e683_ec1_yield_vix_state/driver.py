"""e683 — Ec1 상태의존: 10년 금리 상승이 다음 21거래일 S&P 500 총수익에 미치는 부정적 효과가 VIX 20 이상일 때 더 큰가.

f = slope_low − slope_high, slope = OLS slope(y on x), x = 100·ΔDGS10(21거래일, bp), y = 다음 21거래일 S&P TR 일평균 bp/일.
low = VIX_t < 20, high = VIX_t ≥ 20 (고정 문턱). 양수 = VIX 높을 때 금리 상승 효과가 더 음.
δ* 1.00 bp/일 per 100bp. 블록 63일 부트 B=2,000, 시드 683001.
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
RAW = ROOT / "data/raw"
SPTR = RAW / "sp500_tr_yahoo_1d.csv"
DGS = RAW / "DGS10.csv"
VIX = RAW / "vix_yahoo_1d.csv"

DELTA = 0.5
K_MDE, BLOCK, B = 2.8, 63, 2000
SEED_B = 683001
HALF = "2008-01-02"
H = 21
STATE = 20.0


def load():
    sp = pd.read_csv(SPTR, parse_dates=["date"])[["date", "adjclose"]].dropna()
    sp = sp.sort_values("date").drop_duplicates("date").reset_index(drop=True)
    sp["lp"] = np.log(sp["adjclose"].to_numpy(float))
    sp["y"] = np.full(len(sp), np.nan)
    n = len(sp)
    sp.loc[: n - 2 - H, "y"] = 1e4 * (sp["lp"].to_numpy()[1 + H:] - sp["lp"].to_numpy()[1: n - H]) / H
    dg = pd.read_csv(DGS)
    dg = dg.rename(columns={dg.columns[0]: "date", "DGS10": "v"})
    dg["date"] = pd.to_datetime(dg["date"], errors="coerce")
    dg["v"] = pd.to_numeric(dg["v"], errors="coerce")
    dg = dg.dropna().sort_values("date").reset_index(drop=True)
    m = pd.merge_asof(sp.sort_values("date"), dg[["date", "v"]], on="date", direction="backward", tolerance=pd.Timedelta(days=7))
    m["x"] = 100.0 * (m["v"] - m["v"].shift(21))
    vx = pd.read_csv(VIX, parse_dates=["date"])[["date", "close"]].dropna()
    vx = vx.sort_values("date").drop_duplicates("date").rename(columns={"close": "vix"})
    m = pd.merge(m, vx[["date", "vix"]], on="date", how="inner").sort_values("date").reset_index(drop=True)
    m["high"] = m["vix"] >= STATE
    return m[["date", "x", "y", "high", "vix"]].dropna(subset=["x", "y"]).reset_index(drop=True)


def slope(x, y):
    xm = x - x.mean()
    return float((xm * (y - y.mean())).sum() / (xm * xm).sum())


def f_stat(df):
    h = df["high"].to_numpy(bool)
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    return float(slope(x[~h], y[~h]) - slope(x[h], y[h]))


def boot(df, nb, seed, block=BLOCK):
    n = len(df)
    rng = np.random.default_rng(seed)
    h = df["high"].to_numpy(bool)
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        hl = h[ii]
        if hl.all() or (~hl).all():
            out[b] = np.nan
            continue
        out[b] = slope(x[ii][~hl], y[ii][~hl]) - slope(x[ii][hl], y[ii][hl])
    return out


def main(mode="main"):
    df = load()
    n = len(df)
    f = f_stat(df)
    if mode == "power":
        v = boot(df, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e683_ec1_yield_vix_state", "rows": n, "high_share": round(float(df["high"].mean()), 4),
               "dates": [str(df["date"].iloc[0].date()), str(df["date"].iloc[-1].date())],
               "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
               "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "selftest":
        h = df["high"].to_numpy(bool); x = df["x"].to_numpy(float); y = df["y"].to_numpy(float)
        out = {"f": round(f, 4), "low_slope": round(slope(x[~h], y[~h]), 4), "high_slope": round(slope(x[h], y[h]), 4),
               "rows": n, "high": int(h.sum()), "low": int((~h).sum()),
               "first": str(df["date"].iloc[0].date()), "last": str(df["date"].iloc[-1].date())}
        toy = df.copy(); toy["y"] = toy["y"] + 1.0 * toy["high"].astype(float)
        out["toy_delta"] = round(f_stat(toy) - f, 4)
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    v = boot(df, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    lo, hi = np.percentile(v - f, [2.5, 97.5])
    d1 = df[df["date"] < pd.Timestamp(HALF)]
    d2 = df[df["date"] >= pd.Timestamp(HALF)]
    f1 = f_stat(d1); f2 = f_stat(d2)
    if mde > DELTA:
        rule = "폐기"
    elif f >= DELTA and p < .05 and f1 > 0 and f2 > 0:
        rule = "1"
    elif abs(f) < DELTA:
        rule = "2"
    elif f <= -DELTA and p < .05 and f1 < 0 and f2 < 0:
        rule = "3"
    else:
        rule = "4"
    out = {"experiment": "e683_ec1_yield_vix_state", "window": [str(df["date"].iloc[0].date()), str(df["date"].iloc[-1].date())],
           "rows": n, "high": int(df["high"].sum()), "low": int((~df["high"]).sum()),
           "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "low_slope": round(slope(df["x"][~df["high"]], df["y"][~df["high"]]), 4),
           "high_slope": round(slope(df["x"][df["high"]], df["y"][df["high"]]), 4),
           "verdict": {"1": "규칙 1 — 가설 방향", "2": "규칙 2 — 차이 없음", "3": "규칙 3 — 반대 방향",
                       "4": "규칙 4 — 그 밖", "폐기": "검정력 폐기 — 판정 없음"}[rule], "rule": rule,
           "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "sens":
        out2 = {}
        for blk, sd in ((21, SEED_B + 1), (63, SEED_B + 4), (126, SEED_B + 2), (252, SEED_B + 3)):
            vv = boot(df, 1000, sd, block=blk)
            out2["block%d" % blk] = {"se": round(float(np.nanstd(vv, ddof=1)), 4),
                                     "p": round(float((np.sum(np.abs(vv - f) >= abs(f)) + 1) / (len(vv) + 1)), 4)}
        for st in (15.0, 25.0, 30.0):
            hh = df["vix"] >= st
            out2["state%d" % int(st)] = round(float(slope(df["x"][~hh], df["y"][~hh]) - slope(df["x"][hh], df["y"][hh])), 4)
        print(json.dumps(out2, indent=1))
        (D / "sens_out.txt").write_text(json.dumps(out2, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
