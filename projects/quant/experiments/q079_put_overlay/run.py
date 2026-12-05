#!/usr/bin/env python3
"""q079 — 주식 다리에 10% 외가격 1개월 풋을 사면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q079_put_overlay.

f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선].
매월 말 주식 다리 비중 w_S 만큼 명목의 풋을 사고, 다음 결정일에 만기 정산한다.
프리미엄은 블랙숄즈(σ=VIX, r=T-bill). 창 1990-01-02~2026-11-30, 5bp.
"""
from __future__ import annotations

import json
import math
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "1990-01-02", "2026-11-30"
H1 = ("1990-01-02", "2008-06-30")
H2 = ("2008-07-01", "2026-11-30")
THR = 1.0
CAGR_FLOOR = -0.30
ALPHA = 0.10
K_PUT = 0.90
NBOOT, BLOCK, SEED = 2000, 12, 20261206
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"


def load_col(fname: str, col: str) -> pd.Series:
    d = pd.read_csv(RAW / fname)
    c = "observation_date" if "observation_date" in d.columns else "date"
    d[c] = pd.to_datetime(d[c])
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(), index=d[c]).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def ncdf(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def bs_put(sigma: float, r: float, T: float, k: float = K_PUT) -> float:
    if sigma <= 0 or T <= 0:
        return 0.0
    st = sigma * math.sqrt(T)
    d1 = (math.log(1.0 / k) + (r + 0.5 * sigma * sigma) * T) / st
    d2 = d1 - st
    return k * math.exp(-r * T) * ncdf(-d2) - ncdf(-d1)


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def monthly(r: pd.Series) -> np.ndarray:
    return ((1.0 + r).resample("ME").prod() - 1.0).to_numpy(float)


def mdd_monthly(m: np.ndarray) -> float:
    eq = np.cumprod(1.0 + m)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0


def boot_p_mdd(a: np.ndarray, b: np.ndarray, block: int, nb: int, seed: int) -> float:
    rng = np.random.default_rng(seed)
    n = len(a)
    k = n // block
    if k < 2:
        return float("nan")
    fs = np.empty(nb)
    for i in range(nb):
        starts = rng.integers(0, n - block, size=k)
        idx = np.concatenate([np.arange(s, s + block) for s in starts])
        fs[i] = mdd_monthly(a[idx]) - mdd_monthly(b[idx])
    return float((fs <= 0).mean())


def main() -> int:
    A.COST_BPS = BP
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]
    npx = len(cal)

    vix = load_col("vix_yahoo_1d.csv", "close").reindex(cal).ffill()
    tb = A.R_TB.reindex(cal).ffill().fillna(0.0)
    tb_yr = float(tb.mean()) * 252.0
    spx = A.R_SPX.reindex(cal).fillna(0.0)
    px = (1.0 + spx).cumprod()
    px = px / px.iloc[0]

    m0, _ = A.monthly_view(0)
    tgt = A.c0_targets(m0).set_index("D")[["S", "B"]]
    tgt = tgt[(tgt.index >= cal[0]) & (tgt.index <= cal[-1])]

    assets = pd.DataFrame({"S": spx, "B10": A.R_B10.reindex(cal).fillna(0.0)}).reindex(cal).fillna(0.0)
    base_t = tgt.rename(columns={"B": "B10"})
    base = A.simulate(assets, base_t)
    br = base["r"]
    m_base = met(br.to_numpy(float))
    mb = monthly(br)

    pos = cal.get_indexer(tgt.index)
    # 풋은 주식 다리 안에서 산다. 프리미엄은 그 다리의 수익에서 빼고, 만기 지급은 더한다.
    s_adj = spx.copy()
    prem_sum = 0.0
    for j in range(len(pos) - 1):
        p0, p1 = pos[j], pos[j + 1]
        if p0 < 0 or p1 < 0 or p1 <= p0:
            continue
        tdays = (cal[p1] - cal[p0]).days
        T = tdays / 365.0
        sig = float(vix.iloc[p0]) / 100.0 if np.isfinite(vix.iloc[p0]) else 0.20
        r0 = float(tb.iloc[p0]) * 252.0
        pr = bs_put(sig, r0, T)
        s0, s1 = float(px.iloc[p0]), float(px.iloc[p1])
        po = max(0.0, K_PUT - s1 / s0)
        s_adj.iloc[p0 + 1] -= pr
        s_adj.iloc[p1] += po
        prem_sum += pr

    cand_assets = pd.DataFrame({"S": s_adj, "B10": A.R_B10.reindex(cal).fillna(0.0)}).reindex(cal).fillna(0.0)
    cand_t = base_t
    sim = A.simulate(cand_assets, cand_t)
    r = sim["r"]
    mc = met(r.to_numpy(float))
    f = mc[1] - m_base[1]
    dcagr = mc[0] - m_base[0]
    pv = boot_p_mdd(monthly(r), mb, BLOCK, NBOOT, SEED)
    i1 = (r.index >= H1[0]) & (r.index <= H1[1])
    i2 = (r.index >= H2[0]) & (r.index <= H2[1])
    f1 = met(r[i1].to_numpy(float))[1] - met(br[i1].to_numpy(float))[1]
    f2 = met(r[i2].to_numpy(float))[1] - met(br[i2].to_numpy(float))[1]
    ok = (f >= THR) and (dcagr >= CAGR_FLOOR) and (pv < ALPHA) and (f1 > 0) and (f2 > 0)

    cost_yr = float(prem_sum / (len(cal) / 252.0)) * 100.0
    out = {
        "window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
        "cost_bps": BP, "thr": THR, "cagr_floor": CAGR_FLOOR, "alpha": ALPHA,
        "k_put": K_PUT, "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 1,
        "tb_annual": round(tb_yr, 4),
        "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                 "calmar": round(m_base[2], 3),
                 "turnover": A.turnover_annual(base["turn"], LO)},
        "cand": {"label": "풋 오버레이", "cagr": round(mc[0], 2), "mdd": round(mc[1], 2),
                 "calmar": round(mc[2], 3), "f": round(f, 2), "dcagr": round(dcagr, 2),
                 "p": round(pv, 3), "h1": round(f1, 2), "h2": round(f2, 2),
                 "pass": bool(ok), "turnover": A.turnover_annual(sim["turn"], LO),
                 "premium_pct_per_year": round(cost_yr, 2),
                 "n_months": int(len(pos) - 1)},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("기준 C0    CAGR %.2f  MDD %.2f  Calmar %.3f" % (m_base[0], m_base[1], m_base[2]))
    c = out["cand"]
    print("풋 오버레이 CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.2f  dCAGR %+.2f  p %.3f  앞 %+.2f 뒤 %+.2f  %s"
          % (c["cagr"], c["mdd"], c["calmar"], c["f"], c["dcagr"], c["p"], c["h1"], c["h2"],
             "통과" if c["pass"] else "미달"))
    print("프리미엄 연 %.2f%%  개월 %d  T-bill %.2f%%" % (cost_yr, c["n_months"], tb_yr * 100))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
