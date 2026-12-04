#!/usr/bin/env python3
"""q073 — 선진국·신흥국 주식을 네 번째 다리로 넣으면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q073_intl_leg.

후보 6칸: 종류 3(EFA, EEM, EFA+EEM 반반) x 게이트 2(상시, 12개월 SMA).
나머지 세 다리는 0.80 로 줄이고 국제 다리에 0.20. 배율 2.086 고정, 비용 0.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV = 2.086
SPREAD = 0.020
W_INTL = 0.20
B = 5000
BLOCK = 252
SEED = 20261204

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def load(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def met(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def mdd_of(r: np.ndarray) -> float:
    eq = np.cumprod(1.0 + r)
    return float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0


def main() -> int:
    A.COST_BPS = 0.0
    Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
    D = Q54.daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0)
    G = D["G"].reindex(idx).ffill().fillna(0.0)
    T = D["T"].reindex(idx).ffill().fillna(0.0)
    tb_m = S.tb_month()
    per = pd.PeriodIndex(idx, freq="M")
    tbv = tb.to_numpy(float)

    # 국제 주식 일별 총수익 (배당 재투자 조정종가, USD)
    rets = {}
    for s in ("EFA", "EEM"):
        px = S.price("intl_equity_etf_20261204/%s.csv" % s, col="adjclose")
        px.index = pd.DatetimeIndex(px.index)
        rets[s] = px.pct_change().reindex(idx).fillna(0.0).to_numpy(float)

    # 12개월 SMA 게이트: 월말 종가 > 12개월 평균이면 다음 달 보유, 아니면 현금
    gates = {}
    for s in ("EFA", "EEM"):
        mpx = S.month_px(S.price("intl_equity_etf_20261204/%s.csv" % s, col="adjclose"))
        sma = mpx.rolling(12, min_periods=12).mean()
        w = (mpx > sma).astype(float).where(sma.notna(), 0.0)
        w.index = pd.PeriodIndex(w.index, freq="M")
        wd = w.shift(1).reindex(per).fillna(0.0).to_numpy(float)
        gates[s] = wd

    def leg(sym: str, gated: bool) -> np.ndarray:
        if gated:
            return tbv + gates[sym] * (rets[sym] - tbv)
        return rets[sym]

    mix3 = (C0 / 3.0 + G / 3.0 + T / 3.0).to_numpy(float)

    def book(intl: np.ndarray) -> np.ndarray:
        mix = (1.0 - W_INTL) * mix3 + W_INTL * intl
        return LEV * mix - (LEV - 1.0) * (tbv + SPREAD / 252.0)

    def book_ref() -> np.ndarray:
        return LEV * mix3 - (LEV - 1.0) * (tbv + SPREAD / 252.0)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    m1 = (I >= H1[0]) & (I <= H1[1])
    m2 = (I >= H2[0]) & (I <= H2[1])

    base = book_ref()[sel]
    b_met = met(base)

    specs = [
        ("EFA_always", lambda: leg("EFA", False)),
        ("EFA_sma12", lambda: leg("EFA", True)),
        ("EEM_always", lambda: leg("EEM", False)),
        ("EEM_sma12", lambda: leg("EEM", True)),
        ("EFAEEM_always", lambda: (leg("EFA", False) + leg("EEM", False)) / 2.0),
        ("EFAEEM_sma12", lambda: (leg("EFA", True) + leg("EEM", True)) / 2.0),
    ]

    rows = []
    for name, fn in specs:
        r = book(fn())[sel]
        m = met(r)
        a = met(r[m1]); b = met(r[m2])
        rows.append({"name": name,
                     "cagr": round(m[0], 2), "mdd": round(m[1], 2), "calmar": round(m[2], 3),
                     "f": round(m[1] - b_met[1], 2), "dcagr": round(m[0] - b_met[0], 2),
                     "h1_f": round(a[1] - met(base[m1])[1], 2),
                     "h2_f": round(b[1] - met(base[m2])[1], 2),
                     "h1": [round(a[0], 2), round(a[1], 2)], "h2": [round(b[0], 2), round(b[1], 2)],
                     "_r": r})

    # 12개월 짝 블록 부트스트랩
    rng = np.random.default_rng(SEED)
    n = len(I)
    nb = int(np.ceil(n / BLOCK))
    pvals = []
    for row in rows:
        cand = row["_r"]
        cnt = 0
        for _ in range(B):
            starts = rng.integers(0, n, size=nb)
            pick = np.concatenate([(np.arange(s, s + BLOCK) % n) for s in starts])[:n]
            f = mdd_of(cand[pick]) - mdd_of(base[pick])
            if f <= 0:
                cnt += 1
        pvals.append(round(cnt / B, 3))

    for row, p in zip(rows, pvals):
        row["p"] = p
        row.pop("_r")

    res = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "lev": LEV, "w_intl": W_INTL, "cost_bps": 0,
           "eq3t_ref": {"cagr": round(b_met[0], 2), "mdd": round(b_met[1], 2),
                        "calmar": round(b_met[2], 3)},
           "cands": rows, "B": B, "block": BLOCK, "seed": SEED}
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s, %d행, 배율 %.3f, 국제 비중 %.2f, 비용 0"
          % (res["window"][0], res["window"][1], res["days"], LEV, W_INTL))
    print("기준 EQ3T %.2f / %.2f  Calmar %.3f" % (b_met[0], b_met[1], b_met[2]))
    for row in rows:
        print("%-16s CAGR %6.2f  MDD %7.2f  Calmar %.3f  f %+6.2f  dCAGR %+6.2f  p %.3f  앞 %+5.2f 뒤 %+5.2f"
              % (row["name"], row["cagr"], row["mdd"], row["calmar"], row["f"], row["dcagr"],
                 row["p"], row["h1_f"], row["h2_f"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
