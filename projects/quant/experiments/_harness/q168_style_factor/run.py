#!/usr/bin/env python3
"""q168 — 스타일 팩터(가치 HML·모멘텀 Mom) 롱숏 슬리브를 LB1에 얹으면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q168_style_factor (커밋 5e18450, rebase 전 d55def8).
기준 LB1 = 1.64*(0.5*C0 + 0.5*T_k) - 0.64*(tb+2.0%/yr), T = 5자산 TSMOM (q151~q167 엔진).
슬리브: S = 0.5*HML + 0.5*Mom (Ken French 일별), r = r_LB1 + w*S - w*1.0%/252, w in {0.10, 0.20}.
창 2004-01-02~2026-09-30(끝 2026-09-30), MOC, 조달 T-bill+2.0%/yr, 배율 1.64.
"""
from __future__ import annotations

import json
import os
import re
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

RAW = REPO / "data/raw"
LO, HI = "2004-01-02", "2026-09-30"
SELF_HI = "2026-11-30"
SELF_TARGET = (15.88, -24.90)
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-09-30")
THR, ALPHA, PCELL, NBOOT, BLOCK, SEED = 0.030, 0.10, 0.05, 2000, 252, 168
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD = 1.64, 0.08, 3.0, 0.02
SLV_COST = 0.010  # 0.5%/yr 숏 차입 + 0.5%/yr 재구성, 슬리브 명목 대비
CELLS = (0.10, 0.20)


def metrics(r: np.ndarray) -> tuple[float, float, float]:
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def mdd_dates(r: np.ndarray, idx: pd.DatetimeIndex) -> tuple[str, str]:
    eq = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(eq)
    dd = eq / peak - 1.0
    t = idx[int(np.argmin(dd))]
    p = idx[int(np.argmax(eq[: int(np.argmin(dd)) + 1]))]
    return str(p.date()), str(t.date())


def boot_p(a: np.ndarray, b: np.ndarray, idx: pd.DatetimeIndex) -> float:
    n = len(a)
    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLOCK))
    fs = np.empty(NBOOT)
    starts = np.arange(n)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        rows = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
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


def load_ff(path: Path, cols: list[str]) -> pd.DataFrame:
    lines = path.read_text(encoding="latin-1").splitlines()
    i = [k for k, l in enumerate(lines) if re.match(r"^\s*\d{8}\s*,", l)][0]
    rows = []
    for l in lines[i:]:
        parts = [p.strip() for p in l.split(",")]
        if not re.match(r"^\d{8}$", parts[0]):
            break
        rows.append(parts)
    df = pd.DataFrame(rows, columns=["date"] + cols)
    df["date"] = pd.to_datetime(df["date"], format="%Y%m%d")
    for c in cols:
        df[c] = pd.to_numeric(df[c], errors="coerce")
    return df.set_index("date")


