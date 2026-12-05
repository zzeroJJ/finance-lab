#!/usr/bin/env python3
"""q076 — 인플레 분기를 켜면 C0의 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q076_infl_branch.

f = MDD(후보) − MDD(C0 1배). 인플레 국면(CPI 전년비 T−1 > 120개월 평균 T−2)인 달에
채권 다리를 현금 또는 원자재로 바꾼다. 창 1988-01-04~2026-11-30, 배율 1.0, 5bp.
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
NBOOT, BLOCK, SEED = 2000, 12, 20261205
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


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
    mm = pd.PeriodIndex(m0.index, freq="M")

    # 인플레 국면: c0_lib 과 같은 식. yoy[T-1] > mean(yoy[T-121..T-2])
    c = A.cpi.copy()
    c.index = pd.PeriodIndex(c.index, freq="M")
    yoy = (c / c.shift(12) - 1.0) * 100.0
    cnt = yoy.rolling(120, min_periods=120).count()
    base = yoy.rolling(120, min_periods=120).mean().where(cnt == 120)
    cmp_v = yoy.reindex(mm - 1).to_numpy(float)
    base_v = base.reindex(mm - 2).to_numpy(float)
    infl = np.where(np.isfinite(cmp_v) & np.isfinite(base_v), cmp_v > base_v, False)

    idx = pd.DatetimeIndex(A.CAL)
    idx = idx[(idx >= LO) & (idx <= HI)]
    per = pd.PeriodIndex(idx, freq="M")
    im = pd.Series(infl, index=mm).reindex(per).fillna(False).to_numpy(bool)

    tb = A.R_TB.reindex(idx).fillna(0.0)
    b10 = A.R_B10.reindex(idx).fillna(0.0)
    spx = A.R_SPX.reindex(idx).fillna(0.0)
    gsci_px = S.price("spgsci_yahoo_1d.csv")
    gsci = gsci_px.pct_change().reindex(idx).fillna(0.0)

    base_assets = pd.DataFrame({"S": spx, "B": b10})
    i1 = pd.DataFrame({"S": spx, "B": np.where(im, tb.to_numpy(), b10.to_numpy())}, index=idx)
    i2 = pd.DataFrame({"S": spx, "B": np.where(im, gsci.to_numpy(), b10.to_numpy())}, index=idx)

    base = A.simulate(base_assets, tgt)
    br = base["r"]
    m_base = met(br.to_numpy(float))

    out = {"window": [str(idx[0].date()), str(idx[-1].date())], "days": int(len(idx)),
           "cost_bps": BP, "lev": 1.0, "thr": THR, "cagr_floor": CAGR_FLOOR,
           "alpha": ALPHA, "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 2,
           "infl_months": int(im.sum()), "days_in_infl": int(im.sum())}
    # 국면이 켜진 연도 목록
    yrs = pd.Series(idx.year[im]).value_counts().sort_index()
    out["infl_years"] = {int(k): int(v) for k, v in yrs.items()}
    out["base"] = {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                   "calmar": round(m_base[2], 3),
                   "turnover": A.turnover_annual(base["turn"], LO)}

    res = {}
    mb = monthly(br)
    for k, (lab, a) in {"I1": ("현금", i1), "I2": ("원자재", i2)}.items():
        d = A.simulate(a, tgt)
        r = d["r"].to_numpy(float)
        m = met(r)
        p = boot_p(monthly(d["r"]), mb, BLOCK, NBOOT, SEED)
        i_1 = (idx >= H1[0]) & (idx <= H1[1])
        i_2 = (idx >= H2[0]) & (idx <= H2[1])
        f1 = mdd_of(r[i_1]) - mdd_of(br.to_numpy(float)[i_1])
        f2 = mdd_of(r[i_2]) - mdd_of(br.to_numpy(float)[i_2])
        keep = np.asarray(idx.year != 2022)
        fe = mdd_of(r[keep]) - mdd_of(br.to_numpy(float)[keep])
        f = m[1] - m_base[1]
        dcagr = m[0] - m_base[0]
        ok = (f >= THR) and (dcagr >= CAGR_FLOOR) and (p < ALPHA) and (f1 > 0) and (f2 > 0) and (fe > 0)
        res[k] = {"label": lab, "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                  "calmar": round(m[2], 3), "f": round(f, 2), "dcagr": round(dcagr, 2),
                  "p": round(p, 3), "h1": round(f1, 2), "h2": round(f2, 2),
                  "f_ex2022": round(fe, 2), "turnover": A.turnover_annual(d["turn"], LO),
                  "pass": bool(ok)}
    out["variants"] = res
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s  %d행  배율 1.0  %gbp  국면 일수 %d"
          % (out["window"][0], out["window"][1], out["days"], BP, out["days_in_infl"]))
    print("국면 연도", out["infl_years"])
    print("기준 C0  CAGR %6.2f  MDD %7.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], out["base"]["turnover"]))
    for k in ("I1", "I2"):
        d = res[k]
        print("%s %-6s CAGR %6.2f  MDD %7.2f  Calmar %.3f  f %+6.2f  dCAGR %+5.2f  p %.3f  앞 %+5.2f 뒤 %+5.2f  2022제외 %+5.2f  %s"
              % (k, d["label"], d["cagr"], d["mdd"], d["calmar"], d["f"], d["dcagr"], d["p"],
                 d["h1"], d["h2"], d["f_ex2022"], "통과" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
