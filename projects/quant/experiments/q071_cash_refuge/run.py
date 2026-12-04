#!/usr/bin/env python3
"""q071 — C0의 회피 자산을 채권에서 현금으로 바꾸면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q071_cash_refuge.

f = MDD(후보) − MDD(기준 C0)  [%p, 양수가 개선]
판정: f >= +1.0, ΔCAGR >= −0.30%p, p(f* <= 0) < 0.10, 반쪽 두 창 부호 일치
창 1988-01-04~2026-11-30, 배율 1.0, 결정일 종가(MOC), 5bp.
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
THR = 1.0
CAGR_FLOOR = -0.30
ALPHA = 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261204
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


def mdd_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def boot_p(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> float:
    """짝 블록 부트스트랩으로 f* = MDD(a*) − MDD(b*) 분포를 만들고 p(f* <= 0)를 센다."""
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    if k < 2:
        return float("nan")
    fs = np.empty(nb)
    for i in range(nb):
        starts = rng.integers(0, n - block, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        fs[i] = mdd_of(a[idx]) - mdd_of(b[idx])
    return float((fs <= 0).mean())


def main() -> int:
    A.COST_BPS = BP
    m0, _ = A.monthly_view(0)
    tgt = A.c0_targets(m0).set_index("D")[["S", "B"]]

    idx = pd.DatetimeIndex(A.CAL)
    idx = idx[(idx >= LO) & (idx <= HI)]
    tb = A.R_TB.reindex(idx).fillna(0.0)
    b10 = A.R_B10.reindex(idx).fillna(0.0)
    spx = A.R_SPX.reindex(idx).fillna(0.0)

    # 조건부 판의 월 마스크: 직전 월말까지 채권 12개월 수익 < 0 이면 그 달은 현금
    bm = (1.0 + b10).resample("ME").prod() - 1.0
    trail = (1.0 + bm).rolling(12, min_periods=12).apply(np.prod, raw=True) - 1.0
    sig = (trail.shift(1) < 0).astype(float)
    sig.index = pd.PeriodIndex(sig.index, freq="M")
    per = pd.PeriodIndex(idx, freq="M")
    mask = sig.reindex(per).fillna(0.0).to_numpy(float) > 0.5

    assets_base = pd.DataFrame({"S": spx, "B": b10})
    assets_a1 = pd.DataFrame({"S": spx, "B": tb})
    assets_a2 = pd.DataFrame({"S": spx, "B": 0.5 * b10 + 0.5 * tb})
    assets_a3 = pd.DataFrame({"S": spx, "B": np.where(mask, tb.to_numpy(), b10.to_numpy())},
                             index=idx)

    base = A.simulate(assets_base, tgt)
    out = {"window": [str(idx[0].date()), str(idx[-1].date())], "days": int(len(idx)),
           "cost_bps": BP, "lev": 1.0, "spread": 0.0,
           "thr": THR, "cagr_floor": CAGR_FLOOR, "alpha": ALPHA,
           "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 3}
    names = {"A1": ("전액 현금", assets_a1), "A2": ("반반(채권·현금)", assets_a2),
             "A3": ("채권 추세 아래만 현금", assets_a3)}
    m_base = met(base["r"].to_numpy(float))
    out["base"] = {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                   "calmar": round(m_base[2], 3),
                   "turnover": A.turnover_annual(base["turn"], LO)}
    res = {}
    for k, (lab, a) in names.items():
        d = A.simulate(a, tgt)
        r = d["r"]
        m = met(r.to_numpy(float))
        mb = monthly(base["r"])
        mc = monthly(r)
        p = boot_p(mc, mb, BLOCK, NBOOT, SEED)
        i1 = (idx >= H1[0]) & (idx <= H1[1])
        i2 = (idx >= H2[0]) & (idx <= H2[1])
        f1 = mdd_of(r.to_numpy(float)[i1]) - mdd_of(base["r"].to_numpy(float)[i1])
        f2 = mdd_of(r.to_numpy(float)[i2]) - mdd_of(base["r"].to_numpy(float)[i2])
        keep = np.asarray(r.index.year != 2022)
        fe = mdd_of(r.to_numpy(float)[keep]) - mdd_of(base["r"].to_numpy(float)[keep])
        f = m[1] - m_base[1]
        dcagr = m[0] - m_base[0]
        ok = (f >= THR) and (dcagr >= CAGR_FLOOR) and (p < ALPHA) and (f1 > 0) and (f2 > 0)
        res[k] = {"label": lab, "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                  "calmar": round(m[2], 3), "f": round(f, 2), "dcagr": round(dcagr, 2),
                  "p": round(p, 3), "h1": round(f1, 2), "h2": round(f2, 2),
                  "f_ex2022": round(fe, 2), "turnover": A.turnover_annual(d["turn"], LO),
                  "pass": bool(ok)}
    out["variants"] = res

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s  %d행  배율 1.0  %gbp  N=3" % (out["window"][0], out["window"][1], out["days"], BP))
    print("기준 C0        CAGR %6.2f  MDD %7.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], out["base"]["turnover"]))
    for k in ("A1", "A2", "A3"):
        d = res[k]
        print("%s %-18s CAGR %6.2f  MDD %7.2f  Calmar %.3f  f %+6.2f  dCAGR %+5.2f  p %.3f  앞 %+5.2f 뒤 %+5.2f  2022제외 %+5.2f  %s"
              % (k, d["label"], d["cagr"], d["mdd"], d["calmar"], d["f"], d["dcagr"], d["p"],
                 d["h1"], d["h2"], d["f_ex2022"], "통과" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
