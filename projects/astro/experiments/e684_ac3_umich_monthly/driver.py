"""e684 — Ac3 뉴스·센티먼트: 미시간대 소비자심리(UMCSENT)의 12개월 로그변화가 클수록 다음 달 S&P 500 총수익이 높은가.

f = slope(y on x), x = 100·ln(UMCSENT_t/UMCSENT_{t−12}) (12개월 로그변화, %p), y = 다음 달 S&P 500 총수익 %p/월.
월별 자료: umcsent_fred_m_20261220(1952-11~2026-11), sp500_tr_yahoo_1d 월말 종가. δ* 0.05 %p/월 per 1%p.
블록 6개월 부트 B=2,000, 시드 684001.
사용: /home/rakazo/venv/bin/python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
UM = ROOT / "data/raw/umcsent_fred_m_20261220.csv"
TR = ROOT / "data/raw/sp500_yahoo_1d.csv"

DELTA = 0.05
K_MDE, BLOCK, B = 2.8, 6, 2000
SEED_B = 684001
HALF = "1990-01-01"


def load():
    u = pd.read_csv(UM)
    u = u.rename(columns={u.columns[0]: "date", u.columns[1]: "v"})
    u["date"] = pd.to_datetime(u["date"], errors="coerce")
    u["v"] = pd.to_numeric(u["v"], errors="coerce")
    u = u.dropna().sort_values("date").drop_duplicates("date").reset_index(drop=True)
    u["m"] = u["date"].dt.to_period("M")
    us = u.set_index("m")["v"]
    tr = pd.read_csv(TR, parse_dates=["date"])[["date", "close"]].dropna()
    tr["m"] = tr["date"].dt.to_period("M")
    mt = tr.sort_values("date").groupby("m")["close"].last()
    r = 100.0 * (mt / mt.shift(1) - 1.0)
    idx = sorted(set(us.index) & set(r.index))
    df = pd.DataFrame({"m": idx})
    df["u"] = us.reindex(idx).to_numpy()
    df["ret"] = r.reindex(idx).to_numpy()
    df["x"] = 100.0 * np.log(df["u"] / df["u"].shift(12))
    df["y"] = df["ret"].shift(-1)
    df["date"] = df["m"].dt.to_timestamp()
    return df.dropna(subset=["x", "y"]).reset_index(drop=True)


def f_stat(x, y):
    xm = x - x.mean()
    return float((xm * (y - y.mean())).sum() / (xm * xm).sum())


def boot(x, y, nb, seed, block=BLOCK):
    n = len(x)
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    for b in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / block)))
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(x[ii], y[ii])
    return out


def main(mode="main"):
    df = load()
    x = df["x"].to_numpy(float)
    y = df["y"].to_numpy(float)
    n = len(df)
    if mode == "power":
        v = boot(x, y, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        out = {"experiment": "e684_ac3_umich_monthly", "rows": n,
               "dates": [str(df["date"].iloc[0].date()), str(df["date"].iloc[-1].date())],
               "x_sd": round(float(x.std(ddof=1)), 4), "se_boot400": round(se, 4),
               "mde": round(K_MDE * se, 4), "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}
        print(json.dumps(out, indent=1))
        (D / "power_out.txt").write_text(json.dumps(out, indent=1))
        return
    f = f_stat(x, y)
    if mode == "selftest":
        c = np.polyfit(x, y, 1)[0]
        out = {"f": round(f, 4), "direct_ok": bool(abs(f - c) < 1e-9), "rows": n,
               "first": str(df["date"].iloc[0].date()), "last": str(df["date"].iloc[-1].date()),
               "x_range": [round(float(x.min()), 2), round(float(x.max()), 2)]}
        print(json.dumps(out, indent=1))
        (D / "selftest_out.txt").write_text(json.dumps(out, indent=1))
        return
    if mode == "sens":
        out = {}
        for blk, sd in ((3, SEED_B + 1), (6, SEED_B + 4), (12, SEED_B + 2), (24, SEED_B + 3)):
            v = boot(x, y, 1000, sd, block=blk)
            out["block%d" % blk] = {"se": round(float(v.std(ddof=1)), 4),
                                    "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        yrs = df["date"].dt.year.to_numpy()
        for a, b in ((1955, 1979), (1980, 1999), (2000, 2012), (2013, 2026)):
            m = (yrs >= a) & (yrs <= b)
            if m.sum() > 30:
                out["%d_%d" % (a, b)] = round(f_stat(x[m], y[m]), 4)
        print(json.dumps(out, indent=1))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1))
        return
    v = boot(x, y, B, SEED_B)
    se = float(v.std(ddof=1))
    mde = K_MDE * se
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    lo, hi = np.percentile(v - f, [2.5, 97.5])
    cut = pd.Timestamp(HALF)
    m1 = (df["date"] < cut).to_numpy()
    f1 = f_stat(x[m1], y[m1]); f2 = f_stat(x[~m1], y[~m1])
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
    out = {"experiment": "e684_ac3_umich_monthly", "window": [str(df["date"].iloc[0].date()), str(df["date"].iloc[-1].date())],
           "rows": n, "f": round(f, 4), "se": round(se, 4), "mde": round(mde, 4), "delta": DELTA,
           "p_boot": round(p, 4), "ci95": [round(f + lo, 4), round(f + hi, 4)],
           "half": {"split": HALF, "f1": round(f1, 4), "f2": round(f2, 4)},
           "verdict": {"1": "규칙 1 — 가설 방향", "2": "규칙 2 — 차이 없음", "3": "규칙 3 — 반대 방향",
                       "4": "규칙 4 — 그 밖", "폐기": "검정력 폐기 — 판정 없음"}[rule], "rule": rule,
           "feasible": bool(mde <= DELTA)}
    print(json.dumps(out, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
