"""e574 — Ab1 단기 반전: 전일 하락 다음 날 수익이 전일 상승 다음 날보다 높은가.

f = -100 * b,  b = slf(y_t y_{t-1}) OLS 기울기, y = 1e4*ln(C_t/C_{t-1}) bp.
양수 = 반전(전일 하락 뒤 반등). S&P500 1928-01-03~2026-10-22.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력하고 f 점값을 내지 않는다.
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
DELTA = 5.00
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 574001
CLIP = 2500.0


def load():
    d = pd.read_csv(SP, parse_dates=["Date"])[["Date", "Close"]].dropna()
    d = d.sort_values("Date").drop_duplicates("Date").reset_index(drop=True)
    d["gap"] = d["Date"].diff().dt.days.fillna(99)
    d["y"] = 1e4 * np.log(d["Close"] / d["Close"].shift(1))
    d = d[(d["gap"] <= 10) & d["y"].notna() & (d["y"].abs() <= CLIP)]
    d = d[(d["Date"] >= START) & (d["Date"] <= END)].reset_index(drop=True)
    x = d["y"].to_numpy(float)
    prev = x[:-1]
    cur = x[1:]
    return d["Date"].to_numpy()[1:], cur, prev


def slope(cur, prev):
    v = prev.var()
    if v == 0:
        return np.nan
    return float(np.mean((prev - prev.mean()) * (cur - cur.mean())) / v)


def f_stat(cur, prev):
    return -100.0 * slope(cur, prev)


def boot(cur, prev, n, nb, seed):
    rng = np.random.default_rng(seed)
    i = np.arange(n)
    out = []
    for _ in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
        ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
        out.append(slope(cur[ii], prev[ii]))
    return -100.0 * np.array(out)


def main(mode="main"):
    dt, cur, prev = load()
    n = len(cur)
    if mode == "power":
        # 귀무(기울기 0) 아래 SE: 부트 400회
        v = boot(cur, prev, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e574_st_reversal", "rows": n,
                          "dates": [str(dt[0]), str(dt[-1])],
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    f = f_stat(cur, prev)
    v = boot(cur, prev, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dt < np.datetime64(HALF)
    h1 = f_stat(cur[h], prev[h]); h2 = f_stat(cur[~h], prev[~h])
    # 변동성 채우기: 부트 분포가 f 중심이 아니므로 f 기준 중심화 p
    res = {"experiment": "e574_st_reversal", "rows": n, "dates": [str(dt[0]), str(dt[-1])],
           "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA,
           "p_boot": p, "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4), "half_split": HALF,
           "mean_y": round(float(cur.mean()), 3), "sd_y": round(float(cur.std(ddof=1)), 2)}
    if f >= DELTA and p < .05 and h1 > 0 and h2 > 0:
        res["verdict"] = "규칙 1 — 반전 있음"
    elif abs(f) < DELTA and K_MDE * se <= DELTA:
        res["verdict"] = "규칙 2 — 반전 없음"
    elif f <= -DELTA and p < .05 and h1 < 0 and h2 < 0:
        res["verdict"] = "규칙 3 — 반대(추세 지속)"
    else:
        res["verdict"] = "규칙 4 — 그 밖"
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


def sens():
    dt, cur, prev = load()
    out = {}
    for lab, lo in (("1960", "1960-01-01"), ("1990", "1990-01-01"), ("2010", "2010-01-01")):
        k = dt >= np.datetime64(lo)
        out["from_" + lab] = round(f_stat(cur[k], prev[k]), 4)
    # 전일 상승/하락 조건부 평균
    up = prev > 0
    out["mean_after_down"] = round(float(cur[~up].mean()), 3)
    out["mean_after_up"] = round(float(cur[up].mean()), 3)
    out["n_down"] = int((~up).sum())
    return out


def selftest():
    rng = np.random.default_rng(1)
    prev = rng.normal(size=5000)
    cur = -0.05 * prev + rng.normal(size=5000)
    out = {"toy_f": round(f_stat(cur, prev), 4)}
    out["inject_ok"] = abs(f_stat(cur, prev) - 5.0) < 1.0
    dt, c, p = load()
    out["n"] = len(c)
    out["nan"] = int(np.isnan(c).sum())
    out["b_eq_if_prev0_var"] = None
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "sens":
        print(json.dumps(sens(), indent=1))
    elif mode == "selftest":
        selftest()
    else:
        main(mode)
