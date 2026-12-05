#!/usr/bin/env python3
"""q078 — 신용경로 침체확률로 C0 노출을 줄이면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q078_credit_throttle.

f = MDD(후보) − MDD(C0 1배) [%p, 양수가 개선].
프로빗: y_j = 1(월 j+1..j+12 중 NBER 침체), x_j = [BAA10Y, T10Y2Y] (둘 다 j−1 값).
학습은 j+12 ≤ t 인 표본만, 확장창 120개월 이상, 12개월마다 재적합.
m_t = clip((0.50 − p_t)/0.30, 0, 1) 로 C0 목표 비중을 줄인다.
창 1988-01-04~2026-11-30, 5bp, 결정일 종가.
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

LO, HI = "1988-01-04", "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
THR = 1.0
CAGR_FLOOR = -0.30
ALPHA = 0.10
P_LO, P_HI = 0.20, 0.50
MIN_TRAIN = 120
REFIT = 12
NBOOT, BLOCK, SEED = 2000, 12, 20261206
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"


def month_last(s: pd.Series) -> pd.Series:
    g = s.groupby([s.index.year, s.index.month]).last()
    g.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in g.index]) + pd.offsets.MonthEnd(0)
    return g.astype(float)


def load_col(fname: str, col: str) -> pd.Series:
    d = pd.read_csv(RAW / fname)
    c = "observation_date" if "observation_date" in d.columns else "date"
    d[c] = pd.to_datetime(d[c])
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(), index=d[c]).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def ncdf(x: np.ndarray) -> np.ndarray:
    return 0.5 * (1.0 + np.vectorize(math.erf)(x / math.sqrt(2.0)))


def probit_fit(X: np.ndarray, y: np.ndarray) -> np.ndarray:
    Z = np.column_stack([np.ones(len(X)), X])
    b = np.zeros(Z.shape[1])
    for _ in range(40):
        eta = Z @ b
        p = np.clip(ncdf(eta), 1e-6, 1 - 1e-6)
        w = np.maximum(p * (1 - p), 1e-8)
        z = eta + (y - p) / w
        W = np.sqrt(w)
        nb = np.linalg.lstsq(Z * W[:, None], z * W, rcond=None)[0]
        if np.max(np.abs(nb - b)) < 1e-8:
            return nb
        b = nb
    return b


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

    cs = month_last(load_col("baa10y_fred.csv", "BAA10Y"))
    ts = month_last(load_col("t10y2y_fred.csv", "T10Y2Y"))
    rec = month_last(load_col("usrec_fred.csv", "USREC"))

    mon = pd.DataFrame({"cs": cs, "ts": ts, "rec": rec}).dropna()
    mon["y"] = [int(mon["rec"].iloc[i + 1:i + 13].sum() > 0) if i + 13 <= len(mon) else np.nan
                for i in range(len(mon))]
    mon["x1"] = mon["cs"].shift(1)
    mon["x2"] = mon["ts"].shift(1)
    mon = mon.dropna(subset=["x1", "x2"])

    m0, _ = A.monthly_view(0)
    tgt = A.c0_targets(m0).set_index("D")[["S", "B"]]

    assets = pd.DataFrame({"S": A.R_SPX.reindex(cal).fillna(0.0),
                           "B10": A.R_B10.reindex(cal).fillna(0.0)}).reindex(cal).fillna(0.0)
    base_t = tgt.rename(columns={"B": "B10"})
    base = A.simulate(assets, base_t)
    br = base["r"]
    m_base = met(br.to_numpy(float))
    mb = monthly(br)

    # 결정일별 확률
    per = pd.PeriodIndex(mon.index, freq="M")
    rows = []
    coef = None
    for i, d in enumerate(mon.index):
        if i < MIN_TRAIN:
            rows.append(np.nan)
            continue
        if coef is None or (i % REFIT == 0):
            tr = mon.iloc[:max(0, i - 12)]
            tr = tr.dropna(subset=["y"])
            if len(tr) < MIN_TRAIN:
                rows.append(np.nan)
                continue
            coef = probit_fit(tr[["x1", "x2"]].to_numpy(float), tr["y"].to_numpy(float))
        rows.append(float(ncdf(np.array([coef[0] + coef[1] * mon["x1"].iloc[i]
                                         + coef[2] * mon["x2"].iloc[i]]))[0]))
    mon["p"] = rows
    pser = pd.Series(mon["p"].to_numpy(), index=per)

    m = pd.Series(np.clip((P_HI - pser) / (P_HI - P_LO), 0.0, 1.0), index=per)
    m = m.reindex(pd.PeriodIndex(tgt.index, freq="M"))
    m = m.where(m.notna(), 1.0)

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

    keep = np.asarray(r.index.year != 2022)
    f22 = met(r[keep].to_numpy(float))[1] - met(br[keep].to_numpy(float))[1]

    out = {
        "window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
        "cost_bps": BP, "thr": THR, "cagr_floor": CAGR_FLOOR, "alpha": ALPHA,
        "p_lo": P_LO, "p_hi": P_HI, "min_train": MIN_TRAIN, "refit": REFIT,
        "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 1,
        "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                 "calmar": round(m_base[2], 3),
                 "turnover": A.turnover_annual(base["turn"], LO)},
        "cand": {"label": "신용 스로틀", "cagr": round(mc[0], 2), "mdd": round(mc[1], 2),
                 "calmar": round(mc[2], 3), "f": round(f, 2), "dcagr": round(dcagr, 2),
                 "p": round(pv, 3), "h1": round(f1, 2), "h2": round(f2, 2),
                 "f_ex2022": round(f22, 2), "pass": bool(ok),
                 "turnover": A.turnover_annual(sim["turn"], LO),
                 "months_full": int((m >= 0.999).sum()), "months_zero": int((m <= 0.001).sum()),
                 "months_partial": int(((m > 0.001) & (m < 0.999)).sum()),
                 "mean_m": round(float(m.mean()), 3),
                 "first_signal": str(pser.dropna().index.min()) if pser.notna().any() else None,
                 "p_max": round(float(pser.max()), 3), "p_mean": round(float(pser.mean()), 3)},
    }
    out["p_series"] = {str(k): round(float(v), 4) for k, v in pser.dropna().items()}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("기준 C0   CAGR %.2f  MDD %.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], A.turnover_annual(base["turn"], LO)))
    c = out["cand"]
    print("신용 스로틀 CAGR %.2f  MDD %.2f  Calmar %.3f  f %+.2f  dCAGR %+.2f  p %.3f  앞 %+.2f 뒤 %+.2f  2022제외 %+.2f  %s"
          % (c["cagr"], c["mdd"], c["calmar"], c["f"], c["dcagr"], c["p"], c["h1"], c["h2"],
             c["f_ex2022"], "통과" if c["pass"] else "미달"))
    print("노출 배수: 만장 %d개월, 0 %d개월, 부분 %d개월, 평균 %.3f / 첫 신호 %s, p 최대 %.3f"
          % (c["months_full"], c["months_zero"], c["months_partial"], c["mean_m"],
             c["first_signal"], c["p_max"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
