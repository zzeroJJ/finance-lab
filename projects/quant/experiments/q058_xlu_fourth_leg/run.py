#!/usr/bin/env python3
"""q058 — XLU를 네 번째 다리로 넣으면 낙폭이 줄어드는가.

사전등록: projects/quant/prereg.md §q058_xlu_fourth_leg (a11b57b).

기준선 EQ3T = 1/3 C0 + 1/3 금 + 1/3 TSMOM, 배율 2.086.
X1 4등분, X2 금 대체, X3 1/6. f = ΔMDD. 창 2004-01-02~2026-11-30.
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
sys.path.insert(0, str(REPO / "projects/quant/lib"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

LO, HI = "2004-01-01", "2026-11-30"
H1 = ("2004-01-01", "2015-04-30")
H2 = ("2015-05-01", "2026-11-30")
LEV = 2.086
NBOOT, BLOCK_M = 2000, 12
SEED = 20261202
DCAGR_MIN = -0.50

os.environ["C0_END"] = HI
os.environ.setdefault("C0_LIVE_TAIL", "1")
os.environ["OMP_NUM_THREADS"] = "1"

import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402
import run as Q51  # noqa: E402

A.COST_BPS = 0.0

import importlib.util  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "q54_run", REPO / "projects/quant/experiments/q054_daily_brake/run.py")
Q54 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(Q54)


def xlu_daily(idx: pd.DatetimeIndex) -> pd.Series:
    p = REPO / "data/raw/sector_spdr_1d_20261113/XLU.csv"
    d = pd.read_csv(p)
    d.columns = [c.strip().lower() for c in d.columns]
    d["date"] = pd.to_datetime(d["date"])
    s = pd.to_numeric(d.set_index("date")["adjclose"], errors="coerce").dropna()
    return s.reindex(idx).ffill().pct_change().fillna(0.0)


def build() -> dict:
    tb_m = S.tb_month()
    tb_d = A.R_TB.copy()
    tb_d.index = pd.DatetimeIndex(tb_d.index)
    b = Q6B.monthly_books(0)

    c0 = A.simulate(Q6B.ASSETS[["SPX", "B10"]], b["C0"], fin_mode="tb")["r"]
    c0.index = pd.DatetimeIndex(c0.index)

    g_r, g_w = S.gold_card(tb_m, 0.0)
    gold_d = A.gold_d.copy()
    gold_d.index = pd.DatetimeIndex(gold_d.index)
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    gw = g_w.copy()
    gw.index = pd.PeriodIndex(gw.index, freq="M")
    per = pd.PeriodIndex(tb_d.index, freq="M")
    w_gold = pd.Series(gw.reindex(per).fillna(0.0).to_numpy(), index=tb_d.index)

    W, _, _ = Q51.tsmom_weights(tb_m)
    Wl = W.shift(1)
    Wl.index = pd.PeriodIndex(Wl.index, freq="M")
    px = {"SPX": A.R_SPX, "BOND": A.R_B10, "GOLD": gold_ret,
          "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
          "USD": S.price("dxy_yahoo_1d.csv").pct_change()}
    Rd = pd.DataFrame({k: v.reindex(tb_d.index).fillna(0.0) for k, v in px.items()})
    Wd = pd.DataFrame({k: pd.Series(Wl[k].reindex(per).fillna(0.0).to_numpy(),
                                    index=tb_d.index)
                       for k in ("SPX", "BOND", "GOLD", "COM", "USD")})
    gross = Wd.abs().sum(axis=1)
    tsm = (Wd * Rd).sum(axis=1) + (1.0 - gross).clip(lower=0.0) * tb_d

    idx = tb_d.index
    sel = (idx >= LO) & (idx <= HI)
    idx = idx[sel]
    out = {"idx": idx,
           "tb": tb_d.reindex(idx).to_numpy(float),
           "C0": c0.reindex(idx).ffill().fillna(0.0).to_numpy(float),
           "G": (tb_d + w_gold * (gold_ret - tb_d)).reindex(idx).fillna(0.0).to_numpy(float),
           "T": tsm.reindex(idx).fillna(0.0).to_numpy(float),
           "X": xlu_daily(tb_d.index).reindex(idx).to_numpy(float)}
    return out


def lev(M: np.ndarray, tb: np.ndarray) -> np.ndarray:
    r, _, _ = Q54.path(M, tb, np.ones(len(M)), "fixed")
    return r


def stats(r: np.ndarray) -> dict:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    ex = r - np.zeros(len(r))
    sd = float(r.std(ddof=1))
    return {"cagr": cagr, "mdd": mdd,
            "sharpe": float(r.mean() / sd * np.sqrt(252.0)) if sd else None}


def boot_dmdd(a: np.ndarray, b: np.ndarray) -> float:
    """12개월 짝 블록 부트스트랩. p(ΔMDD ≤ 0)."""
    n = len(a)
    block = 252
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(SEED)
    cnt = 0
    for _ in range(NBOOT):
        starts = rng.integers(0, max(n - block + 1, 1), size=nb)
        pos = np.concatenate([np.arange(s, min(s + block, n)) for s in starts])[:n]
        ma = stats(a[pos])["mdd"]
        mb = stats(b[pos])["mdd"]
        if ma - mb <= 0:
            cnt += 1
    return cnt / NBOOT


def main() -> int:
    D = build()
    idx, tb = D["idx"], D["tb"]
    base_mix = (D["C0"] + D["G"] + D["T"]) / 3.0
    base = lev(base_mix, tb)
    variants = {
        "X1_4등분": (D["C0"] + D["G"] + D["T"] + D["X"]) / 4.0,
        "X2_금대체": (D["C0"] + D["T"] + D["X"]) / 3.0,
        "X3_1/6": (5.0 / 6.0) * base_mix + D["X"] / 6.0,
    }
    sb = stats(base)
    res = {"window": [str(idx[0].date()), str(idx[-1].date())], "days": int(len(idx)),
           "lev": LEV, "base": {k: (round(v, 2) if isinstance(v, float) else v)
                                for k, v in sb.items()},
           "variants": {}}
    print("창", res["window"][0], "~", res["window"][1], len(idx), "행")
    print("EQ3T 기준 %.2f / %.2f / %.3f" % (sb["cagr"], sb["mdd"], sb["sharpe"]))
    for nm, M in variants.items():
        r = lev(M, tb)
        s = stats(r)
        f = s["mdd"] - sb["mdd"]
        dc = s["cagr"] - sb["cagr"]
        p = boot_dmdd(r, base)
        h1 = slice_stats(r, base, idx, *H1)
        h2 = slice_stats(r, base, idx, *H2)
        res["variants"][nm] = {"cagr": round(s["cagr"], 2), "mdd": round(s["mdd"], 2),
                               "sharpe": round(s["sharpe"], 3),
                               "f_dmdd": round(f, 2), "dcagr": round(dc, 2),
                               "p_dmdd_le0": round(p, 4),
                               "h1_f": h1, "h2_f": h2,
                               "half_same_sign": bool(h1 * h2 > 0)}
        print("%-9s %6.2f / %7.2f / %.3f  f %+5.2f  dCAGR %+5.2f  p %.3f  반쪽 %+5.2f·%+5.2f %s"
              % (nm, s["cagr"], s["mdd"], s["sharpe"], f, dc, p, h1, h2,
                 "일치" if h1 * h2 > 0 else "불일치"))
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    print("결과:", HERE / "result.json")
    return 0


def slice_stats(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex,
                lo: str, hi: str) -> float:
    sel = (idx >= lo) & (idx <= hi)
    return round(stats(a[sel])["mdd"] - stats(b[sel])["mdd"], 2)


if __name__ == "__main__":
    raise SystemExit(main())
