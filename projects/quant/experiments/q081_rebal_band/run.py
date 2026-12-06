#!/usr/bin/env python3
"""q081 — 월간 고정 리밸런싱을 밴드로 바꾸면 CAGR이 오르는가.

사전등록: projects/quant/prereg.md §q081_rebal_band.

f = CAGR(후보) − CAGR(기준 C0) [%p, 양수가 개선].
매일 최대 이탈 d = max|h − w| 가 밴드를 넘을 때만 목표로 되돌린다.
창 1988-01-04~2026-11-30, 5bp, 결정일 종가.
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

LO, HI = "1988-01-04", "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
THR = 0.10
MDD_FLOOR = -0.20
ALPHA = 0.10
BANDS = (0.05, 0.10, 0.15)
NBOOT, BLOCK, SEED = 2000, 12, 20261206
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def cagr_of(m: np.ndarray) -> float:
    return float(np.cumprod(1.0 + m)[-1] ** (12.0 / len(m)) - 1.0) * 100.0


def boot_p_cagr(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> float:
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    if k < 2:
        return float("nan")
    fs = np.empty(nb)
    for i in range(nb):
        starts = rng.integers(0, n - block, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        fs[i] = cagr_of(a[idx]) - cagr_of(b[idx])
    return float((fs <= 0).mean())


def simulate_band(assets: pd.DataFrame, tgt: pd.DataFrame, band: float, bp: float):
    idx = assets.index
    tgtw = tgt.reindex(columns=assets.columns, fill_value=0.0)
    pos = idx.get_indexer(tgtw.index)
    if (pos < 0).any():
        raise ValueError("결정일이 달력에 없다")
    sched = {int(p): row for p, row in zip(pos, tgtw.to_numpy(float))}
    Ai = assets.to_numpy(float)
    tb = A.R_TB.to_numpy(float)
    n, k = Ai.shape
    h = np.zeros(k)
    cur = np.zeros(k)
    r = np.zeros(n)
    turn = np.zeros(n)
    c = bp / 1e4
    for t in range(n):
        if t in sched:
            cur = sched[t]
        cash = 1.0 - h.sum()
        R = float(h @ Ai[t]) + cash * tb[t]
        if 1.0 + R > 0:
            h = h * (1.0 + Ai[t]) / (1.0 + R)
        dev = float(np.abs(h - cur).max())
        if dev > band:
            tr = float(np.abs(cur - h).sum())
            R = (1.0 + R) * (1.0 - c * tr) - 1.0
            turn[t] = tr
            h = cur.copy()
        r[t] = R
    return pd.Series(r, index=idx), pd.Series(turn, index=idx)


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]

    m0, _ = A.monthly_view(0)
    tgt = A.c0_targets(m0).set_index("D")[["S", "B"]]
    tgt = tgt[(tgt.index >= cal[0]) & (tgt.index <= cal[-1])]

    assets = pd.DataFrame({"S": A.R_SPX.reindex(cal).fillna(0.0),
                           "B10": A.R_B10.reindex(cal).fillna(0.0)}).reindex(cal).fillna(0.0)
    base_t = tgt.rename(columns={"B": "B10"})
    base = A.simulate(assets, base_t)
    br = base["r"]
    m_base = met(br.to_numpy(float))
    mb = monthly(br)

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": BP, "thr": THR, "mdd_floor": MDD_FLOOR, "alpha": ALPHA,
           "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": len(BANDS),
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3),
                    "turnover": A.turnover_annual(base["turn"], LO)},
           "cand": {}}
    for b in BANDS:
        r, turn = simulate_band(assets, base_t, b, BP)
        m = met(r.to_numpy(float))
        f = m[0] - m_base[0]
        dm = m[1] - m_base[1]
        p = boot_p_cagr(monthly(r), mb, BLOCK, NBOOT, SEED)
        i1 = (r.index >= H1[0]) & (r.index <= H1[1])
        i2 = (r.index >= H2[0]) & (r.index <= H2[1])
        f1 = met(r[i1].to_numpy(float))[0] - met(br[i1].to_numpy(float))[0]
        f2 = met(r[i2].to_numpy(float))[0] - met(br[i2].to_numpy(float))[0]
        ok = (f >= THR) and (dm >= MDD_FLOOR) and (p < ALPHA) and (f1 > 0) and (f2 > 0)
        out["cand"]["b%02d" % round(b * 100)] = {
            "band": b, "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "f": round(f, 3), "dmdd": round(dm, 2), "p": round(p, 3),
            "h1": round(f1, 2), "h2": round(f2, 2), "pass": bool(ok),
            "turnover": A.turnover_annual(turn, LO),
            "trade_days": int((turn > 0).sum())}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("기준 C0   CAGR %.2f  MDD %.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], A.turnover_annual(base["turn"], LO)))
    for k, d in out["cand"].items():
        print("밴드 %2d%%  CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.3f  dMDD %+.2f  p %.3f  앞 %+.2f 뒤 %+.2f  회전 %.2f  거래일 %d  %s"
              % (round(d["band"] * 100), d["cagr"], d["mdd"], d["calmar"], d["f"], d["dmdd"],
                 d["p"], d["h1"], d["h2"], d["turnover"], d["trade_days"],
                 "통과" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
