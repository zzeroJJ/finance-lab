#!/usr/bin/env python3
"""q127 — 국가 ETF 19종 단면 모멘텀(달러중립) 슬리브를 LB1에 섞으면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q127_country_xs_mom (커밋 df0974a).
기준 LB1 = (C0/2 + T'/2) x 1.64, T' = T-bill + k(T - T-bill), 5자산 TSMOM (q126과 같은 엔진).
슬리브 = 19개 국가 ETF 12개월 초과수익 단면 z -> clip(z,-2,2) -> 달러중립화 -> 총노출 1 -> 변동성목표 10%.
칸 = (1-c) LB1 + c 슬리브, c in {0.20, 0.35, 0.50}. 월 리밸런스, 5bp.
창 2004-01-02~2026-11-27 (ETF 조정종가 마지막 날), MOC, 조달 T-bill + 2.0%/yr, 차입 50bp/yr.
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
CETF = RAW / "country_etf_20261210"
TICKERS = ["EWG", "EWU", "EWJ", "EWA", "EWC", "EWH", "EWS", "EWT", "EWY", "EWM",
           "EWZ", "EWQ", "EWP", "EWN", "EWI", "EWW", "EWL", "EWO", "EWD"]
LO, HI = "2004-01-02", "2026-11-27"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-27")
THR, ALPHA, NBOOT, BLOCK, SEED = 0.030, 0.10, 2000, 12, 20261210
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD = 1.64, 0.08, 3.0, 0.02
SLV_VOL_TGT, SLV_K_CAP, BORROW = 0.10, 2.0, 0.0050
COST = 0.0005
CELLS = (0.20, 0.35, 0.50)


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
    return {
        "SPX": pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.R_SPX.index)),
        "BOND": pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.R_B10.index)),
        "GOLD": gold_ret,
        "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
        "USD": S.price("dxy_yahoo_1d.csv").pct_change(),
    }


def tsmom_weights(rd: dict[str, pd.Series], tb_m: pd.Series) -> pd.DataFrame:
    months = pd.PeriodIndex(tb_m.index, freq="M")
    EX = pd.DataFrame({k: month_ret(v).reindex(months) for k, v in rd.items()})
    for k in ("SPX", "BOND", "GOLD"):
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
    tex_m = (1.0 + tex_d).groupby(per).apply(lambda x: float(np.prod(x))) - 1.0
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    kd = kk.shift(1)
    Kv = pd.Series(kd.reindex(per).to_numpy(float), index=tb_d.index)
    t_k = tb_d + Kv.fillna(1.0) * tex_d
    mix = 0.5 * C0 + 0.5 * t_k
    r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)
    return r, Kv


def country_panel(tb_d: pd.Series) -> pd.DataFrame:
    out = {}
    for t in TICKERS:
        s = pd.read_csv(CETF / f"{t}.csv", parse_dates=["date"]).set_index("date")["adjclose"]
        s.index = pd.DatetimeIndex(s.index)
        out[t] = s.pct_change()
    return pd.DataFrame(out).reindex(tb_d.index).fillna(0.0)


def sleeve(tb_d: pd.Series, rdf: pd.DataFrame, tb_m: pd.Series):
    months = pd.PeriodIndex(tb_m.index, freq="M")
    EX = pd.DataFrame({t: month_ret(rdf[t]).reindex(months) for t in rdf.columns})
    tb_cum12 = ((1.0 + tb_m.reindex(months)).rolling(12, min_periods=12).apply(np.prod, raw=True) - 1.0)
    cum12 = ((1.0 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True) - 1.0)
    F = cum12.sub(tb_cum12, axis=0)
    med = F.median(axis=1)
    mad = (F.sub(med, axis=0)).abs().median(axis=1)
    sd = F.std(axis=1)
    scale = mad.where(mad > 1e-12, sd)
    Z = F.sub(med, axis=0).div(scale.where(scale > 1e-12), axis=0)
    U = Z.clip(-2.0, 2.0)
    U = U.sub(U.mean(axis=1), axis=0)
    den = U.abs().sum(axis=1)
    W = U.div(den.where(den > 1e-12), axis=0).fillna(0.0)
    W = W.loc[W.index >= months[11]] if len(months) > 11 else W

    # monthly sleeve return from weights (applied next month)
    Wl = W.sort_index().shift(1)
    Wl.index = pd.PeriodIndex(Wl.index, freq="M")
    per = pd.PeriodIndex(tb_d.index, freq="M")
    wdf = pd.DataFrame({t: pd.Series(Wl[t].reindex(per).to_numpy(float), index=tb_d.index)
                        for t in W.columns})
    short_not = wdf.clip(upper=0.0).abs().sum(axis=1)
    gross_d = wdf.abs().sum(axis=1)
    r_slv = (wdf * rdf).sum(axis=1) - BORROW / 252.0 * short_not

    # vol target on monthly sleeve return
    r_m = (1.0 + r_slv).groupby(per).apply(lambda x: float(np.prod(x))) - 1.0
    vol36 = r_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (SLV_VOL_TGT / vol36).clip(upper=SLV_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    Kv = pd.Series(kk.shift(1).reindex(per).to_numpy(float), index=tb_d.index)
    r_slv_k = Kv.fillna(1.0) * r_slv

    # sleeve-internal turnover cost
    to = W.diff().abs().sum(axis=1).fillna(W.abs().sum(axis=1))
    to.index = pd.PeriodIndex(to.index, freq="M")
    to_d = pd.Series(to.reindex(per).to_numpy(float), index=tb_d.index).fillna(0.0)
    r_slv_k = r_slv_k - COST * to_d

    return r_slv_k, W, Kv, gross_d


def mix_book(r_lb: pd.Series, r_sl: pd.Series, c: float) -> pd.Series:
    per = pd.PeriodIndex(r_lb.index, freq="M")
    months = np.unique(per)
    w_lb, w_sl = 1.0 - c, c
    v_lb, v_sl = w_lb, w_sl
    out = np.empty(len(r_lb))
    a_lb = r_lb.to_numpy(float)
    a_sl = r_sl.to_numpy(float)
    newmonth = np.ones(len(r_lb), bool)
    newmonth[1:] = per[1:] != per[:-1]
    total_prev = 1.0
    for i in range(len(r_lb)):
        if newmonth[i] and i > 0:
            tot = v_lb + v_sl
            cur_lb, cur_sl = v_lb / tot, v_sl / tot
            turn = abs(cur_lb - w_lb) + abs(cur_sl - w_sl)
            v_lb, v_sl = w_lb * tot * (1.0 - COST * turn), w_sl * tot * (1.0 - COST * turn)
            total_prev = v_lb + v_sl
        v_lb *= (1.0 + a_lb[i])
        v_sl *= (1.0 + a_sl[i])
        tot = v_lb + v_sl
        out[i] = tot / total_prev - 1.0
        total_prev = tot
    return pd.Series(out, index=r_lb.index)


def main() -> int:
    A.COST_BPS = 0.0
    D = E.load_q54().daily_assets(S.tb_month())
    tb_d = pd.Series(np.asarray(D["tb"], float), index=pd.DatetimeIndex(D["tb"].index))
    C0 = pd.Series(np.asarray(D["C0"], float), index=tb_d.index).ffill().fillna(0.0)
    gold_d = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.gold_d.index))
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    tb_m = month_ret(tb_d)

    rd5 = daily_returns(gold_ret)
    W5 = tsmom_weights(rd5, tb_m)
    leg5 = t_leg(rd5, W5, tb_d)
    r_lb, K5 = lb1(leg5, tb_d, C0)

    rdf = country_panel(tb_d)
    r_sl, Wsl, Ksl, gross_d = sleeve(tb_d, rdf, tb_m)

    idx = pd.DatetimeIndex(tb_d.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    b = r_lb.reindex(idx).to_numpy(float)
    mc, mm_, mcal = metrics(b)

    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {}
    for col in ("B0", "B1", "C0", "EQ3T", "LB1"):
        rr = bd[col].pct_change().fillna(0.0).to_numpy(float)
        cg, md, cm = metrics(rr)
        board[col] = {"cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3)}
    bb = bd["LB1"].pct_change().fillna(0.0).to_numpy(float)
    sel = {"cagr": round(abs(mc - board["LB1"]["cagr"]) <= 0.05, 4),
           "mdd": round(abs(mm_ - board["LB1"]["mdd"]) <= 0.05, 4),
           "calmar": round(abs(mcal - board["LB1"]["calmar"]) <= 0.002, 4)}
    sel_ok = all(bool(v) for v in sel.values())

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    sl = r_sl.reindex(idx).to_numpy(float)
    sc, sm, scal = metrics(sl)
    corr = float(np.corrcoef(b, sl)[0, 1])

    cells = {}
    for c in CELLS:
        x = mix_book(r_lb, r_sl, c).reindex(idx).to_numpy(float)
        cg, md, cm = metrics(x)
        p = boot_p(x, b, idx)
        h1 = metrics(x[i1])[2] - metrics(b[i1])[2]
        h2 = metrics(x[i2])[2] - metrics(b[i2])[2]
        fcal = cm - mcal
        ok = (fcal >= THR) and (p <= ALPHA) and (md >= mm_) and (cg - mc >= -0.50) \
            and (h1 > 0) and (h2 > 0)
        cells[f"c{c:.2f}"] = {
            "cagr": round(cg, 2), "mdd": round(md, 2), "calmar": round(cm, 3),
            "fCAGR": round(cg - mc, 2), "fMDD": round(md - mm_, 2), "fCalmar": round(fcal, 3),
            "p": round(p, 3), "h1": round(h1, 3), "h2": round(h2, 3), "pass": bool(ok),
        }

    wsl_idx = Wsl.reindex(pd.PeriodIndex(idx, freq="M")).dropna(how="all")
    diag = {
        "corr_lb1_sleeve": round(corr, 3),
        "sleeve_cagr": round(sc, 2), "sleeve_mdd": round(sm, 2), "sleeve_calmar": round(scal, 3),
        "k_avg": round(float(Ksl.reindex(idx).mean()), 2),
        "avg_long": round(float((wsl_idx > 0).sum(axis=1).mean()), 1),
        "avg_short": round(float((wsl_idx < 0).sum(axis=1).mean()), 1),
        "avg_top_w": round(float(wsl_idx.max(axis=1).mean()) * 100, 1),
        "months": int(len(wsl_idx)),
    }

    out = {
        "window": [LO, HI], "days": int(len(idx)), "n": 3, "lev": LEV,
        "thr_fcal": THR, "alpha": ALPHA, "seed": SEED, "block": BLOCK, "nboot": NBOOT,
        "selftest": {"engine": {"cagr": round(mc, 2), "mdd": round(mm_, 2), "calmar": round(mcal, 3)},
                     "board_LB1": board["LB1"], "ok": sel_ok, "checks": sel},
        "baselines": board,
        "sleeve_standalone": {"cagr": round(sc, 2), "mdd": round(sm, 2), "calmar": round(scal, 3)},
        "cells": cells,
        "diag": diag,
        "verdict": "채택" if any(v["pass"] for v in cells.values()) else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print("창 %s ~ %s %d행 (배율 %.2f, MOC)" % (LO, HI, len(idx), LEV))
    print("자기검정 LB1 엔진 CAGR %.2f MDD %.2f Calmar %.3f | 보드 %.2f %.2f %.3f | %s"
          % (mc, mm_, mcal, board["LB1"]["cagr"], board["LB1"]["mdd"], board["LB1"]["calmar"],
             "일치" if sel_ok else "불일치"))
    print("슬리브 단독 CAGR %.2f MDD %.2f Calmar %.3f | 상관 %.3f | k %.2f 롱 %.1f 숏 %.1f"
          % (sc, sm, scal, corr, diag["k_avg"], diag["avg_long"], diag["avg_short"]))
    for k, v in cells.items():
        print("%s CAGR %6.2f MDD %7.2f Calmar %.3f | ΔCAGR %+5.2f ΔMDD %+5.2f ΔCalmar %+.3f p %.3f 앞 %+.3f 뒤 %+.3f %s"
              % (k, v["cagr"], v["mdd"], v["calmar"], v["fCAGR"], v["fMDD"], v["fCalmar"],
                 v["p"], v["h1"], v["h2"], "PASS" if v["pass"] else "미달"))
    print("기준선", board)
    print("판정:", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
