#!/usr/bin/env python3
"""q121 — T′의 k 규칙을 바꾸면 LB1의 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q121_lb1_krule.
혼합은 C0/2 + T′/2, 배율 1.64 고정. k 규칙 네 칸: 변동성목표 6%·10%, k 배수 0.7·1.3.
주 통계량 ΔCalmar. 창 2004-01-02~2026-11-30, MOC, 비용 0, 조달 T-bill + 2.0%/yr.
"""
from __future__ import annotations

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
import sleeves as S  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.030, 0.10, 2000, 12, 20261209
LEV, VOL_K_TGT, VOL_K_CAP = 1.64, 0.08, 3.0
CELLS = ("vt06", "vt10", "x07", "x13")


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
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
        fs[i] = metrics(a[rows])[2] - metrics(b[rows])[2]
    return float((fs <= 0).mean())


def lever(r: np.ndarray, tb: np.ndarray, L: float) -> np.ndarray:
    return L * r - (L - 1.0) * (tb + 0.02 / 252.0)


def legs() -> tuple[pd.DatetimeIndex, np.ndarray, dict]:
    A.COST_BPS = 0.0
    D = E.load_q54().daily_assets(S.tb_month())
    idx = pd.DatetimeIndex(D["tb"].index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)
    full = pd.DatetimeIndex(D["tb"].index)
    tb_f = D["tb"].reindex(full).fillna(0.0)
    tex_f = D["T"].reindex(full).ffill().fillna(0.0) - tb_f
    per_f = pd.PeriodIndex(full, freq="M")
    texm = tex_f.groupby(per_f).apply(lambda x: (1.0 + x).prod() - 1.0)
    vol36 = texm.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    vol36.index = pd.PeriodIndex(vol36.index, freq="M")

    def kser(tgt: float, mult: float) -> pd.Series:
        kk = (tgt / vol36).clip(upper=VOL_K_CAP) * mult
        kd = kk.shift(1).reindex(per_f).ffill().fillna(1.0)
        return pd.Series(np.asarray(kd, dtype=float), index=full)

    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G")}
    return idx, tb, C, tb_f, tex_f, kser


SPEC = {"vt06": (0.06, 1.0), "vt10": (0.10, 1.0), "x07": (VOL_K_TGT, 0.7),
        "x13": (VOL_K_TGT, 1.3), "base": (VOL_K_TGT, 1.0)}


def main() -> int:
    idx, tb, C, tb_f, tex_f, kser = legs()
    res = {}
    mets = {}
    for nm, (tgt, mult) in SPEC.items():
        tk = (tb_f + kser(tgt, mult) * tex_f).reindex(idx).ffill().fillna(0.0).to_numpy(float)
        r = lever(0.5 * C["C0"] + 0.5 * tk, tb, LEV)
        mets[nm] = (r, metrics(r))
    base_r, (mc, mm_, mcal) = mets["base"]
    for nm in CELLS:
        w = nm
        r, (cagr, mdd, calmar) = mets[w]
        p = boot_p(r, base_r, idx)
        i1 = (idx >= H1[0]) & (idx <= H1[1])
        i2 = (idx >= H2[0]) & (idx <= H2[1])
        h1 = metrics(r[i1])[2] - metrics(base_r[i1])[2]
        h2 = metrics(r[i2])[2] - metrics(base_r[i2])[2]
        fcal = calmar - mcal
        ok = (w != 0.50) and (fcal >= THR) and (p <= ALPHA) and (mdd >= mm_) \
            and (np.sign(h1) == np.sign(h2))
        res[nm] = {"w": w, "cagr": round(cagr, 2), "mdd": round(mdd, 2),
                            "calmar": round(calmar, 3), "f": round(cagr - mc, 2),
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

    out = {"window": [LO, HI], "days": int(len(idx)), "n": 4, "lev": LEV,
           "thr_fcal": THR, "alpha": ALPHA,
           "base_LB1": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
           "results": res, "board": board,
           "verdict": "채택" if any(v["pass"] for v in res.values()) else "미달"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (배율 %.2f, MOC)" % (LO, HI, len(idx), LEV))
    print("기준 현행 k  CAGR %.2f  MDD %.2f  Calmar %.3f" % (mc, mm_, mcal))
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
