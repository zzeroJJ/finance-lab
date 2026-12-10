#!/usr/bin/env python3
"""q156 — T 다리 변동성 목표 추정 창(W)을 36개월에서 60·24개월로 바꾸면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q156_tvol_window (커밋 9893524).
  k_t = clip(0.08 / σ_t^(W), 0, 3), σ^(W) = T 다리 월간 초과수익 W개월 sd × √12, 한 달 지연.
  W ∈ {36(기준), 24, 60}. 나머지(자산 5종·지평 {1,3,12}·역변동 가중·혼합 1/2·배율 1.64·MOC·5bp·조달 2.0%)는 동결.
창: 판정 LB1 1.64배 2004-01-02~2026-11-30. 보조 C0 1배 1988-01-04~2026-11-30.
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

LO_WARM = "1988-01-04"
LO = "2004-01-02"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
CELLS = {36: 24, 24: 18, 60: 48}   # W -> 최소 관측 개월
BASE_W = 36
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 156
BASE_H = (1, 3, 12)

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd) if dd < 0 else float("nan")


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    n = len(cal)

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxp_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    lbma = pd.read_csv(A.RAW / "lbma_gold_pm_1d.csv")
    lbma["date"] = pd.to_datetime(lbma["date"])
    lb = pd.to_numeric(lbma.set_index("date")["close"], errors="coerce").dropna().sort_index()
    J = A.gold.index.min()
    fsc = float(A.gold.loc[J]) / float(lb.asof(J))
    pre = lb[lb.index < J] * fsc
    g_all = pd.concat([pre, A.gold]).sort_index()
    g_all = g_all[~g_all.index.duplicated(keep="last")]
    gold_px = g_all.reindex(cal).ffill()
    com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal).ffill()
    usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal).ffill()

    px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px}
    rd = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
          "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}
    rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in ASSETS_T}, index=cal)

    def at(p: pd.Series, dates) -> np.ndarray:
        idx = p.index.to_numpy()
        pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
        out = np.full(len(pos), np.nan)
        ok = pos >= 0
        out[ok] = p.to_numpy(float)[pos[ok]]
        return out

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, fin: float = 0.0) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        if (pos < 0).any():
            raise ValueError("결정일이 달력에 없다")
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n_, m_ = M.shape
        h = np.zeros(m_)
        out = np.zeros(n_)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (fin / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    # ---------------- C0 월간 목표 ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    DD = pd.DatetimeIndex(c0t["D"])
    S_w = pd.Series(c0t["S"].to_numpy(float), index=DD)
    B_w = pd.Series(c0t["B"].to_numpy(float), index=DD)
    keep = ~DD.duplicated(keep="last")
    S_w, B_w = S_w[keep], B_w[keep]

    c0df = pd.DataFrame(0.0, index=S_w.index, columns=list(ASSETS_T))
    c0df["SPX"] = S_w.to_numpy(float)
    c0df["BOND"] = B_w.to_numpy(float)
    rC0 = sim(rmat, c0df, 0.004)

    # ---------------- T 다리 ----------------
    tb_px = (1.0 + tb).cumprod()
    tbx_m = at(tb_px, Dm)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS_T:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)

    def sign_score(D: pd.DatetimeIndex, hs) -> pd.DataFrame:
        tbx = at(tb_px, D)
        ff = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for hh in hs:
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS_T:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin_ = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin_
                cc[a] += fin_.astype(int)
        return (ff / cc.replace(0, np.nan)).fillna(0.0)

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)
    rT_m = sim(rmat, wT_m)
    segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
    keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
    sg = pd.Series(segn, index=cal).reindex(keepd)
    per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                    index=idxs)

    # ---------------- 창 격자 ----------------
    cells = {}
    for W, mp in CELLS.items():
        sig = tex.rolling(W, min_periods=mp).std() * np.sqrt(12.0)
        Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
        k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
        rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
        c0as = pd.DataFrame({a: at(c0df[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        Wdf = pd.DataFrame({a: 0.5 * c0as[a].to_numpy() + 0.5 * kk * at(wT_m[a], cal) for a in ASSETS_T}, index=cal)
        d = Wdf.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC0.reindex(cal).fillna(0.0) + 0.5 * rT2
        rs = (LEV * mix.to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        lb1 = pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)
        cells[W] = {"k": k_d, "rT2": rT2, "lb1": lb1, "turn": d, "sig": sig}

    res: dict = {"window": [LO, HI], "cells": {}, "grid": {}, "tables": {}}
    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    for W in CELLS:
        c = cells[W]
        res["tables"][f"LB1_W{W}"] = mets(c["lb1"])
        res["tables"][f"k_W{W}"] = {
            "mean": round(float(c["k"].loc[win].mean()), 3),
            "sd": round(float(c["k"].loc[win].std()), 4),
            "cap_hit_pct": round(float((c["k"].loc[win] >= VOL_CAP - 1e-9).mean()) * 100.0, 1),
            "min": round(float(c["k"].loc[win].min()), 3),
            "max": round(float(c["k"].loc[win].max()), 3),
            "sigma_mean_pct": round(float(c["sig"][(c["sig"].index >= pd.Timestamp(LO)) & (c["sig"].index <= pd.Timestamp(HI))].mean()) * 100.0, 2)}

    base = res["tables"][f"LB1_W{BASE_W}"]
    x = cells[BASE_W]["lb1"][(cells[BASE_W]["lb1"].index >= LO) & (cells[BASE_W]["lb1"].index <= HI)].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    bidx = np.arange(nb * BLOCK).reshape(nb, BLOCK)

    for W in CELLS:
        if W == BASE_W:
            continue
        o = res["tables"][f"LB1_W{W}"]
        y = cells[W]["lb1"][(cells[W]["lb1"].index >= LO) & (cells[W]["lb1"].index <= HI)].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = bidx[pick].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(cells[W]["lb1"], *H1)["calmar"] - mets(cells[BASE_W]["lb1"], *H1)["calmar"], 3)
        h2 = round(mets(cells[W]["lb1"], *H2)["calmar"] - mets(cells[BASE_W]["lb1"], *H2)["calmar"], 3)
        cond = {"dCalmar": round(o["calmar"] - base["calmar"], 3) >= 0.030,
                "dMDD": round(o["mdd"] - base["mdd"], 2) >= 2.0,
                "dCAGR": round(o["cagr"] - base["cagr"], 2) >= -0.50,
                "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        res["grid"][f"W{W}"] = {
            "dCalmar": round(o["calmar"] - base["calmar"], 3),
            "dMDD": round(o["mdd"] - base["mdd"], 2),
            "dCAGR": round(o["cagr"] - base["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "h1": h1, "h2": h2,
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "turnover_yr": round(float(cells[W]["turn"].loc[win].mean()) * 252.0, 2)}

    # 연도별 차, 회전, 에피소드
    yr = {}
    for W in CELLS:
        s = cells[W]["lb1"][cells[W]["lb1"].index >= LO]
        yr[f"W{W}"] = ((1.0 + s).groupby(s.index.year).prod() - 1.0) * 100.0
    ydf = pd.DataFrame(yr).round(1)
    res["diag"] = {"year_pct": {int(i): {c: float(ydf.loc[i, c]) for c in ydf.columns} for i in ydf.index},
                   "turnover_yr": {f"W{W}": round(float(cells[W]["turn"].loc[win].mean()) * 252.0, 2) for W in CELLS}}

    def win5(w0, w1, W):
        w = (cells[W]["lb1"].index >= pd.Timestamp(w0)) & (cells[W]["lb1"].index <= pd.Timestamp(w1))
        return round(float(((1 + cells[W]["lb1"][w]).prod() - 1) * 100), 2)

    res["diag"]["episodes"] = {
        k: {f"W{W}": win5(*v, W) for W in CELLS}
        for k, v in {"2015-08": ("2015-08-17", "2015-08-25"), "2020-02": ("2020-02-19", "2020-03-23"),
                     "2022": ("2022-01-01", "2022-12-31"), "2023Q1": ("2023-02-01", "2023-03-31")}.items()}
    res["diag"]["k_drift_over_time"] = {
        f"W{W}": {y: round(float(cells[W]["k"].loc[(cells[W]["k"].index >= f"{y}-01-01") &
                                                   (cells[W]["k"].index <= f"{y}-12-31")].mean()), 3)
                  for y in (2004, 2008, 2015, 2020, 2022, 2025, 2026)} for W in CELLS}

    # C0 1배 1988~
    res["tables"]["C0_1x"] = mets(rC0, C0LO)

    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = cells[BASE_W]["lb1"].index.intersection(ref.index)
    jc = rC0.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_W36_vs_q151base": float((cells[BASE_W]["lb1"].loc[j] - ref.loc[j, "LB1_base"]).abs().max()),
                       "maxdiff_C0_vs_q151base": float((rC0.loc[jc] - ref.loc[jc, "C0_base"]).abs().max()),
                       "q151_base_expected": "15.03/-25.61/0.587"}

    wB0 = pd.DataFrame({"SPX": 1.0}, index=S_w.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=S_w.index)
    res["bench"] = {"B0": mets(sim(rmat, wB0)), "B1": mets(sim(rmat, wB1))}
    res["verdict"] = {"primary_W60": res["grid"]["W60"]["pass"],
                      "secondary_W24": res["grid"]["W24"]["pass"],
                      "note": "W=60이 주 판정. 미달이면 추정 창 축을 닫는다."}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({f"LB1_W{W}": cells[W]["lb1"] for W in CELLS}
                       | {f"k_W{W}": cells[W]["k"] for W in CELLS} | {"C0_1x": rC0}, index=cal)
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps({k: res[k] for k in ("tables", "grid", "selftest", "verdict")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
