#!/usr/bin/env python3
"""q197 — 2배 롱 상한에서 C0·T′ 혼합 비중을 다시 고르면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q197_mix_under_cap (커밋 726caab).
혼합 w·C0 + (1−w)·T′, 배율 L(w) = 2.0 / 평균롱(w) 로 롱 노출을 2배에 고정한다.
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
THR, ALPHA, NBOOT, BLOCK, SEED = 0.020, 0.10, 2000, 12, 20261209
LEV_REF, VOL_K_TGT, VOL_K_CAP = 1.47, 0.08, 3.0
WINS = (60, 120)
TARGET_LONG = 2.0
BOARD = REPO / "projects/quant/knowledge/board"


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
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    kd = kk.shift(1).reindex(per_f).ffill().fillna(1.0)
    Kv = pd.Series(np.asarray(kd, dtype=float), index=full)
    C = {c: D[c].reindex(idx).ffill().fillna(0.0).to_numpy(float) for c in ("C0", "G")}
    C["T_k"] = (tb_f + Kv * tex_f).reindex(idx).ffill().fillna(0.0).to_numpy(float)
    return idx, tb, C


def long_t_series(idx: pd.DatetimeIndex) -> np.ndarray:
    """T′ 다리의 일별 롱 노출. 보드 LB1 장부(배율 1.47, 혼합 0.5/0.5)에서 되돌린다."""
    w = pd.read_csv(BOARD / "weights_monthly.csv", parse_dates=["decision_date"])
    w = w[(w.book == "LB1")].set_index("decision_date").sort_index()
    lg = w[["SPX", "B10", "GOLD", "COM", "USD"]].sum(axis=1)
    lt = (lg / LEV_REF - 0.5) / 0.5
    return lt.reindex(idx, method="ffill").fillna(1.0).to_numpy(float)


def rp_weights(idx, C, win):
    """f = σ_T/(σ_C+σ_T). 전일까지의 후행 변동성만 쓴다(1일 오프셋)."""
    c = pd.Series(C["C0"], index=idx)
    k = pd.Series(C["T_k"], index=idx)
    sc = c.rolling(win, min_periods=win // 2).std().shift(1)
    sk = k.rolling(win, min_periods=win // 2).std().shift(1)
    f = (sk / (sc + sk)).fillna(0.5)
    return f.to_numpy(float)


def main() -> int:
    idx, tb, C = legs()
    lt = long_t_series(idx)
    res = {}
    mets = {}
    levs = {}
    fs = {win: rp_weights(idx, C, win) for win in WINS}
    w_base = np.full(len(idx), 0.5)
    for w in (0.5,) + WINS:
        f = w_base if w == 0.5 else fs[w]
        rmix = f * C["C0"] + (1.0 - f) * C["T_k"]
        long_mix = f * 1.0 + (1.0 - f) * lt
        L = TARGET_LONG / float(np.mean(long_mix))
        levs[w] = (round(L, 3), round(float(np.mean(long_mix)), 3), round(float(np.max(long_mix * L)), 3))
        r = lever(rmix, tb, L)
        mets[w] = (r, metrics(r))
    for w in WINS:
        fw = fs[w]
        turn = float(np.mean(np.abs(np.diff(fw)))) * 252.0
        levs[w] = levs[w] + (round(turn, 2),)
    base_r, (mc, mm_, mcal) = mets[0.5]
    for w in WINS:
        r, (cagr, mdd, calmar) = mets[w]
        p = boot_p(r, base_r, idx)
        i1 = (idx >= H1[0]) & (idx <= H1[1])
        i2 = (idx >= H2[0]) & (idx <= H2[1])
        h1 = metrics(r[i1])[2] - metrics(base_r[i1])[2]
        h2 = metrics(r[i2])[2] - metrics(base_r[i2])[2]
        fcal = calmar - mcal
        ok = (fcal >= THR) and (p <= ALPHA) and (mdd >= mm_) \
            and (h1 > 0) and (h2 > 0)
        res["vol%d" % w] = {"win": w, "cagr": round(cagr, 2), "mdd": round(mdd, 2),
                            "calmar": round(calmar, 3), "fcal": round(fcal, 3),
                            "dmdd": round(mdd - mm_, 2), "dcagr": round(cagr - mc, 2),
                            "p": round(p, 3), "h1": round(h1, 3), "h2": round(h2, 3),
                            "lev": levs[w][0], "long_mean": levs[w][1], "long_max": levs[w][2],
                            "pass": bool(ok)}

    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {"window": [LO, HI], "days": int(len(idx)), "n": 5, "lev_ref": LEV_REF, "target_long": TARGET_LONG,
           "thr_fcal": THR, "alpha": ALPHA,
           "base_LB1": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
           "results": res, "board": board,
           "verdict": "채택" if any(v["pass"] for v in res.values()) else "미달"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (기준 배율 %.2f, 롱 %.2f 고정, MOC)" % (LO, HI, len(idx), LEV_REF, TARGET_LONG))
    print("기준 w0.50  CAGR %.2f  MDD %.2f  Calmar %.3f" % (mc, mm_, mcal))
    print("%-8s %7s %7s %7s %6s %6s %6s %5s %6s %6s  %s" %
          ("칸", "CAGR", "MDD", "Calmar", "ΔCAGR", "ΔCalmar", "ΔMDD", "p", "앞", "뒤", "판정"))
    for k, v in res.items():
        print("%-8s %7.2f %7.2f %7.3f %+6.2f %+6.3f %+6.2f %5.3f %+6.3f %+6.3f  %s" %
              (k, v["cagr"], v["mdd"], v["calmar"], v["dcagr"], v["fcal"], v["dmdd"], v["p"],
               v["h1"], v["h2"], "채택" if v["pass"] else "미달"))
    print("보드:", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
