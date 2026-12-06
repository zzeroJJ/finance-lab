#!/usr/bin/env python3
"""q082 — 자산군 상대 모멘텀 로테이션은 C0를 이기는가.

사전등록: projects/quant/prereg.md §q082_cross_asset_mom.

f = CAGR(후보) − CAGR(C0 1배) [%p, 양수가 개선].
매월 말 12-1개월 모멘텀 상위 k개 동일가중, 모멘텀 0 이하 자산은 제외(현금).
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
THR = 0.50
MDD_FLOOR = 0.0
ALPHA = 0.10
KS = (1, 2)
NBOOT, BLOCK, SEED = 2000, 12, 20261206
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"


def price(fn: str, col: str = "close") -> pd.Series:
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "observation_date"
    d[dc] = pd.to_datetime(d[dc])
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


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


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]

    gold = A.gold_d.pct_change()
    com = price("spgsci_yahoo_1d.csv").pct_change()
    usd = price("dxy_yahoo_1d.csv").pct_change()
    assets = pd.DataFrame({"S": A.R_SPX, "B10": A.R_B10,
                           "GOLD": gold.reindex(cal), "COM": com.reindex(cal),
                           "USD": usd.reindex(cal)}).reindex(cal).fillna(0.0)

    m0, _ = A.monthly_view(0)
    grid = pd.DatetimeIndex(m0["D"])
    grid = grid[(grid >= cal[0]) & (grid <= cal[-1])]

    px = (1.0 + assets).cumprod()
    pxm = px.reindex(index=px.index.union(grid)).ffill().reindex(grid)
    mom = pxm.shift(1) / pxm.shift(13) - 1.0
    mom = mom.dropna(how="all")

    base_t = pd.DataFrame({"S": 1.0, "B10": 0.0}, index=grid)
    # C0 기준
    c0 = A.c0_targets(m0).set_index("D")[["S", "B"]].rename(columns={"B": "B10"})
    c0 = c0[(c0.index >= cal[0]) & (c0.index <= cal[-1])]
    base = A.simulate(assets, c0)
    br = base["r"]
    m_base = met(br.to_numpy(float))
    mb = monthly(br)

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": BP, "thr": THR, "mdd_floor": MDD_FLOOR, "alpha": ALPHA,
           "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": len(KS),
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3),
                    "turnover": A.turnover_annual(base["turn"], LO)},
           "cand": {}}
    for kx in KS:
        w = pd.DataFrame(0.0, index=mom.index, columns=mom.columns)
        for ts, row in mom.iterrows():
            good = row[row > 0].sort_values(ascending=False).head(kx)
            if len(good):
                w.loc[ts, good.index] = 1.0 / kx
        sim = A.simulate(assets, w)
        r = sim["r"]
        m = met(r.to_numpy(float))
        f = m[0] - m_base[0]
        dm = m[1] - m_base[1]
        p = boot_p_cagr(monthly(r), mb, BLOCK, NBOOT, SEED)
        i1 = (r.index >= H1[0]) & (r.index <= H1[1])
        i2 = (r.index >= H2[0]) & (r.index <= H2[1])
        f1 = met(r[i1].to_numpy(float))[0] - met(br[i1].to_numpy(float))[0]
        f2 = met(r[i2].to_numpy(float))[0] - met(br[i2].to_numpy(float))[0]
        ok = (f >= THR) and (dm >= MDD_FLOOR) and (p < ALPHA) and (f1 > 0) and (f2 > 0)
        hold = (w > 0).sum(axis=1)
        out["cand"]["k%d" % kx] = {
            "k": kx, "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
            "f": round(f, 2), "dmdd": round(dm, 2), "p": round(p, 3),
            "h1": round(f1, 2), "h2": round(f2, 2), "pass": bool(ok),
            "turnover": A.turnover_annual(sim["turn"], LO),
            "mean_hold": round(float(hold.mean()), 2),
            "months_cash": int((hold == 0).sum()),
            "pick_share": {c: round(float((w[c] > 0).mean()), 3) for c in assets.columns}}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("기준 C0   CAGR %.2f  MDD %.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], A.turnover_annual(base["turn"], LO)))
    for kk, d in out["cand"].items():
        print("%s  CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.2f  dMDD %+.2f  p %.3f  앞 %+.2f 뒤 %+.2f  회전 %.2f  평균보유 %.2f  현금월 %d  %s"
              % (kk, d["cagr"], d["mdd"], d["calmar"], d["f"], d["dmdd"], d["p"], d["h1"], d["h2"],
                 d["turnover"], d["mean_hold"], d["months_cash"], "통과" if d["pass"] else "미달"))
        print("   보유비중", d["pick_share"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
