#!/usr/bin/env python3
"""q159 — C0가 주식을 비운 몫을 10년채 대신 T 다리(1배)에 맡기면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q159_riskoff_destination.
  방어 이양 비율 d ∈ {1.0, 0.5}. C0 채권 목표 b_t 에 대해 채권 = (1-d)·b_t, T 다리 1배 = d·b_t.
  주식 목표 S_t 는 그대로. T 다리 위임은 k를 곱하지 않은 rT_m(1배)이다.
  나머지 동결: 추세·EY·F1·B1 재진입·F2, T 다리 5자산 {1,3,12}월·역변동, k=clip(0.08/σ36,0,3),
  혼합 0.5/0.5, 배율 1.64, MOC, 5bp, 조달 T-bill+2.0%.
창: LB1 판정 2004-01-02~2026-11-30, C0 1배 보고 1988-01-04~2026-11-30. N=2.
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
RAMP = 0.04
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 159
BASE_H = (1, 3, 12)
CELLS = (("d100", 1.0), ("d050", 0.5))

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
    mdd_trough = dd.idxmin()
    mdd_peak = eq.loc[:mdd_trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(mdd_peak.date()), "mdd_trough": str(mdd_trough.date())}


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
    tb_px = (1.0 + tb).cumprod()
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
        """tgt 행 날짜의 종가에 목표로 체결, 그 사이는 보유 드리프트."""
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

    # ---------------- T 다리 (q151/q158 판, 먼저 만든다) ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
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
                fin = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        return (ff / cc.replace(0, np.nan)).fillna(0.0)

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)
    rT_m = sim(rmat, wT_m)                      # T 다리 1배 (위임 목적지)
    segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
    keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
    sg = pd.Series(segn, index=cal).reindex(keepd)
    per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                    index=idxs)
    sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)

    # ---------------- C0 월간 목표 ----------------
    mview, _ = A.monthly_view(0)
    c0t = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
    tgt_base = pd.DataFrame({"SPX": base_S.to_numpy(), "BOND": base_B.to_numpy()}, index=cal).reindex(wC.index)

    rC_base = sim(rmat[["SPX", "BOND"]], tgt_base, 0.004)
    rC_cells: dict[str, pd.Series] = {}
    dest_w: dict[str, pd.Series] = {}
    for name, d in CELLS:
        tgt = pd.DataFrame({"SPX": base_S.to_numpy(),
                            "BOND": (1.0 - d) * base_B.to_numpy(),
                            "TREND": d * base_B.to_numpy()}, index=cal).reindex(wC.index)
        # 위임 몫이 바뀌는 날(월말)에만 체결. 기존 C0 규약과 같은 종가 체결.
        chg = tgt.diff().abs().sum(axis=1).fillna(0.0) > 1e-12
        tgt = tgt[(chg) | tgt.index.isin(wC.index)]
        assets = pd.DataFrame({"SPX": r_spx.to_numpy(), "BOND": r_b10.to_numpy(),
                               "TREND": rT_m.reindex(cal).fillna(0.0).to_numpy()}, index=cal)
        rC_cells[name] = sim(assets, tgt, 0.004)
        dest_w[name] = d * base_B          # C0 슬리브 안의 위임 비중(0~1)

    # ---------------- LB1 조립 ----------------
    wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)

    def lb1(rC: pd.Series, d: float) -> tuple[pd.Series, pd.Series, pd.DataFrame, pd.Series]:
        tw = 0.5 * d * base_B                      # 책 수준 1배 위임 몫
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * ((1.0 - d) * base_B.to_numpy() if a == "BOND" else 0.0)
                          + (tw.to_numpy() + 0.5 * kk) * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC + 0.5 * rT2
        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * dd.to_numpy(float) * BPS / 1e4)
        gross = W.abs().sum(axis=1)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), dd, W, gross

    lb1_base, to_base, Wb, gross_base = lb1(rC_base, 0.0)
    res: dict = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    tab = {"LB1_base": mets(lb1_base), "C0_base": mets(rC_base, C0LO)}
    rng = np.random.default_rng(SEED)
    x = lb1_base[(lb1_base.index >= LO) & (lb1_base.index <= HI)].to_numpy(float)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    b = tab["LB1_base"]

    def period_ret(ser: pd.Series, a: str, z: str) -> float:
        m = (ser.index >= pd.Timestamp(a)) & (ser.index <= pd.Timestamp(z))
        return round(float(((1.0 + ser[m]).prod() - 1.0) * 100.0), 2)

    yr_b = (1.0 + lb1_base[lb1_base.index >= LO]).groupby(lb1_base[lb1_base.index >= LO].index.year).prod() - 1.0

    for name, d in CELLS:
        ser, tov, Wc, gross = lb1(rC_cells[name], d)
        o = mets(ser)
        tab[f"LB1_{name}"] = o
        tab[f"C0_{name}"] = mets(rC_cells[name], C0LO)
        y = ser[(ser.index >= LO) & (ser.index <= HI)].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["calmar"] - mets(lb1_base, *H1)["calmar"], 3)
        h2 = round(mets(ser, *H2)["calmar"] - mets(lb1_base, *H2)["calmar"], 3)
        cond = {"dCalmar": round(o["calmar"] - b["calmar"], 3) >= 0.030,
                "dMDD": round(o["mdd"] - b["mdd"], 2) >= 2.0,
                "dCAGR": round(o["cagr"] - b["cagr"], 2) >= -0.50,
                "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        yr_o = (1.0 + ser[ser.index >= LO]).groupby(ser[ser.index >= LO].index.year).prod() - 1.0
        res["cells"][name] = {
            "d": d,
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "h1": h1, "h2": h2,
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "turnover_yr": round(float(tov[tov.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
            "gross_mean": round(float(gross[gross.index >= pd.Timestamp(LO)].mean()), 3),
            "gross_max": round(float(gross[gross.index >= pd.Timestamp(LO)].max()), 3),
            "deleg_mean": round(float((0.5 * dest_w[name])[dest_w[name].index >= pd.Timestamp(LO)].mean()), 3),
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "slow_2021_11_2023_02_pct": period_ret(ser, "2021-11-25", "2023-02-24"),
            "gfc_2008_09_2009_03_pct": period_ret(ser, "2008-09-01", "2009-03-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
    res["tables"] = tab
    res["cells"]["base"] = {
        "turnover_yr": round(float(to_base[to_base.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
        "gross_mean": round(float(gross_base[gross_base.index >= pd.Timestamp(LO)].mean()), 3),
        "gross_max": round(float(gross_base[gross_base.index >= pd.Timestamp(LO)].max()), 3),
        "w2015_08_pct": period_ret(lb1_base, "2015-08-19", "2015-08-25"),
        "slow_2021_11_2023_02_pct": period_ret(lb1_base, "2021-11-25", "2023-02-24"),
        "gfc_2008_09_2009_03_pct": period_ret(lb1_base, "2008-09-01", "2009-03-31")}

    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    res["diag"] = {"k_mean": round(float(k_d.loc[win].mean()), 3),
                   "deleg_share_of_book_mean": {
                       nm: round(float((0.5 * dest_w[nm]).loc[win].mean()), 3) for nm, d in CELLS},
                   "deleg_active_days_pct": {
                       nm: round(float(((0.5 * dest_w[nm]).loc[win] > 1e-9).mean()) * 100.0, 1) for nm, d in CELLS}}

    # 자기검정: 기준선이 q151 하네스와 같아야 한다
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb1_base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_base_vs_q151": round(float((lb1_base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 10),
                       "maxdiff_C0_base_vs_q151": round(float((rC_base.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 10)}

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    res["verdict"] = {nm: res["cells"][nm]["pass"] for nm, d in CELLS}
    res["verdict"]["pass"] = any(res["cells"][nm]["pass"] for nm, d in CELLS)

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": lb1_base, "C0_base": rC_base, "rT2": rT2, "k": k_d,
                        "S": base_S, "B": base_B}, index=cal)
    for name, d in CELLS:
        out[f"LB1_{name}"] = lb1(rC_cells[name], d)[0]
        out[f"C0_{name}"] = rC_cells[name]
        out[f"dest_{name}"] = 0.5 * dest_w[name]
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
