#!/usr/bin/env python3
"""q080 — 급락 전조로 C0 노출을 미리 줄이면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q080_crash_precursor.

f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선].
s_t = VIX/VIX3M (결정일 종가), m_t = clip((1.20 − s_t)/0.20, 0, 1).
창 2009-09-18~2026-11-30, 5bp, 결정일 종가.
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

LO, HI = "2009-09-18", "2026-11-30"
H1 = ("2009-09-18", "2018-06-29")
H2 = ("2018-07-02", "2026-11-30")
THR = 1.0
CAGR_FLOOR = -0.30
ALPHA = 0.10
S_LO, S_HI = 1.00, 1.20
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
    if c not in d.columns:
        c = "DATE"
    d[c] = pd.to_datetime(d[c], format="mixed")
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(), index=d[c]).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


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

    vix = load_col("vix_yahoo_1d.csv", "close").reindex(cal).ffill()
    v3m = load_col("vix3m_cboe_1d.csv", "CLOSE").reindex(cal).ffill()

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

    s = (vix / v3m).reindex(tgt.index).ffill()
    m = np.clip((S_HI - s.to_numpy()) / (S_HI - S_LO), 0.0, 1.0)
    m = pd.Series(m, index=tgt.index).fillna(1.0)
    cand_t = base_t.mul(m.to_numpy(), axis=0)

    sim = A.simulate(assets, cand_t)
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

    # 진단: 기준 C0 최대 낙폭 구간의 고점에서 m 이 이미 낮았나
    eq = np.cumprod(1.0 + br.to_numpy(float))
    dd = eq / np.maximum.accumulate(eq) - 1.0
    trough = int(np.argmin(dd))
    peak = int(np.argmax(eq[:trough + 1]))
    mser = m.reindex(tgt.index)
    def last_at(ser, ts):
        sub = ser[ser.index <= ts]
        return float(sub.iloc[-1]) if len(sub) else float("nan")
    st = {"peak": str(br.index[peak].date()), "trough": str(br.index[trough].date()),
          "depth": round(float(dd[trough]) * 100.0, 2),
          "m_at_peak": round(last_at(mser, br.index[peak]), 3),
          "s_at_peak": round(last_at(s, br.index[peak]), 3),
          "m_at_trough": round(last_at(mser, br.index[trough]), 3),
          "s_at_trough": round(last_at(s, br.index[trough]), 3)}

    out = {
        "window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
        "cost_bps": BP, "thr": THR, "cagr_floor": CAGR_FLOOR, "alpha": ALPHA,
        "s_lo": S_LO, "s_hi": S_HI, "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 1,
        "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                 "calmar": round(m_base[2], 3),
                 "turnover": A.turnover_annual(base["turn"], LO)},
        "cand": {"label": "기간구조 스로틀", "cagr": round(mc[0], 2), "mdd": round(mc[1], 2),
                 "calmar": round(mc[2], 3), "f": round(f, 2), "dcagr": round(dcagr, 2),
                 "p": round(pv, 3), "h1": round(f1, 2), "h2": round(f2, 2), "pass": bool(ok),
                 "turnover": A.turnover_annual(sim["turn"], LO),
                 "months_full": int((m >= 0.999).sum()), "months_zero": int((m <= 0.001).sum()),
                 "months_partial": int(((m > 0.001) & (m < 0.999)).sum()),
                 "mean_m": round(float(m.mean()), 3), "s_max": round(float(s.max()), 3)},
        "diag_mdd": st,
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("기준 C0    CAGR %.2f  MDD %.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], A.turnover_annual(base["turn"], LO)))
    c = out["cand"]
    print("기간구조    CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.2f  dCAGR %+.2f  p %.3f  앞 %+.2f 뒤 %+.2f  %s"
          % (c["cagr"], c["mdd"], c["calmar"], c["f"], c["dcagr"], c["p"], c["h1"], c["h2"],
             "통과" if c["pass"] else "미달"))
    print("노출 배수 만장 %d·0 %d·부분 %d, 평균 %.3f, s 최대 %.3f"
          % (c["months_full"], c["months_zero"], c["months_partial"], c["mean_m"], c["s_max"]))
    print("최대 낙폭 %s~%s %.2f%%, 고점 m %.2f(s %.2f) 저점 m %.2f(s %.2f)"
          % (st["peak"], st["trough"], st["depth"], st["m_at_peak"], st["s_at_peak"],
             st["m_at_trough"], st["s_at_trough"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
