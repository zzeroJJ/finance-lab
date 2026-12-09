#!/usr/bin/env python3
"""q119 — LB1에 금 다리를 더하면 낙폭이 더 얕아지는가.

사전등록: projects/quant/prereg.md §q119_lb1_gold.
기준 LB1 = (C0/2 + T′/2) × 1.64 (q074/q075 사양). 변형은 같은 혼합을 (1−w)로 줄이고
금 슬리브 G를 w만큼 더한 뒤 같은 1.64를 곱한다. w = 0.20·0.30·0.40, N=3.
주 통계량 ΔCalmar. 창 2004-01-02~2026-11-30, MOC, 비용 0, 조달 T-bill + 2.0%/yr.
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
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"

import equity_daily as E  # noqa: E402
import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.030, 0.10, 2000, 12, 20261209
LEV, VOL_K_TGT, VOL_K_CAP = 1.64, 0.08, 3.0
WS = (0.20, 0.30, 0.40)


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex, stat) -> float:
    per = pd.PeriodIndex(idx, freq="M")
    order = np.unique(per)
    pos = {m: np.where(per == m)[0] for m in order}
    rng = np.random.default_rng(SEED)
    n = len(order)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        take = np.concatenate([order[s:s + BLOCK] for s in st])[:n]
        rows = np.concatenate([pos[m] for m in take])
        fs[i] = stat(a[rows]) - stat(b[rows])
    return float((fs <= 0).mean())


def lever(r: np.ndarray, tb: np.ndarray, L: float) -> np.ndarray:
    """고정 배율. 조달은 t-bill + 2.0%/yr (q054 path와 같은 규약)."""
    return L * r - (L - 1.0) * (tb + 0.02 / 252.0)


def main() -> int:
    b0 = Q6B.monthly_books(0)
    A.COST_BPS = 0.0
    D = E.load_q54().daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    sel = (idx >= LO) & (idx <= HI)
    idx = idx[sel]
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)

    full = pd.DatetimeIndex(D["tb"].index)
    tb_f = D["tb"].reindex(full).fillna(0.0)
    tex_f = D["T"].reindex(full).ffill().fillna(0.0) - tb_f
    per_f = pd.PeriodIndex(full, freq="M")
    texm = tex_f.groupby(per_f).apply(lambda x: (1.0 + x).prod() - 1.0)
    vol36 = texm.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    kd = kk.shift(1).reindex(per_f).ffill().fillna(1.0)
    Kv = pd.Series(np.asarray(kd, dtype=float), index=full)

    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G")}
    C["T_k"] = (tb_f + Kv * tex_f).reindex(idx).ffill().fillna(0.0).to_numpy(float)

    mix = 0.5 * C["C0"] + 0.5 * C["T_k"]
    base = lever(mix, tb, LEV)
    mc, mm_, mcal = metrics(base)
    res = {}
    for w in WS:
        v = (1.0 - w) * mix + w * C["G"]
        r = lever(v, tb, LEV)
        cagr, mdd, calmar = metrics(r)
        f = cagr - mc
        fcal = calmar - mcal
        p = boot_p(r, base, idx, lambda x: metrics(x)[2])
        i1 = (idx >= H1[0]) & (idx <= H1[1])
        i2 = (idx >= H2[0]) & (idx <= H2[1])
        h1 = metrics(r[i1])[2] - metrics(base[i1])[2]
        h2 = metrics(r[i2])[2] - metrics(base[i2])[2]
        ok = (fcal >= THR) and (p <= ALPHA) and (mdd >= mm_) and (np.sign(h1) == np.sign(h2))
        res["금%.2f" % w] = {"w": w, "cagr": round(cagr, 2), "mdd": round(mdd, 2),
                            "calmar": round(calmar, 3), "f": round(f, 2),
                            "fcal": round(fcal, 3), "dmdd": round(mdd - mm_, 2),
                            "p": round(p, 3), "h1": round(h1, 3), "h2": round(h2, 3),
                            "pass": bool(ok)}

    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {"window": [LO, HI], "days": int(len(idx)), "n": 3, "lev": LEV,
           "thr_fcal": THR, "alpha": ALPHA,
           "base_LB1": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
           "results": res, "board": board,
           "verdict": "채택" if any(v["pass"] for v in res.values()) else "미달"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (배율 %.2f, MOC)" % (LO, HI, len(idx), LEV))
    print("기준 LB1  CAGR %.2f  MDD %.2f  Calmar %.3f" % (mc, mm_, mcal))
    print("%-8s %7s %7s %7s %6s %6s %6s %5s %6s %6s  %s" %
          ("칸", "CAGR", "MDD", "Calmar", "ΔCAGR", "ΔCalmar", "ΔMDD", "p", "앞", "뒤", "판정"))
    for k, v in res.items():
        print("%-8s %7.2f %7.2f %7.3f %+6.2f %+6.3f %+6.2f %5.3f %+6.3f %+6.3f  %s" %
              (k, v["cagr"], v["mdd"], v["calmar"], v["f"], v["fcal"], v["dmdd"], v["p"],
               v["h1"], v["h2"], "채택" if v["pass"] else "미달"))
    print("보드:", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
