#!/usr/bin/env python3
"""q160 — 이틀째 되는 급락에서 배율을 하루만 낮추면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q160_daily_loss_cap.
  f_t = LB1의 t일 순수익(브레이크 전). h_{t+1} = clip((f_t+u)/(u-l), 0.5, 1.0),
  (l,u) = (-3.5%,-2.0%) / (-4.5%,-3.0%). 적용 하루, 다음 날 1.0 복귀.
  회계: r = h*LEV*mix - (h*LEV-1)*(tb+2%/252) - h*LEV*dd*5bp - LEV*|dh|*gross*5bp.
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
B_BOOT, BLOCK, SEED = 2000, 252, 160
BASE_H = (1, 3, 12)
CELLS = (("A", -0.035, -0.020), ("B", -0.045, -0.030))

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

    # ---------------- T 다리 (q151/q159 판) ----------------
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
    rT_m = sim(rmat, wT_m)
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

    # ---------------- LB1 조립 ----------------
    wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    kk = k_d.to_numpy()
    W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                      + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                      + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
    dd = W.diff().abs().sum(axis=1).fillna(0.0)
    gross = W.abs().sum(axis=1)
    mix = (0.5 * rC_base + 0.5 * rT2).reindex(cal).fillna(0.0)

    tbv = tb.to_numpy(float)
    mixv, ddv, grv = mix.to_numpy(float), dd.to_numpy(float), gross.to_numpy(float)

    def book(h: np.ndarray) -> np.ndarray:
        lev = LEV * h
        cost_brk = LEV * np.abs(np.diff(h, prepend=h[0])) * grv * BPS / 1e4
        r = lev * mixv - (lev - 1.0) * (tbv + SPREAD / 252.0) - lev * ddv * BPS / 1e4 - cost_brk
        return np.where(1.0 + r > 0, r, -0.999)

    base = pd.Series(book(np.ones(n)), index=cal)

    def brake(l: float, u: float) -> np.ndarray:
        h = np.ones(n)
        r = np.zeros(n)
        prev_h = 1.0
        for t in range(n):
            ht = h[t]
            lev = LEV * ht
            r[t] = (lev * mixv[t] - (lev - 1.0) * (tbv[t] + SPREAD / 252.0)
                    - lev * ddv[t] * BPS / 1e4 - LEV * abs(ht - prev_h) * grv[t] * BPS / 1e4)
            if 1.0 + r[t] <= 0:
                r[t] = -0.999
            prev_h = ht
            if t + 1 < n:
                h[t + 1] = float(np.clip((r[t] + u) / (u - l), 0.5, 1.0))
        return r

    def placebo(hbar: float) -> pd.Series:
        return pd.Series(book(np.full(n, hbar)), index=cal)

    res: dict = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    b = mets(base)
    tab = {"LB1_base": b, "C0_base": mets(rC_base, C0LO)}

    rng = np.random.default_rng(SEED)
    x = base[(base.index >= LO) & (base.index <= HI)].to_numpy(float)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)

    def period_ret(ser: pd.Series, a: str, z: str) -> float:
        m = (ser.index >= pd.Timestamp(a)) & (ser.index <= pd.Timestamp(z))
        return round(float(((1.0 + ser[m]).prod() - 1.0) * 100.0), 2)

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0

    for name, l, u in CELLS:
        h = np.ones(n)
        ser = pd.Series(brake(l, u), index=cal)
        # h 경로를 다시 만들어 진단에 쓴다
        for t in range(n - 1):
            h[t + 1] = float(np.clip((ser.iloc[t] + u) / (u - l), 0.5, 1.0))
        o = mets(ser)
        tab[f"LB1_{name}"] = o
        y = ser[(ser.index >= LO) & (ser.index <= HI)].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
        h2 = round(mets(ser, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
        cond = {"dCalmar": round(o["calmar"] - b["calmar"], 3) >= 0.030,
                "dMDD": round(o["mdd"] - b["mdd"], 2) >= 2.0,
                "dCAGR": round(o["cagr"] - b["cagr"], 2) >= -0.50,
                "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        pl = mets(placebo(float(h[win].mean())))
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        fire = h[win] < 1.0 - 1e-12
        fires = pd.Series(fire, index=cal)
        nd = pd.Series(ser.to_numpy() * 0.0, index=cal)  # placeholder
        # 발동일 다음 날 수익(반등 놓침 진단): 기준 책의 그날 수익
        nxt = base.shift(-1)
        res["cells"][name] = {
            "l": l, "u": u,
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "h1": h1, "h2": h2,
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "fire_pct": round(float(fire.mean()) * 100.0, 2),
            "fire_days": int(fire.sum()),
            "h_mean": round(float(h[win].mean()), 4),
            "sum_abs_dh": round(float(np.abs(np.diff(h[win])).sum()), 1),
            "placebo_calmar": pl["calmar"], "placebo_cagr": pl["cagr"], "placebo_mdd": pl["mdd"],
            "vs_placebo": round(o["calmar"] - pl["calmar"], 3),
            "next_day_ret_pct": round(float(nxt[fires.index[fires]].dropna().mean()) * 100.0, 3),
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "w2020_03_pct": period_ret(ser, "2020-03-16", "2020-03-23"),
            "gfc_2008_09_2009_03_pct": period_ret(ser, "2008-09-01", "2009-03-31"),
            "slow_2021_11_2023_02_pct": period_ret(ser, "2021-11-25", "2023-02-24"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
    res["tables"] = tab
    res["cells"]["base"] = {
        "fire_pct": 0.0, "h_mean": 1.0,
        "w2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "w2020_03_pct": period_ret(base, "2020-03-16", "2020-03-23"),
        "gfc_2008_09_2009_03_pct": period_ret(base, "2008-09-01", "2009-03-31"),
        "slow_2021_11_2023_02_pct": period_ret(base, "2021-11-25", "2023-02-24"),
        "pct_day_below_-2": round(float((base[win] <= -0.02).mean()) * 100.0, 2),
        "pct_day_below_-3": round(float((base[win] <= -0.03).mean()) * 100.0, 2),
        "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
        "gross_mean": round(float(gross[win].mean()), 3)}
    res["diag"] = {"k_mean": round(float(k_d.loc[win].mean()), 3)}

    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_base_vs_q151": round(float((base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 10),
                       "maxdiff_C0_base_vs_q151": round(float((rC_base.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 10)}

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    res["verdict"] = {nm: res["cells"][nm]["pass"] for nm, _, _ in CELLS}
    res["verdict"]["pass"] = any(res["cells"][nm]["pass"] for nm, _, _ in CELLS)

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": base, "C0_base": rC_base, "rT2": rT2, "k": k_d,
                        "S": base_S, "B": base_B}, index=cal)
    for name, l, u in CELLS:
        out[f"LB1_{name}"] = pd.Series(brake(l, u), index=cal)
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
