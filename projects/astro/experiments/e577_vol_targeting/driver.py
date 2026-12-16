"""e577 — Db3 변동성 타깃: 변동성 타기팅 전략이 사고보유보다 샤프가 높은가.

f = SR(vol-target) - SR(buy&hold), 연율화 샤프 차이.
w_t = min(1, 10% / sigma_{t-1}), sigma = 직전 20거래일 일별 수익의 연율화 표준편차.
S&P500 일별 1928-01-03~2026-10-22. rf = 0 (초과수익 근사, 가격지수).

사용: python driver.py [power|main|sens|selftest]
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
DELTA = 0.20
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 577001
TARGET = 0.10
WIN = 20


def load():
    d = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    d = d.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    d["gap"] = d["Date"].diff().dt.days.fillna(99)
    d["r"] = d["Close"].pct_change()
    d = d[(d["gap"] <= 10)].dropna(subset=["r"]).reset_index(drop=True)
    d = d[(d["Date"] >= START) & (d["Date"] <= END)].reset_index(drop=True)
    d["sig"] = d["r"].rolling(WIN).std().shift(1) * np.sqrt(252)
    d["w"] = np.clip(TARGET / d["sig"], 0, 1)
    d = d.dropna(subset=["sig"]).reset_index(drop=True)
    return d


def sharpe(x):
    s = x.std(ddof=1)
    return 0.0 if s == 0 else float(x.mean() / s * np.sqrt(252))


def f_stat(d):
    return sharpe(d["w"] * d["r"]) - sharpe(d["r"])


def main(mode="main"):
    d = load()
    n = len(d)
    if mode == "power":
        rng = np.random.default_rng(SEED_B)
        vals = []
        for _ in range(200):
            st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
            ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
            vals.append(f_stat(d.iloc[ii]))
        se = float(np.nanstd(vals, ddof=1))
        print(json.dumps({"experiment": "e577_vol_targeting", "rows": n, "se_boot200": round(se, 4),
                          "mde": round(K_MDE * se, 4), "delta": DELTA,
                          "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    f = f_stat(d)
    rng = np.random.default_rng(SEED_B)
    vals = []
    for _ in range(B):
        st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
        ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
        vals.append(f_stat(d.iloc[ii]))
    v = np.array(vals)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = (d["Date"] < np.datetime64(HALF)).to_numpy()
    h1 = f_stat(d[h]); h2 = f_stat(d[~h])
    res = {"experiment": "e577_vol_targeting", "rows": n, "f": round(f, 4), "se": round(se, 4),
           "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "sr_bh": round(sharpe(d["r"]), 4), "sr_vt": round(sharpe(d["w"] * d["r"]), 4),
           "mean_w": round(float(d["w"].mean()), 3)}
    res["verdict"] = ("규칙 1 — 변동성 타기팅이 샤프를 올린다" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
