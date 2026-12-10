#!/usr/bin/env python3
"""[사후 기록] q186 진단 — 배율과 총노출 상한을 함께 옮기면(증거금 여유 고정) 현행 1.64배·상한 1.65보다 CAGR이 +0.30%p 오르는가.

사전등록: projects/quant/prereg.md §q186_leverage_cap_frontier (커밋 cc629e2).
  q185 파이프라인 그대로. f = 0.5(wS+wB) + 0.5 k sum|wT|, s = min(1, c/f), k' = s k,
  책 = L(0.5 C0' + 0.5 k' T) - (L-1) 조달, 비용 L*dd*5bp.
  칸 A(L1.75, c1.70) B(L1.83, c1.65) C(L1.72, c1.76), 기준 현행 사양(L1.64, c1.65).
창: LB1 판정 2004-01-02~2026-11-30, C0 1배 보고 1988-01-04~2026-11-30. N=3."""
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

LO = "2004-01-02"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
GRID = [1.64, 1.72, 1.80, 1.86, 1.90, 1.96, 2.00, 2.05, 2.10, 2.15]
LEV = 1.64
VOL_TGT, VOL_CAP, SPREAD, BPS = 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 181
BASE_H = (1, 3, 12)
CELLS = (("A", 0.30), ("B", 0.60))
WIN_D = 63
SD_W = 756
G_FLOOR = 0.50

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
    cal = cal[(cal >= pd.Timestamp(C0LO)) & (cal <= pd.Timestamp(HI))]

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

    # ---------------- T 다리 (기준선 그대로) ----------------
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

    # ---------------- 복합 스트레스 게이트 ----------------
    ry_raw = S.price("dfii10_fred.csv", "dfii10")
    ry = ry_raw.reindex(cal).ffill()
    dxy = usd_px.copy()
    d_ry = ry.diff(WIN_D)
    d_lx = np.log(dxy).diff(WIN_D) * 100.0
    s1 = d_ry.rolling(SD_W, min_periods=252).std()
    s2 = d_lx.rolling(SD_W, min_periods=252).std()
    z1 = (d_ry / s1).replace([np.inf, -np.inf], np.nan)
    z2 = (d_lx / s2).replace([np.inf, -np.inf], np.nan)
    fa = 0.5 * (z1.clip(lower=0.0) + z2.clip(lower=0.0))
    f63 = fa.rename("f")

    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]
    Dc = wC_base.index
    fD = pd.Series(at(f63, Dc), index=Dc)

    rC_base = sim(rmat[["SPX", "BOND"]],
                  pd.DataFrame({"SPX": at(wC_base["SPX"], cal), "BOND": at(wC_base["B10"], cal)}, index=cal),
                  0.004)
    wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    kk = k_d.to_numpy()

    def assemble(wC_src: pd.DataFrame):
        wS = pd.Series(at(wC_src["SPX"], cal), index=cal).fillna(0.0)
        wB = pd.Series(at(wC_src["B10"], cal), index=cal).fillna(0.0)
        tgt = pd.DataFrame({"SPX": at(wC_src["SPX"], cal), "BOND": at(wC_src["B10"], cal)},
                           index=cal).reindex(wC_src.index)
        rC = sim(rmat[["SPX", "BOND"]], tgt, 0.004)
        W = pd.DataFrame({a: 0.5 * (wS.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (wB.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gross = W.abs().sum(axis=1)
        mix = (0.5 * rC + 0.5 * rT2).reindex(cal).fillna(0.0)
        return rC, mix, dd, gross, wS, wB

    def book(mix: pd.Series, dd: pd.Series, lev: float = 1.64) -> pd.Series:
        mv, ddv, tbv = mix.to_numpy(float), dd.to_numpy(float), tb.to_numpy(float)
        r = lev * mv - (lev - 1.0) * (tbv + SPREAD / 252.0) - lev * ddv * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    def gated(kappa: float) -> pd.Series:
        return (1.0 - kappa * fD.clip(lower=0.0)).clip(lower=G_FLOOR, upper=1.0).fillna(1.0)

    rC0b, mix0, dd0, gr0, wS0, wB0_ = assemble(wC_base)
    base = book(mix0, dd0, 1.64)
    res: dict = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    b = mets(base)
    res["tables"]["LB1_base"] = b
    res["tables"]["C0_base"] = mets(rC0b, C0LO)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    x_b = base[win].to_numpy(float)

    # 시가 갭 (q075 규약)
    GAP = pd.DataFrame(0.0, index=cal, columns=list(ASSETS_T))
    GF = {"SPX": "spy_yahoo_1d.csv", "BOND": "tlt_yahoo_1d.csv", "GOLD": "gld_yahoo_1d.csv",
          "COM": "spgsci_yahoo_1d.csv", "USD": "dxy_yahoo_1d.csv"}
    for a, fn in GF.items():
        df = pd.read_csv(A.RAW / fn, parse_dates=["date"]).set_index("date")
        for c in ("open", "high", "low", "close"):
            df[c] = pd.to_numeric(df[c], errors="coerce")
        df = df.dropna(subset=["open", "close"])
        same = (df["high"] == df["low"]) & (df["low"] == df["close"])
        if bool(same.mean() > 0.5):
            print("gapfx", a, "합성 OHLC -> 0", flush=True)
            continue
        gp = (df["open"] / df["close"].shift(1) - 1.0).dropna()
        GAP[a] = gp.reindex(cal).fillna(0.0)

    def wmat(wS, wB) -> pd.DataFrame:
        return pd.DataFrame({a: 0.5 * (wS.to_numpy() if a == "SPX" else 0.0)
                             + 0.5 * (wB.to_numpy() if a == "BOND" else 0.0)
                             + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)

    def margin_path(W: pd.DataFrame, lev: float) -> dict:
        Ws = W[win]
        gs = GAP[list(Ws.columns)].reindex(Ws.index).fillna(0.0)
        gr = Ws.abs().sum(axis=1)
        gaps = ((Ws * gs).sum(axis=1) / gr.replace(0.0, np.nan)).fillna(0.0)
        E, P, Dd, cur = 1.0, None, None, None
        ratios = []
        for ts, gv, gg in zip(gaps.index, gr.to_numpy(), gaps.to_numpy()):
            m = pd.Period(ts, freq="M")
            if m != cur:
                cur = m
                P = lev * gv * E
                Dd = P - E
            P *= (1.0 + gg)
            E = P - Dd
            ratios.append(E / P)
            Dd *= (1.0 + SPREAD / 252.0)
        ratios = np.array(ratios)
        i = int(ratios.argmin())
        return {"min_pct": round(float(ratios.min()) * 100.0, 2), "min_date": str(gaps.index[i].date()),
                "days_below_30": int((ratios < 0.30).sum()), "days_below_25": int((ratios < 0.25).sum()),
                "gross_mean": round(float(gr.mean()), 3), "nominal_mean": round(float(lev * gr.mean()), 3),
                "worst_gap_pct": round(float(gaps.min()) * 100.0, 2), "worst_gap_date": str(gaps.idxmin().date())}


    W0 = wmat(wS0, wB0_)
    gr0v = W0.abs().sum(axis=1)
    res["base_plain"] = {**b, "margin": margin_path(W0, 1.64)}

    def capped(C: float):
        wS = pd.Series(at(wC_base["SPX"], cal), index=cal).fillna(0.0)
        wB = pd.Series(at(wC_base["B10"], cal), index=cal).fillna(0.0)
        gT = pd.Series(sum(wT_cal[a].abs() for a in ASSETS_T), index=cal)
        lim = (2.0 * C - (wS + wB)).clip(lower=0.0) / gT.replace(0.0, np.nan)
        kk2 = np.minimum(k_d, lim.fillna(np.inf)).fillna(k_d)
        rT2b = tb + kk2 * (rT_m.reindex(cal).fillna(0.0) - tb)
        tgt = pd.DataFrame({"SPX": at(wC_base["SPX"], cal), "BOND": at(wC_base["B10"], cal)},
                           index=cal).reindex(wC_base.index)
        rC = sim(rmat[["SPX", "BOND"]], tgt, 0.004)
        W = pd.DataFrame({a: 0.5 * (wS.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (wB.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk2.to_numpy() * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gross = W.abs().sum(axis=1)
        mix = (0.5 * rC + 0.5 * rT2b).reindex(cal).fillna(0.0)
        return W, dd, gross, mix, kk2

    def margin_path(W: pd.DataFrame, lev: float) -> dict:
        Ws = W[win]
        gs = GAP[list(Ws.columns)].reindex(Ws.index).fillna(0.0)
        gr = Ws.abs().sum(axis=1)
        gaps = ((Ws * gs).sum(axis=1) / gr.replace(0.0, np.nan)).fillna(0.0)
        E, P, Dd, cur, ratios = 1.0, None, None, None, []
        for ts, gv, gg in zip(gaps.index, gr.to_numpy(), gaps.to_numpy()):
            m = pd.Period(ts, freq="M")
            if m != cur:
                cur = m
                P = lev * gv * E
                Dd = P - E
            P *= (1.0 + gg)
            E = P - Dd
            ratios.append(E / P)
            Dd *= (1.0 + SPREAD / 252.0)
        r = np.array(ratios)
        return {"min_pct": round(float(r.min()) * 100.0, 2), "min_date": str(gaps.index[int(r.argmin())].date()),
                "days_below_30": int((r < 0.30).sum()), "days_below_32": int((r < 0.32).sum()),
                "median_pct": round(float(np.median(r)) * 100.0, 2),
                "days_cushion_lt_worst_gap": int(((r - 0.30) < 0.0305).sum()),
                "days_cushion_lt_1pct": int(((r - 0.30) < 0.01).sum()),
                "nominal_mean": round(float(lev * gr.mean()), 3)}

    def boot(y: np.ndarray, xb: np.ndarray) -> float:
        rng = np.random.default_rng(SEED)
        nb = len(xb) // BLOCK
        ix = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i_ in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = ix[pick].ravel()
            diffs[i_] = calmar_of(y[sel]) - calmar_of(xb[sel])
        return float((diffs <= 0).mean())

    SPECS = {"base": (1.64, 1.65), "D": (1.75, 1.54), "E": (1.83, 1.48), "F": (1.90, 1.42)}
    fits = {}
    for nm, (L, C) in SPECS.items():
        W, dd, gross, mix, kk2 = capped(C)
        fits[nm] = (W, dd, gross, mix, kk2, book(mix, dd, L))
    Wb, ddb, grb, mixb, kb, ser_b = fits["base"]
    ob = mets(ser_b)
    res["spec"] = {**ob, "margin": margin_path(Wb, 1.64),
                   "k_mean": round(float(kb[win].mean()), 3),
                   "turnover_yr": round(float(ddb[win].mean()) * 252.0, 2),
                   "gross_mean": round(float(grb[win].mean()), 3),
                   "bind_days": int((grb[win] > 1.65 + 0.001).sum())}
    x_b2 = ser_b[win].to_numpy(float)
    res["cells"] = {}
    curves = {}
    for nm, (L, C) in SPECS.items():
        if nm == "base":
            continue
        W, dd, gross, mix, kk2, ser = fits[nm]
        o = mets(ser)
        mr = margin_path(W, L)
        pv = boot(ser[win].to_numpy(float), x_b2)
        dh1 = round(mets(ser, *H1)["cagr"] - mets(ser_b, *H1)["cagr"], 2)
        dh2 = round(mets(ser, *H2)["cagr"] - mets(ser_b, *H2)["cagr"], 2)
        cond = {"margin_33": bool(mr["min_pct"] >= 33.05), "no_days_below": bool(mr["days_below_30"] == 0),
                "dcagr": bool(o["cagr"] - ob["cagr"] >= 0.30), "dmdd": bool(o["mdd"] - ob["mdd"] >= -2.00),
                "dcalmar_p": bool(o["calmar"] - ob["calmar"] >= 0.020 and pv <= 0.10),
                "halves": bool(dh1 >= 0.0 and dh2 >= 0.0)}
        res["cells"][nm] = {**o, "L": L, "C": C, "margin": mr,
                            "k_mean": round(float(kk2[win].mean()), 3),
                            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
                            "gross_mean": round(float(gross[win].mean()), 3),
                            "bind_days": int((gross[win] > C + 0.001).sum()),
                            "bind_days_k": int((kk2[win] < (k_d[win] - 1e-9)).sum()),
                            "dCAGR": round(o["cagr"] - ob["cagr"], 2), "dMDD": round(o["mdd"] - ob["mdd"], 2),
                            "dCalmar": round(o["calmar"] - ob["calmar"], 3), "p": pv,
                            "half1_dcagr": dh1, "half2_dcagr": dh2, "cond": cond, "pass": all(cond.values())}
        curves[nm] = ser
    res["verdict"] = bool(any(v["pass"] for v in res["cells"].values()))
    res["passed_cells"] = [k for k, v in res["cells"].items() if v["pass"]]
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = base.index.intersection(ref.index)
    q185 = json.loads((REPO / "projects/quant/experiments/_harness/q185_gross_cap_gap/result.json").read_text())
    s65 = q185["scan_diag"]["1.65"]
    res["selftest"] = {
        "maxdiff_LB1_base_vs_q151": round(float((base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
        "q185_scan_165": {"cagr": s65["cagr"], "mdd": s65["mdd"], "min_pct": s65["min_pct"],
                          "days_cushion": s65["days_cushion_lt_worst_gap"]},
        "ours_165": {"cagr": ob["cagr"], "mdd": ob["mdd"], "min_pct": res["spec"]["margin"]["min_pct"],
                     "days_cushion": res["spec"]["margin"]["days_cushion_lt_worst_gap"]},
        "k_mean": round(float(k_d[win].mean()), 3),
        "turnover_yr": round(float(dd0[win].mean()) * 252.0, 2),
        "gross_mean_base": round(float(gr0v[win].mean()), 3)}
    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC_base.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC_base.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}
    res["tables"]["C0_base"] = mets(rC0b, C0LO)
    (HERE / "result_diag.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_plain": base, "LB1_spec_L164_c165": ser_b}, index=cal)
    for nm, ser in curves.items():
        out[f"LB1_{nm}"] = ser
    out.index.name = "date"
    out.to_csv(HERE / "daily_diag.csv", float_format="%.8f")
    print(json.dumps({k: res[k] for k in ("spec", "cells", "selftest", "bench", "verdict", "passed_cells")},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
