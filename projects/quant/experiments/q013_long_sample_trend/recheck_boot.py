"""q013 부트스트랩 재계산: 워밍업 결함을 고친 판(재표집 경로 앞에 12개월 burn-in을 붙인다).

실행: /home/rakazo/venv/bin/python recheck_boot.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import run as q13

HERE = Path(__file__).resolve().parent
SEED = 20261116
REPS = 2000
BLOCK = 24


def cagr_arr(x: np.ndarray) -> float:
    return float(np.prod(1 + x) ** (12.0 / len(x)) - 1) * 100


def mdd_arr(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    return float((eq / np.maximum.accumulate(eq) - 1).min()) * 100


def book_ret(pr: np.ndarray, rs: np.ndarray, rb: np.ndarray, w: int, cost: float) -> np.ndarray:
    p = np.cumprod(1 + pr)
    s = pd.Series(p).rolling(w, min_periods=w).mean().to_numpy()
    sig = np.where(np.isnan(s), np.nan, (p > s).astype(float))
    wgt = np.concatenate([[np.nan], sig[:-1]])
    wgt = np.where(np.isnan(wgt), 0.0, wgt)
    r = wgt * rs + (1 - wgt) * rb
    turn = np.abs(np.diff(np.concatenate([[0.0], wgt])))
    return r - turn * cost


def one(d: pd.DataFrame, lo: str, hi: str, w: int, rng, burn: int = 12) -> dict:
    seg = d.loc[lo:hi]
    pr = seg["pr"].to_numpy(); rs = seg["r_stock"].to_numpy(); rb = seg["r_bond"].to_numpy()
    n = len(seg)
    nb = int(np.ceil((n + burn) / BLOCK))
    out = np.empty(REPS)
    for i in range(REPS):
        starts = rng.integers(0, n - BLOCK + 1, nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in starts])[: n + burn]
        a = book_ret(pr[idx], rs[idx], rb[idx], w, q13.COST_BPS / 1e4)[burn:]
        b = rs[idx][burn:]
        out[i] = cagr_arr(a) - cagr_arr(b)
    return {"p_le0": round(float((out <= 0).mean()), 4), "median": round(float(np.median(out)), 2),
            "q05": round(float(np.quantile(out, 0.05)), 2), "q95": round(float(np.quantile(out, 0.95)), 2)}


def main() -> int:
    data = pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True)
    rng = np.random.default_rng(SEED)
    out = {"burn_in_months": 12, "reps": REPS, "block": BLOCK,
           "note": "재표집 경로 앞 12개월로 SMA를 데운 뒤 그 뒤 n개월로 판정. q013 본문 p 0.4795의 정정판."}
    out["pre_T12"] = one(data, *q13.PRE, 12, rng)
    out["post_T12"] = one(data, *q13.POST, 12, rng)
    out["pre_T6"] = one(data, *q13.PRE, 6, rng)
    out["pre_T24"] = one(data, *q13.PRE, 24, rng)
    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    (HERE / "recheck_boot.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