def cell_stats(r: np.ndarray, idx: pd.DatetimeIndex) -> dict:
    cagr, mdd, cal = metrics(r)
    p0, p1 = mdd_dates(r, idx)
    return {"cagr": round(cagr, 4), "mdd": round(mdd, 4), "calmar": round(cal, 4),
            "mdd_peak": p0, "mdd_trough": p1}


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

    # --- 자기검정 1: 엔진 재현 (2004-01-02~2026-11-30) ---
    m_self = pd.DatetimeIndex(tb_d.index)
    mask_self = (m_self >= "2004-01-02") & (m_self <= SELF_HI)
    st = metrics(r_lb.to_numpy(float)[mask_self])
    self_ok = abs(st[0] - SELF_TARGET[0]) <= 0.02 and abs(st[1] - SELF_TARGET[1]) <= 0.02

    # --- 팩터 ---
    ff = load_ff(RAW / "ff_factors_daily.csv", ["MktRF", "SMB", "HML", "RF"])
    mom = load_ff(RAW / "ff_momentum_daily.csv", ["Mom"])
    fac = pd.DataFrame({"HML": ff["HML"] / 100.0, "Mom": mom["Mom"] / 100.0})
    fac = fac.reindex(tb_d.index)
    n_miss = int(fac.isna().sum().sum())
    fac = fac.fillna(0.0)
    slv = 0.5 * fac["HML"] + 0.5 * fac["Mom"]

    # --- 판정 창 ---
    idx = pd.DatetimeIndex(tb_d.index)
    mask = (idx >= LO) & (idx <= HI)
    idxj = idx[mask]
    a_lb = r_lb.to_numpy(float)[mask]
    s_arr = slv.to_numpy(float)[mask]
    tb_arr = tb_d.to_numpy(float)[mask]
    base = metrics(a_lb)

    # 자기검정 2: w=0 항등
    ident = np.abs((a_lb + 0.0 * s_arr) - a_lb).max()
    # 자기검정 3: 슬리브 단독 통계
    slv_m = float(np.mean(s_arr) * 252 * 100)
    slv_v = float(np.std(s_arr, ddof=1) * np.sqrt(252) * 100)
    corr = float(np.corrcoef(a_lb, s_arr)[0, 1])
    hml_m = float(fac["HML"].reindex(idxj).mean() * 252 * 100)
    mom_m = float(fac["Mom"].reindex(idxj).mean() * 252 * 100)
    hml_mdd = float((np.cumprod(1.0 + fac["HML"].reindex(idxj)) /
                     np.maximum.accumulate(np.cumprod(1.0 + fac["HML"].reindex(idxj))) - 1.0).min() * 100)
    mom_mdd = float((np.cumprod(1.0 + fac["Mom"].reindex(idxj)) /
                     np.maximum.accumulate(np.cumprod(1.0 + fac["Mom"].reindex(idxj))) - 1.0).min() * 100)

    out = {
        "window": [LO, HI], "days": int(len(idxj)), "n": len(CELLS),
        "lev": LEV, "thr_fcal": THR, "alpha": ALPHA, "p_cell": PCELL,
        "seed": SEED, "block": BLOCK, "nboot": NBOOT,
        "selftest": {
            "engine_2004_20261130": {"cagr": round(st[0], 4), "mdd": round(st[1], 4),
                                     "calmar": round(st[2], 4)},
            "target": list(SELF_TARGET), "ok": bool(self_ok),
            "fac_missing_days": n_miss, "w0_identity_maxabs": float(ident),
        },
        "factor": {"sleeve_cagr_pct": round(slv_m, 4), "sleeve_vol_pct": round(slv_v, 4),
                   "corr_with_lb1": round(corr, 4),
                   "hml_cagr_pct": round(hml_m, 4), "mom_cagr_pct": round(mom_m, 4),
                   "hml_mdd_pct": round(hml_mdd, 4), "mom_mdd_pct": round(mom_mdd, 4)},
        "baseline": cell_stats(a_lb, idxj),
        "cells": {},
    }
    for w in CELLS:
        drag = w * SLV_COST / 252.0
        r = a_lb + w * s_arr - drag
        m = cell_stats(r, idxj)
        h1 = (idxj >= H1[0]) & (idxj <= H1[1])
        h2 = (idxj >= H2[0]) & (idxj <= H2[1])
        m["dcal"] = round(m["calmar"] - out["baseline"]["calmar"], 4)
        m["dcagr"] = round(m["cagr"] - out["baseline"]["cagr"], 4)
        m["dmdd"] = round(m["mdd"] - out["baseline"]["mdd"], 4)
        m["p"] = round(boot_p(r, a_lb, idxj), 4)
        m["h1"] = round(metrics(r[h1])[2] - metrics(a_lb[h1])[2], 4)
        m["h2"] = round(metrics(r[h2])[2] - metrics(a_lb[h2])[2], 4)
        m["pass"] = bool(m["dcal"] >= THR and m["dcagr"] >= 0.50 and m["dmdd"] >= -1.00
                         and m["p"] <= PCELL and m["h1"] > 0 and m["h2"] > 0)
        out["cells"][f"w{w:.2f}"] = m

    # 연도별 ΔCAGR 진단 (w=0.20)
    w = CELLS[-1]
    r20 = a_lb + w * s_arr - w * SLV_COST / 252.0
    yy = {}
    for y in np.unique(idxj.year):
        m_ = idxj.year == y
        yy[int(y)] = round(float(np.prod(1.0 + r20[m_]) - np.prod(1.0 + a_lb[m_])) * 100, 2)
    out["year_diff_w020_pct"] = yy
    # 낙폭 골 날의 슬리브 손익
    pk, tr = out["baseline"]["mdd_peak"], out["baseline"]["mdd_trough"]
    seg = (idxj >= pk) & (idxj <= tr)
    out["baseline_dd_segment"] = {"peak": pk, "trough": tr,
                                  "sleeve_sum_pct": round(float(s_arr[seg].sum()) * 100, 2)}

    fp = HERE / "result.json"
    fp.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.DataFrame({"date": idxj.strftime("%Y-%m-%d"), "LB1": a_lb,
                  "LB1_w020": r20, "sleeve": s_arr}).to_csv(HERE / "daily.csv", index=False)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
