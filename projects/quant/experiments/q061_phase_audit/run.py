#!/usr/bin/env python3
"""q061 — 월말 결정일은 다른 위상보다 우월한가.

사전등록: projects/quant/prereg.md §q061_phase_audit (1c9360a).

f = CAGR(k=0) − 중앙값(CAGR(k≠0)). 위상 k = 월말 + k 거래일, 11개 격자.
공통 창(11개 곡선 교집합), 배율 1.0, 5bp, 결정일 종가.
"""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

HI = "2026-11-30"
KS = [-10, -8, -6, -4, -2, 0, 2, 4, 6, 8, 10]
THR = 0.50
ALPHA = 0.10
NBOOT, BLOCK = 2000, 12
SEED = 20261203

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402


def metrics(r: np.ndarray) -> tuple[float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd


def curve(k: int) -> pd.Series:
    b = Q6B.monthly_books(k)
    r = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
    r.index = pd.DatetimeIndex(r.index)
    return r.sort_index()


def block_index(idx: pd.DatetimeIndex) -> list[np.ndarray]:
    per = pd.PeriodIndex(idx, freq="M")
    uniq = list(dict.fromkeys(per))
    out = []
    for i in range(0, len(uniq), BLOCK):
        block = set(uniq[i:i + BLOCK])
        out.append(np.where(per.isin(list(block)))[0])
    return out


def main() -> int:
    A.COST_BPS = 5.0
    raw = {k: curve(k) for k in KS}

    idx = None
    for r in raw.values():
        idx = r.index if idx is None else idx.intersection(r.index)
    idx = idx.sort_values()
    idx = idx[(idx >= "2004-01-02") & (idx <= HI)]
    arr = {k: raw[k].reindex(idx).fillna(0.0).to_numpy(float) for k in KS}

    cagr = {k: metrics(arr[k])[0] for k in KS}
    mdd = {k: metrics(arr[k])[1] for k in KS}
    med = float(np.median([cagr[k] for k in KS if k != 0]))
    f = cagr[0] - med
    order = sorted(KS, key=lambda k: -cagr[k])
    rank = order.index(0) + 1

    blocks = block_index(idx)
    rng = np.random.default_rng(SEED)
    nb = len(blocks)
    ge = 0
    for _ in range(NBOOT):
        pick = rng.integers(0, nb, nb)
        ii = np.concatenate([blocks[j] for j in pick])
        c = {k: metrics(arr[k][ii])[0] for k in KS}
        m = float(np.median([c[k] for k in KS if k != 0]))
        ge += (c[0] - m) >= THR

    p_ge = ge / NBOOT
    dependent = bool(f > THR and rank == 1 and p_ge < ALPHA)
    verdict = "위상 의존" if dependent else "날짜 운 아님"

    res = {
        "window": [str(idx[0].date()), str(idx[-1].date())],
        "days": int(len(idx)),
        "thr": THR, "alpha": ALPHA,
        "rank": int(rank), "order": [int(k) for k in order],
        "median_cagr": round(med, 2),
        "f": round(f, 2), "p_f_ge_thr": round(p_ge, 3),
        "phase": {str(k): {"cagr": round(cagr[k], 2), "mdd": round(mdd[k], 2)} for k in KS},
        "verdict": verdict,
    }
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
