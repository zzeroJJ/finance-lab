#!/usr/bin/env python3
"""q126 — TSMOM 유니버스에 선진국 주식(EFA)을 더하면 LB1의 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q126_intl_equity_tsmom (커밋 bc9b70c).
기준 LB1 = (C0/2 + T′/2) × 1.64, T′ = T-bill + k(T − T-bill), 5자산 TSMOM.
변형 = 같은 규칙에 EFA 한 자산을 더한 6자산 TSMOM. 배율·k·혼합비·비용 불변.
창 2004-01-02~2026-11-30, MOC, 비용 0, 조달 T-bill + 2.0%/yr.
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

RAW = REPO / "projects/quant/code/cache/raw"
EFA = RAW / "intl_equity_etf_20261204" / "EFA.csv"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.030, 0.10, 2000, 12, 20261210
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD = 1.64, 0.08, 3.0, 0.02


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


def month_ret(s: pd.Series) -> pd.Series:
    s = s.dropna()
    per = pd.PeriodIndex(s.index, freq="M")
    out = (1.0 + s).groupby(per).apply(lambda x: float(np.prod(x)))
    out.index = pd.PeriodIndex(out.index, freq="M")
    return out - 1.0


def daily_returns(gold_ret: pd.Series) -> dict[str, pd.Series]:
    efa = pd.read_csv(EFA, parse_dates=["date"]).set_index("date")["adjclose"]
    efa.index = pd.DatetimeIndex(efa.index)
    return {
        "SPX": pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.R_SPX.index)),
        "BOND": pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.R_B10.index)),
        "GOLD": gold_ret,
        "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
        "USD": S.price("dxy_yahoo_1d.csv").pct_change(),
        "EFA": efa.pct_change(),
    }


def tsmom_weights(rd: dict[str, pd.Series], tb_m: pd.Series) -> pd.DataFrame:
    months = pd.PeriodIndex(tb_m.index, freq="M")
    EX = pd.DataFrame({k: month_ret(v).reindex(months) for k, v in rd.items()})
    for k in ("SPX", "BOND", "GOLD", "EFA"):
        if k in EX:
            EX[k] = EX[k] - tb_m.reindex(months)
    f = pd.DataFrame(0.0, index=months, columns=EX.columns)
    for h in (1, 3, 12):
        r = (1.0 + EX).rolling(h, min_periods=h).apply(np.prod, raw=True) - 1.0
        f += (r > 0).astype(float) / 3.0
    good = ((1.0 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True)).notna().all(axis=1)
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    W = (f * iv.div(iv.sum(axis=1), axis=0))[good]
    return W


def t_leg(rd: dict[str, pd.Series], W: pd.DataFrame, tb_d: pd.Series) -> pd.Series:
    per = pd.PeriodIndex(tb_d.index, freq="M")
    Wl = W.sort_index().shift(1)
    Wl.index = pd.PeriodIndex(Wl.index, freq="M")
    wdf = pd.DataFrame({k: pd.Series(Wl[k].reindex(per).to_numpy(float), index=tb_d.index)
                        for k in W.columns})
    rdf = pd.DataFrame({k: v.reindex(tb_d.index).fillna(0.0) for k, v in rd.items()})
    gross = wdf.abs().sum(axis=1)
    return (wdf * rdf).sum(axis=1) + (1.0 - gross).clip(lower=0.0) * tb_d


def lb1(leg: pd.Series, tb_d: pd.Series, C0: pd.Series) -> tuple[pd.Series, pd.Series]:
    per = pd.PeriodIndex(tb_d.index, freq="M")
    tex_d = leg - tb_d
    tex_m = month_ret(tex_d) if False else (1.0 + tex_d).groupby(per).apply(lambda x: float(np.prod(x))) - 1.0
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    kd = kk.shift(1)
    Kv = pd.Series(kd.reindex(per).to_numpy(float), index=tb_d.index)
    t_k = tb_d + Kv.fillna(1.0) * tex_d
    mix = 0.5 * C0 + 0.5 * t_k
    r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)
    return r, Kv


def main() -> int:
    A.COST_BPS = 0.0
    D = E.load_q54().daily_assets(S.tb_month())
    tb_d = pd.Series(np.asarray(D["tb"], float), index=pd.DatetimeIndex(D["tb"].index))
    C0 = pd.Series(np.asarray(D["C0"], float), index=tb_d.index).ffill().fillna(0.0)
    gold_d = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.gold_d.index))
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    tb_m = month_ret(tb_d)

    rd6 = daily_returns(gold_ret)
    rd5 = {k: v for k, v in rd6.items() if k != "EFA"}
    W6 = tsmom_weights(rd6, tb_m)
    W5 = tsmom_weights(rd5, tb_m)
    leg5 = t_leg(rd5, W5, tb_d)
    leg6 = t_leg(rd6, W6, tb_d)
    r5, K5 = lb1(leg5, tb_d, C0)
    r6, K6 = lb1(leg6, tb_d, C0)

    idx = pd.DatetimeIndex(tb_d.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    b = r5.reindex(idx).to_numpy(float)
    v = r6.reindex(idx).to_numpy(float)

    mc, mm_, mcal = metrics(b)
    vc, vm, vcal = metrics(v)
    p = boot_p(v, b, idx)
    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    h1 = metrics(v[i1])[2] - metrics(b[i1])[2]
    h2 = metrics(v[i2])[2] - metrics(b[i2])[2]
    fcal = vcal - mcal
    ok = (fcal >= THR) and (p <= ALPHA) and (vm >= mm_) and (vc - mc >= -0.50) \
        and (np.sign(h1) == np.sign(h2) == 1.0)

    diag = {}
    w6w = W6.reindex(pd.PeriodIndex(idx, freq="M")).dropna()
    diag["efa_avg_w"] = round(float(w6w["EFA"].mean()) * 100, 2) if len(w6w) else None
    diag["efa_max_w"] = round(float(w6w["EFA"].max()) * 100, 2) if len(w6w) else None
    diag["efa_share_gt5"] = round(float((w6w["EFA"] > 0.05).mean()) * 100, 1) if len(w6w) else None
    diag["corr_t5_t6"] = round(float(np.corrcoef(leg5.reindex(idx).to_numpy(float),
                                                 leg6.reindex(idx).to_numpy(float))[0, 1]), 3)
    diag["k_avg5"] = round(float(K5.reindex(idx).mean()), 2)
    diag["k_avg6"] = round(float(K6.reindex(idx).mean()), 2)

    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[c].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[c] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}

    out = {
        "window": [LO, HI], "days": int(len(idx)), "n": 1, "lev": LEV,
        "thr_fcal": THR, "alpha": ALPHA, "seed": SEED,
        "selftest_q120": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3),
                          "target": [15.86, -24.90, 0.637],
                          "ok": bool(abs(mc - 15.86) <= 0.05 and abs(mm_ + 24.90) <= 0.05
                                     and abs(mcal - 0.637) <= 0.002)},
        "base_5asset_LB1": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
        "var_6asset_LB1": {"cagr": round(vc, 2), "mdd": round(vm, 2), "calmar": round(vcal, 3),
                           "f": round(vc - mc, 2), "fcal": round(fcal, 3),
                           "dmdd": round(vm - mm_, 2), "p": round(p, 3),
                           "h1": round(h1, 3), "h2": round(h2, 3), "pass": bool(ok)},
        "diag": diag, "board": board,
        "verdict": "채택" if ok else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (배율 %.2f, MOC, 비용 0)" % (LO, HI, len(idx), LEV))
    print("자기검정 5자산  CAGR %.2f  MDD %.2f  Calmar %.3f  (목표 15.86 / -24.90 / 0.637) %s"
          % (mc, mm_, mcal, "일치" if out["selftest_q120"]["ok"] else "불일치"))
    print("6자산     CAGR %.2f  MDD %.2f  Calmar %.3f" % (vc, vm, vcal))
    print("ΔCAGR %+.2f  ΔMDD %+.2f  ΔCalmar %+.3f  p %.3f  앞 %+.3f  뒤 %+.3f"
          % (vc - mc, vm - mm_, fcal, p, h1, h2))
    print("진단", diag)
    print("보드", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
