#!/usr/bin/env python3
"""q077 — C0의 채권 다리를 커브로 넓히면 같은 낙폭에서 CAGR이 오르는가.

사전등록: projects/quant/prereg.md §q077_bond_carry.

f = CAGR(후보) − CAGR(C0 10년 기준).
만기 점수 s_m = (y_m − y_tb) + D_m (y_m − y_m,−12).  I1 = argmax 한 만기, I2 = 2년 50 + 30년 50.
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
MDD_FLOOR = -1.0
ALPHA = 0.10
NBOOT, BLOCK, SEED = 2000, 12, 20261206
BP = 5.0

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402

RAW = REPO / "data/raw"


def yield_series(fname: str, col: str) -> pd.Series:
    d = pd.read_csv(RAW / fname)
    c = "observation_date" if "observation_date" in d.columns else "date"
    d[c] = pd.to_datetime(d[c])
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(), index=d[c]).dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def month_last(s: pd.Series) -> pd.Series:
    g = s.groupby([s.index.year, s.index.month]).last()
    g.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in g.index]) + pd.offsets.MonthEnd(0)
    return g.astype(float)


def bond_daily(y_me: pd.Series, mat: float, cal: pd.DatetimeIndex) -> pd.Series:
    """액면 근사 월 총수익을 거래일에 기하 분배한 일별 수익."""
    y = y_me / 100.0
    y0 = y.shift(1)
    r = A.par_bond_price(y, y0, mat - 1.0 / 12.0) - 1.0 + y0 / 12.0
    r = r.dropna()
    out = np.zeros(len(cal))
    key = pd.MultiIndex.from_arrays([cal.year, cal.month])
    n_per = pd.Series(1, index=cal).groupby(key).transform("size").to_numpy()
    lut = {(d.year, d.month): float(v) for d, v in r.items()}
    vals = np.array([lut.get((y_, m_), np.nan) for y_, m_ in key])
    ok = np.isfinite(vals)
    out[ok] = np.power(1.0 + vals[ok], 1.0 / n_per[ok]) - 1.0
    return pd.Series(out, index=cal)


def duration(y_me: pd.Series, mat: float) -> pd.Series:
    y = y_me / 100.0
    up = A.par_bond_price(y + 1e-4, y, mat - 1.0 / 12.0)
    dn = A.par_bond_price(y - 1e-4, y, mat - 1.0 / 12.0)
    mid = A.par_bond_price(y, y, mat - 1.0 / 12.0)
    return pd.Series(-(up - dn) / (2.0 * mid * 1e-4), index=y_me.index)


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def cagr_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float(eq[-1] ** (252.0 / len(r)) - 1.0) * 100.0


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
        fs[i] = cagr_of(a[idx]) - cagr_of(b[idx])
    return float((fs <= 0).mean())


def main() -> int:
    A.COST_BPS = BP
    y2 = month_last(yield_series("dgs2_fred.csv", "DGS2"))
    y10 = month_last(yield_series("fred_dgs10_20261113.csv", "DGS10"))
    y30 = month_last(yield_series("dgs30_fred.csv", "DGS30"))

    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]

    tb_m = A.R_TB.resample("ME").sum() * 12.0 * 100.0
    tb_m.index = tb_m.index + pd.offsets.MonthEnd(0)
    tb_m = tb_m.reindex(y10.index).ffill()

    mats = {"B2": (2.0, y2), "B10": (10.0, y10), "B30": (30.0, y30)}
    rets, durs, ylds = {}, {}, {}
    for k, (m, ys) in mats.items():
        ys = ys.reindex(y10.index).ffill()
        rets[k] = bond_daily(ys, m, cal)
        durs[k] = duration(ys, m)
        ylds[k] = ys

    score = pd.DataFrame({k: (ylds[k] - tb_m) + durs[k] * (ylds[k] - ylds[k].shift(12))
                          for k in mats})
    score = score / 100.0
    arg = score.idxmax(axis=1)
    arg = arg.where(score.notna().all(axis=1))

    m0, _ = A.monthly_view(0)
    tgt = A.c0_targets(m0).set_index("D")[["S", "B"]]

    spx = A.R_SPX.reindex(cal).fillna(0.0)
    assets = pd.DataFrame({"S": spx, **rets}).reindex(cal).fillna(0.0)
    b10 = assets["B10"].copy()

    base_t = tgt.copy()
    base_t["B10"] = base_t["B"]
    base_t = base_t.drop(columns=["B"])

    i1_t = tgt.copy()
    for k in ("B2", "B10", "B30"):
        i1_t[k] = np.where(arg.reindex(tgt.index).to_numpy() == k,
                           tgt["B"].to_numpy(), 0.0)
    i1_t = i1_t.drop(columns=["B"])

    i2_t = tgt.copy()
    i2_t["B2"] = 0.5 * i2_t["B"]
    i2_t["B30"] = 0.5 * i2_t["B"]
    i2_t["B10"] = 0.0
    i2_t = i2_t.drop(columns=["B"])

    base = A.simulate(assets, base_t)
    br = base["r"]
    m_base = met(br.to_numpy(float))
    mb = monthly(br)

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": BP, "thr": THR, "mdd_floor": MDD_FLOOR, "alpha": ALPHA,
           "n_boot": NBOOT, "block": BLOCK, "seed": SEED, "n": 2,
           "base": {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2),
                    "calmar": round(m_base[2], 3),
                    "turnover": A.turnover_annual(base["turn"], LO)}}

    rows = {}
    for k, (lab, t) in {"I1": ("만기 선택", i1_t), "I2": ("2·30 바벨", i2_t)}.items():
        sim = A.simulate(assets, t)
        r = sim["r"]
        m = met(r.to_numpy(float))
        f = m[0] - m_base[0]
        dm = m[1] - m_base[1]
        mr = monthly(r)
        p = boot_p(mr, mb, BLOCK, NBOOT, SEED)
        i1 = (r.index >= H1[0]) & (r.index <= H1[1])
        i2m = (r.index >= H2[0]) & (r.index <= H2[1])
        f1 = met(r[i1].to_numpy(float))[0] - met(br[i1].to_numpy(float))[0]
        f2 = met(r[i2m].to_numpy(float))[0] - met(br[i2m].to_numpy(float))[0]
        ok = (f >= THR) and (dm >= MDD_FLOOR) and (p < ALPHA) and (f1 > 0) and (f2 > 0)
        mix = arg.reindex(t.index)
        rows[k] = {"label": lab, "cagr": round(m[0], 2), "mdd": round(m[1], 2),
                   "calmar": round(m[2], 3), "f": round(f, 2), "dmdd": round(dm, 2),
                   "p": round(p, 3), "h1": round(f1, 2), "h2": round(f2, 2),
                   "pass": bool(ok),
                   "turnover": A.turnover_annual(sim["turn"], LO),
                   "pick_share": {str(kk): round(float((mix == kk).mean()), 3)
                                  for kk in ("B2", "B10", "B30")}}

    out["cand"] = rows

    # 만기 선택이 몇 번 바뀌었나
    ch = int((arg.dropna() != arg.dropna().shift(1)).sum() - 1)
    out["switches"] = ch
    # B30 결측 구간
    y30raw = yield_series("dgs30_fred.csv", "DGS30")
    gap = y30raw.index.to_series().diff().dt.days
    out["b30_gap"] = {"n_gaps": int((gap > 10).sum()), "start": str(y30raw.index[0].date()),
                      "end": str(y30raw.index[-1].date())}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s~%s  %d일  비용 %.0fbp" % (out["window"][0], out["window"][1], out["days"], BP))
    print("기준 C0(10년)  CAGR %.2f  MDD %.2f  Calmar %.3f  회전 %.2f"
          % (m_base[0], m_base[1], m_base[2], out["base"]["turnover"]))
    print("만기 교체 %d회  B30 결측 %d곳" % (ch, out["b30_gap"]["n_gaps"]))
    for k, d in rows.items():
        print("%s %-10s CAGR %6.2f  MDD %6.2f  Calmar %.3f  f %+5.2f  ΔMDD %+5.2f  p %.3f  앞 %+5.2f 뒤 %+5.2f  %s"
              % (k, d["label"], d["cagr"], d["mdd"], d["calmar"], d["f"], d["dmdd"], d["p"],
                 d["h1"], d["h2"], "통과" if d["pass"] else "미달"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
