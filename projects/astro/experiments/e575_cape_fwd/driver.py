"""e575 — Bc1 버블 탐지: CAPE가 높은 달 다음 12개월 실질 수익이 낮은가.

f = mean(y | CAPE 상위 20%) - mean(y | CAPE 하위 20%), y = 12개월 앞 실질 가격수익 (%p).
자료: shiller_ie_data_monthly (1871-01~2026-10, sp_price·cpi·cape).
겹침(12개월)을 반영해 24개월 블록 부트로 SE를 낸다.

사용: python driver.py [power|main|sens|selftest]
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
SH = ROOT / "data/raw/shiller_ie_data_monthly.csv"

START, END = "1871-02", "2016-10"
HALF = "1950-01"
DELTA = 20.00
K_MDE, BLOCK, B = 2.8, 60, 2000
SEED_B = 575001


def load():
    d = pd.read_csv(SH)[["month", "sp_price", "cpi", "cape"]].dropna()
    d["real"] = d["sp_price"] / d["cpi"]
    d["fwd"] = (d["real"].shift(-120) / d["real"] - 1) * 100
    d = d.dropna(subset=["fwd", "cape"]).reset_index(drop=True)
    d = d[(d["month"] >= START) & (d["month"] <= END)].reset_index(drop=True)
    return d


def f_stat(d):
    q_hi = d["cape"].quantile(0.8)
    q_lo = d["cape"].quantile(0.2)
    a = d.loc[d["cape"] >= q_hi, "fwd"]
    b = d.loc[d["cape"] <= q_lo, "fwd"]
    return float(a.mean() - b.mean()), len(a), len(b)


def boot(d, n, nb, seed):
    rng = np.random.default_rng(seed)
    out = []
    for _ in range(nb):
        st = rng.integers(0, n, int(np.ceil(n / BLOCK)))
        ii = ((st[:, None] + np.arange(BLOCK)[None, :]) % n).ravel()[:n]
        out.append(f_stat(d.iloc[ii])[0])
    return np.array(out)


def main(mode="main"):
    d = load()
    n = len(d)
    if mode == "power":
        v = boot(d, n, 400, SEED_B)
        se = float(np.nanstd(v, ddof=1))
        print(json.dumps({"experiment": "e575_cape_fwd", "rows": n, "dates": [d.month.iloc[0], d.month.iloc[-1]],
                          "sd_fwd": round(float(d.fwd.std(ddof=1)), 3),
                          "se_boot400": round(se, 4), "mde": round(K_MDE * se, 4),
                          "delta": DELTA, "feasible": bool(K_MDE * se <= DELTA)}, indent=1))
        return
    f, n1, n0 = f_stat(d)
    v = boot(d, n, B, SEED_B)
    se = float(v.std(ddof=1))
    p = float((np.sum(np.abs(v - f) >= abs(f)) + 1) / (len(v) + 1))
    h = (d["month"] < HALF).to_numpy()
    h1 = f_stat(d[h])[0]; h2 = f_stat(d[~h])[0]
    res = {"experiment": "e575_cape_fwd", "rows": n, "dates": [d.month.iloc[0], d.month.iloc[-1]],
           "f": round(f, 4), "se": round(se, 4), "mde": round(K_MDE * se, 4), "delta": DELTA, "p": p,
           "ci": [round(float(np.percentile(v, 2.5)), 4), round(float(np.percentile(v, 97.5)), 4)],
           "half1": round(h1, 4), "half2": round(h2, 4), "n_hi": n1, "n_lo": n0,
           "q_hi": round(float(d["cape"].quantile(0.8)), 2), "q_lo": round(float(d["cape"].quantile(0.2)), 2)}
    res["verdict"] = ("규칙 1 — CAPE 높을수록 다음 해 낮다" if f <= -DELTA and p < .05 and h1 < 0 and h2 < 0
                      else "규칙 2 — 차이 없음" if abs(f) < DELTA and K_MDE * se <= DELTA
                      else "규칙 3 — 반대(높을수록 높다)" if f >= DELTA and p < .05 and h1 > 0 and h2 > 0
                      else "규칙 4 — 그 밖")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "main")
