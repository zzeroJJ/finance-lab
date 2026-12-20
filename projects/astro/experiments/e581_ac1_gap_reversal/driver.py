"""e581 — Ac1 장중·시가종가: 개장 갭이 그날 장중에 되돌려지는가 (SPY 1993~2026).

f = -100 * beta (bp per 100bp gap), beta from OLS: intra_t = a + beta * gap_t + e.
gap_t   = 1e4*ln((Open_t*adjF_t)/AdjClose_{t-1})  (배당 조정 포함 야간 수익)
intra_t = 1e4*ln(AdjClose_t/(Open_t*adjF_t)) = 1e4*ln(Close_t/Open_t)
양수 f = 갭 되돌림(개장 갭의 반대 방향으로 장중이 움직임).
자료: spy_yahoo_1d.csv. 채움 행(Open_t == Close_{t-1} 비조정)은 주 표본에서 뺀다.
사용: python driver.py [power|main|sens]
power 모드는 SE·MDE·행수만 출력하고 f 점값은 내지 않는다.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SPY = ROOT / "data/raw/spy_yahoo_1d.csv"
START, END = "1993-01-29", "2026-12-18"
HALF = "2010-01-01"
DELTA = 10.00
K_MDE, BLOCK, B = 2.8, 21, 2000
SEED_B = 581001


def load(drop_fill=True):
    d = pd.read_csv(SPY, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    d = d[(d["date"] >= START) & (d["date"] <= END)].reset_index(drop=True)
    prev_close = d["close"].shift(1)
    fill = (d["open"] == prev_close)
    fill.iloc[0] = False
    d["fill"] = fill
    fac = d["adjclose"] / d["close"]
    d["open_adj"] = d["open"] * fac
    d["gap"] = 1e4 * np.log(d["open_adj"] / d["adjclose"].shift(1))
    d["intra"] = 1e4 * np.log(d["adjclose"] / d["open_adj"])
    d = d.iloc[1:].reset_index(drop=True)  # 첫 행은 전일 종가 기준으로만 쓴다
    n_before = len(d)
    n_fill = int(d["fill"].sum())
    if drop_fill:
        d = d[~d["fill"]].reset_index(drop=True)
    return d, n_before, n_fill


def f_stat(x, y):
    xm, ym = x.mean(), y.mean()
    sxx = np.dot(x - xm, x - xm)
    if sxx <= 0:
        return np.nan
    beta = np.dot(x - xm, y - ym) / sxx
    return float(-100.0 * beta)


def boot(x, y, n, nb, seed, block=BLOCK):
    rng = np.random.default_rng(seed)
    out = np.empty(nb)
    nb_blocks = int(np.ceil(n / block))
    for b in range(nb):
        st = rng.integers(0, n, nb_blocks)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        out[b] = f_stat(x[ii], y[ii])
    return out


def selftest(d):
    x, y = d["gap"].to_numpy(float), d["intra"].to_numpy(float)
    rng = np.random.default_rng(581999)
    f0 = f_stat(x, y)
    # (a) 직접 계산: 공분산/분산
    xs = x - x.mean(); ys = y - y.mean()
    direct = -100.0 * (xs @ ys) / (xs @ xs)
    # (c) 장난감: y에 -0.05*x를 더하면 f가 +5.00 올라야 한다
    f_toy = f_stat(x, y - 0.05 * x)
    # (d) 장난감: 순수 잡음
    f_null = f_stat(x, rng.normal(0, 80, len(x)))
    full, _, _ = load(drop_fill=False)
    cc = 1e4 * np.log(full["adjclose"] / full["adjclose"].shift(1))
    res = {"f_direct_diff": abs(f0 - direct),
           "toy_shift_plus5": f_toy - f0,
           "toy_null_f": round(f_null, 4),
           "gap_plus_intra_equals_cc": float(np.max(np.abs(
               (full["gap"] + full["intra"] - cc).iloc[1:]))) }
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "selftest.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def main(mode="main"):
    d, n_before, n_fill = load(drop_fill=True)
    x = d["gap"].to_numpy(float)
    y = d["intra"].to_numpy(float)
    n = len(d)
    dates = d["date"].to_numpy()
    base = {"experiment": "e581_ac1_gap_reversal", "n_before_fill_drop": n_before, "n_fill": n_fill,
            "fill_rate": round(n_fill / n_before, 4), "rows": n,
            "dates": [str(dates[0].astype('datetime64[D]')), str(dates[-1].astype('datetime64[D]'))]}
    if mode == "power":
        v = boot(x, y, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({**base, "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        (D / "power_out.txt").write_text(json.dumps({**base, "se_boot400": round(se, 4),
                                                      "mde": round(K_MDE * se, 4), "delta": DELTA,
                                                      "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    if mode == "selftest":
        selftest(d)
        return
    f = f_stat(x, y)
    if mode == "sens":
        out = {}
        for blk, sd in ((63, SEED_B + 1), (126, SEED_B + 2), (21, SEED_B + 3)):
            v = boot(x, y, n, 1000, sd, block=blk)
            out[f"block{blk}"] = {"se": round(float(np.nanstd(v, ddof=1)), 4),
                                  "f": round(f, 4),
                                  "p": round(float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1)), 4)}
        m = dates >= np.datetime64(HALF)
        out["half1"] = round(f_stat(x[~m], y[~m]), 4)
        out["half2"] = round(f_stat(x[m], y[m]), 4)
        m12 = dates >= np.datetime64("2012-01-01")
        out["from2012_f"] = round(f_stat(x[m12], y[m12]), 4)
        out["from2012_rows"] = int(m12.sum())
        # 채움 행 포함
        dk, _, _ = load(drop_fill=False)
        out["with_fill_f"] = round(f_stat(dk["gap"].to_numpy(float), dk["intra"].to_numpy(float)), 4)
        out["with_fill_rows"] = int(len(dk))
        out["gap_sd"] = round(float(x.std(ddof=1)), 2)
        out["intra_sd"] = round(float(y.std(ddof=1)), 2)
        out["gap_mean"] = round(float(x.mean()), 2)
        out["intra_mean"] = round(float(y.mean()), 2)
        print(json.dumps(out, indent=1, ensure_ascii=False))
        (D / "sens_out.txt").write_text(json.dumps(out, indent=1, ensure_ascii=False))
        return

    v = boot(x, y, n, B, SEED_B)
    se = float(np.nanstd(v, ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = dates < np.datetime64(HALF)
    h1 = f_stat(x[h], y[h]); h2 = f_stat(x[~h], y[~h])
    res = {**base, "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4),
           "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4),
           "gap_mean_bp": round(float(x.mean()), 2), "intra_mean_bp": round(float(y.mean()), 2)}
    res["verdict"] = ("규칙 1 — 갭 되돌림 있음" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 갭 지속(반대)" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
