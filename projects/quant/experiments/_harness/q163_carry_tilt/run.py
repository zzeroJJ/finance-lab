#!/usr/bin/env python3
"""q163 — T 다리 자산 가중에 캐리(보유수익) 신호를 곱하면 LB1의 CAGR이 오르는가.

사전등록: projects/quant/prereg.md §q163_carry_tilt.
  m_a = 1 + gamma*c_a,  c_a = clip(z_a/2,-1,1), z = 60개월 롤링(최소 36)
  캐리: SPX = 100/CAPE - ry, BOND = y10 - tb3, GOLD = -ry, COM/USD = 0
        ry = y10_t - cpi_yoy_{t-1}
  w_a = s_a * (1/sigma12_a) * m_a  ->  횡단면 합 1 정규화. k·1.64·MOC 5bp·조달 2.0% 동결.
창: LB1 2004-01-02~2026-11-30, C0 1배 1988-01-04~2026-11-30. N=2 (gamma 0.5, 1.0).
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
GAMMAS = (("g05", 0.5), ("g10", 1.0))
PRIMARY = "g10"
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
BASE_H = (1, 3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 163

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


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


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
    g_all = pd.concat([lb[lb.index < J] * fsc, A.gold]).sort_index()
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

    ss = sign_score(Dm, BASE_H)

    # ---------------- 캐리 (월별, 결정일 시점 값만) ----------------
    per = pd.PeriodIndex(Dm, freq="M")

    def to_per(s: pd.Series) -> pd.Series:
        x = s.astype(float).copy()
        x.index = pd.PeriodIndex(x.index, freq="M")
        return x[~x.index.duplicated(keep="last")].sort_index()

    y10 = to_per(A.y10m)
    cpi = to_per(A.cpi)
    cape = to_per(A.cape)
    tb3 = to_per(A.tb_m) * 100.0  # 3개월물 월평균(원자료 단위 %)
    yoy = (cpi / cpi.shift(12) - 1.0) * 100.0
    ry = (y10 - yoy.shift(1))
    carry = pd.DataFrame({
        "SPX": 100.0 / cape - ry,
        "BOND": y10 - tb3,
        "GOLD": -ry,
        "COM": 0.0,
        "USD": 0.0,
    }).reindex(per)
    zc = (carry - carry.rolling(60, min_periods=36).mean()) / carry.rolling(60, min_periods=36).std()
    csig = (zc / 2.0).clip(-1.0, 1.0).fillna(0.0)
    csig_raw = csig.copy()
    csig_raw.index = Dm
    csig.loc[:, ["COM", "USD"]] = 0.0
    carry.index = Dm
    csig.index = Dm

    def weights(gamma: float, cmat: pd.DataFrame) -> pd.DataFrame:
        mult = inv_m * (1.0 + gamma * cmat)
        w = ss * mult.div(mult.sum(axis=1), axis=0)
        return w.fillna(0.0)

    def leg_returns(wT_m: pd.DataFrame):
        rT_m = sim(rmat, wT_m)
        segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
        keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
        sg = pd.Series(segn, index=cal).reindex(keepd)
        per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
        tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                        - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
        sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
        k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
        rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
        return rT_m, rT2, k_d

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

    tbv = tb.to_numpy(float)

    def assemble(wT_m: pd.DataFrame):
        rT_m, rT2, k_d = leg_returns(wT_m)
        wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gross = W.abs().sum(axis=1)
        mix = (0.5 * rC_base + 0.5 * rT2).reindex(cal).fillna(0.0)
        mixv, ddv, grv = mix.to_numpy(float), dd.to_numpy(float), gross.to_numpy(float)
        lev = LEV
        r = lev * mixv - (lev - 1.0) * (tbv + SPREAD / 252.0) - lev * ddv * BPS / 1e4
        r = np.where(1.0 + r > 0, r, -0.999)
        return pd.Series(r, index=cal), wT_m, k_d, dd, gross

    w0 = weights(0.0, csig)
    base, wT0, k0, dd0, gr0 = assemble(w0)

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    mwin = (Dm >= pd.Timestamp(LO)) & (Dm <= pd.Timestamp(HI))
    b = mets(base)
    x = base[win].to_numpy(float)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)

    def period_ret(ser: pd.Series, a: str, z: str) -> float:
        m = (ser.index >= pd.Timestamp(a)) & (ser.index <= pd.Timestamp(z))
        return round(float(((1.0 + ser[m]).prod() - 1.0) * 100.0), 2)

    # 캐리 위약(같은 분포, 시계열 순서만 뒤섞음) — 등급 밖
    rng2 = np.random.default_rng(SEED + 7)
    csig_sh = csig_raw.copy()
    for c in ("SPX", "BOND", "GOLD"):
        v = csig_sh[c].to_numpy(float)
        csig_sh[c] = pd.Series(rng2.permutation(v), index=csig_sh.index)
    csig_sh = csig_sh.fillna(0.0)
    csig_sh.loc[:, ["COM", "USD"]] = 0.0

    res = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    tab = {"LB1_base": b, "C0_base": mets(rC_base, C0LO)}
    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0

    for name, g in GAMMAS:
        wT = weights(g, csig)
        ser, wTm, k_d, dd, gross = assemble(wT)
        o = mets(ser)
        tab[f"LB1_{name}"] = o
        y = ser[win].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cagr_of(y[sel]) - cagr_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["cagr"] - mets(base, *H1)["cagr"], 2)
        h2 = round(mets(ser, *H2)["cagr"] - mets(base, *H2)["cagr"], 2)
        cond = {"dCAGR": round(o["cagr"] - b["cagr"], 2) >= 0.50,
                "dCalmar": round(o["calmar"] - b["calmar"], 3) >= 0.020,
                "dMDD": round(o["mdd"] - b["mdd"], 2) >= -0.50,
                "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        m_under = wT / ss.replace(0.0, np.nan)
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        res["cells"][name] = {
            "gamma": g,
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "h1_dCAGR": h1, "h2_dCAGR": h2,
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "m_mult_mean": {a: round(float((1.0 + g * csig[a]).loc[mwin].mean()), 3) for a in ASSETS_T},
            "m_mult_sd": {a: round(float((1.0 + g * csig[a]).loc[mwin].std()), 3) for a in ASSETS_T},
            "carry_mean": {a: round(float(carry[a].loc[mwin].mean()), 3) for a in ASSETS_T},
            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
            "turnover_base_yr": round(float(dd0[win].mean()) * 252.0, 2),
            "gross_mean": round(float(gross[win].mean()), 3),
            "k_mean": round(float(k_d.loc[win].mean()), 3),
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "slow_2021_11_2023_02_pct": period_ret(ser, "2021-11-25", "2023-02-24"),
            "gfc_2008_09_2009_03_pct": period_ret(ser, "2008-09-01", "2009-03-31"),
            "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }

    # 위약: 캐리 z를 시계열로 섞은 판 (등급 밖)
    wP = weights(1.0, csig_sh)
    serP, _, _, _, _ = assemble(wP)
    res["placebo_shuffle_g10"] = {**mets(serP),
                                  "dCAGR": round(mets(serP)["cagr"] - b["cagr"], 2),
                                  "dCalmar": round(mets(serP)["calmar"] - b["calmar"], 3)}

    res["cells"]["base"] = {
        "turnover_yr": round(float(dd0[win].mean()) * 252.0, 2),
        "gross_mean": round(float(gr0[win].mean()), 3),
        "k_mean": round(float(k0.loc[win].mean()), 3),
        "w2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "slow_2021_11_2023_02_pct": period_ret(base, "2021-11-25", "2023-02-24"),
        "gfc_2008_09_2009_03_pct": period_ret(base, "2008-09-01", "2009-03-31"),
        "y2022_pct": period_ret(base, "2022-01-01", "2022-12-31")}
    res["diag"] = {"gammas": [g for _, g in GAMMAS], "primary": PRIMARY,
                   "carry_cover": {"SPX": "100/CAPE - ry", "BOND": "y10 - tb3",
                                   "GOLD": "-ry", "COM": "1 (자료 없음)", "USD": "1 (자료 없음)"},
                   "csig_mean": {a: round(float(csig[a].loc[mwin].mean()), 3) for a in ASSETS_T},
                   "csig_nonzero_pct": {a: round(float((csig[a].loc[mwin].abs() > 1e-12).mean()) * 100.0, 1)
                                        for a in ASSETS_T}}

    # 자기검정: gamma=0 판이 q151 현행과 같아야 한다
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_base_vs_q151": round(float((base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
                       "maxdiff_C0_base_vs_q151": round(float((rC_base.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 12)}

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)),
                    "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}
    res["tables"] = tab
    res["verdict"] = {nm: res["cells"][nm]["pass"] for nm, _ in GAMMAS}
    res["verdict"]["pass"] = any(res["verdict"][nm] for nm, _ in GAMMAS)

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": base, "C0_base": rC_base}, index=cal)
    for nm, g in GAMMAS:
        out[f"LB1_{nm}"] = assemble(weights(g, csig))[0]
    out["LB1_placebo"] = serP
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
