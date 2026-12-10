#!/usr/bin/env python3
"""q187 — G10 통화 5종 12개월 추세 롱숏 슬리브를 LB1에 얹으면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q187_fx_momentum_sleeve (커밋 37bb4f4).
엔진: q184 파이프라인 그대로(1.64배, MOC, 조달 T-bill+2.0%/yr, 엔진 회전 5bp, C0 0.4%/yr).
슬리브: f_i = 12개월 로그수익/(SD*√12), u = f/Σ|f|, g = min(0.10/vol36, 2), 다음 달 적용,
        s_t = Σ w_i Δlog FX_i - 5bp*Σ|Δw|.  책 r = book(mix + a*s, dd + a*|Δw|), a in {0.15, 0.30}.
창: 2004-01-02~2026-10-23 (FX 원자료 끝 2026-10-23).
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

LO, HI = "2004-01-02", "2026-10-23"
C0LO, ENGINE_END = "1988-01-04", "2026-11-30"
SELF_LO, SELF_HI, SELF_TARGET = "2004-01-02", "2026-11-30", (15.03, -25.61)
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-10-23")
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
BASE_H = (1, 3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 187
CELLS = (0.15, 0.30)
THR_DCAL, THR_DCAGR, THR_DMDD, ALPHA = 0.030, 0.30, -0.50, 0.10

FX_COST = 0.0005
SLV_VOL_TGT, SLV_VOL_CAP = 0.10, 2.0
FX = {"EUR": "dexuseu_fred_1d.csv", "JPY": "dexjpus_fred_1d.csv", "GBP": "dexusuk_fred_1d.csv",
      "CHF": "dexszus_fred_1d.csv", "CAD": "dexcaus_fred_1d.csv"}

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = ENGINE_END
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
    cal = cal[(cal >= pd.Timestamp(C0LO)) & (cal <= pd.Timestamp(ENGINE_END))]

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

    # ---------------- T 다리 ----------------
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
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                    - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
    sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)

    # ---------------- C0 ----------------
    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]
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

    def book(mix: pd.Series, dd: pd.Series, lev: float = LEV) -> pd.Series:
        mv, ddv, tbv = mix.to_numpy(float), dd.to_numpy(float), tb.to_numpy(float)
        r = lev * mv - (lev - 1.0) * (tbv + SPREAD / 252.0) - lev * ddv * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    rC_b, mix_b, dd_b, gross_b, wS_b, wB_b = assemble(wC_base)
    base = book(mix_b, dd_b)
    self_m = mets(base, SELF_LO, SELF_HI)
    self_ok = abs(self_m["cagr"] - SELF_TARGET[0]) <= 0.05 and abs(self_m["mdd"] - SELF_TARGET[1]) <= 0.05

    # ---------------- FX 슬리브 ----------------
    per = pd.PeriodIndex(cal, freq="M")
    fxlog = {}
    cover = {}
    for k, f in FX.items():
        df = pd.read_csv(A.RAW / f)
        s = pd.Series(pd.to_numeric(df[df.columns[1]], errors="coerce").to_numpy(float),
                      index=pd.to_datetime(df[df.columns[0]]))
        s = s.dropna().sort_index()
        cover[k] = [str(s.index[0].date()), str(s.index[-1].date())]
        fxlog[k] = np.log(s.reindex(cal).ffill())
    fxlog = pd.DataFrame(fxlog)
    fxm = fxlog.groupby(per).last()
    fxm.index = pd.PeriodIndex(fxm.index, freq="M")
    rm = fxm.diff()
    months = fxm.index.to_list()
    rows, real_m, prev_w = {}, [], None
    for j, m in enumerate(months):
        hist = fxlog.loc[fxlog.index <= m.end_time.normalize()]
        sd = hist.tail(252).diff().std() * np.sqrt(12.0)
        if j >= 12:
            r12 = fxm.loc[m] - fxm.loc[months[j - 12]]
            f = (r12 / sd.replace(0.0, np.nan)).fillna(0.0)
        else:
            f = pd.Series(0.0, index=list(FX))
        tot = float(f.abs().sum())
        u = (f / tot) if tot > 1e-12 else pd.Series(0.0, index=list(FX))
        if prev_w is not None and m in rm.index:
            real_m.append(float((prev_w * rm.loc[m]).sum()))
        vol36 = float(np.std(real_m[-36:], ddof=1) * np.sqrt(12.0)) if len(real_m) >= 36 else np.nan
        g = min(SLV_VOL_TGT / vol36, SLV_VOL_CAP) if np.isfinite(vol36) and vol36 > 1e-6 else 1.0
        w = g * u
        rows[m] = w
        prev_w = w
    Wm = pd.DataFrame(rows).T
    Wm.index = pd.PeriodIndex(Wm.index, freq="M")
    Wl = Wm.shift(1)
    wdf = pd.DataFrame({k: pd.Series(Wl[k].reindex(per).to_numpy(float), index=cal) for k in Wm.columns})
    rfx = fxlog.diff().fillna(0.0)
    s_gross = (wdf * rfx).sum(axis=1)
    s_turn = wdf.diff().abs().sum(axis=1).fillna(wdf.abs().sum(axis=1))
    slv = s_gross - FX_COST * s_turn

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    b = mets(base, LO, HI)
    win_idx = cal[win]
    slv_w = slv[win].to_numpy(float)
    base_w = base[win].to_numpy(float)
    slv_cagr = float((np.prod(1.0 + slv_w) ** (365.25 / (win_idx[-1] - win_idx[0]).days) - 1.0) * 100)
    slv_vol = float(np.std(slv_w, ddof=1) * np.sqrt(252) * 100)
    corr = float(np.corrcoef(base_w, slv_w)[0, 1])

    out = {
        "window": [LO, HI], "days": int(len(win_idx)), "n": len(CELLS), "lev": LEV,
        "thr_dcal": THR_DCAL, "thr_dcagr": THR_DCAGR, "thr_dmdd": THR_DMDD, "alpha": ALPHA,
        "seed": SEED, "block": BLOCK, "nboot": B_BOOT,
        "selftest": {"engine_2004_20261130": self_m, "target": list(SELF_TARGET), "ok": bool(self_ok),
                     "k_mean": round(float(k_d[win].mean()), 4),
                     "gross_mean": round(float(gross_b[win].mean()), 4),
                     "turnover_yr": round(float(dd_b[win].mean()) * 252.0, 2)},
        "fx_cover": cover,
        "sleeve": {"cagr_pct": round(slv_cagr, 4), "vol_pct": round(slv_vol, 4),
                   "corr_with_lb1": round(corr, 4),
                   "gross_mean": round(float(wdf[win].abs().sum(axis=1).mean()), 4),
                   "turnover_ann_pct": round(float(s_turn[win].sum()) / (len(win_idx) / 252.0) * 100, 1),
                   "cost_ann_pct": round(float((FX_COST * s_turn[win]).sum()) / (len(win_idx) / 252.0) * 100, 4),
                   "vol_target_pct": SLV_VOL_TGT * 100},
        "baseline": b,
        "cells": {},
    }
    for a in CELLS:
        r = book(mix_b + a * slv, dd_b + a * s_turn)
        m = mets(r, LO, HI)
        rw = r[win].to_numpy(float)
        h1 = (win_idx >= pd.Timestamp(H1[0])) & (win_idx <= pd.Timestamp(H1[1]))
        h2 = (win_idx >= pd.Timestamp(H2[0])) & (win_idx <= pd.Timestamp(H2[1]))
        m["dcal"] = round(m["calmar"] - b["calmar"], 4)
        m["dcagr"] = round(m["cagr"] - b["cagr"], 4)
        m["dmdd"] = round(m["mdd"] - b["mdd"], 4)
        rng = np.random.default_rng(SEED)
        n = len(rw)
        nb = int(np.ceil(n / BLOCK))
        fs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            st = rng.integers(0, n, nb)
            rowsx = np.concatenate([(s0 + np.arange(BLOCK)) % n for s0 in st])[:n]
            fs[i] = calmar_of(rw[rowsx]) - calmar_of(base_w[rowsx])
        m["p"] = round(float((fs <= 0).mean()), 4)
        m["h1"] = round(calmar_of(rw[h1]) - calmar_of(base_w[h1]), 4)
        m["h2"] = round(calmar_of(rw[h2]) - calmar_of(base_w[h2]), 4)
        m["pass"] = bool(m["dcal"] >= THR_DCAL and m["dcagr"] >= THR_DCAGR
                         and m["dmdd"] >= THR_DMDD and m["p"] <= ALPHA
                         and m["h1"] > 0 and m["h2"] > 0)
        out["cells"][f"a{a:.2f}"] = m
        if a == CELLS[-1]:
            out["year_diff_a030_pct"] = {
                int(y): round(float((np.prod(1.0 + rw[win_idx.year == y])
                                     - np.prod(1.0 + base_w[win_idx.year == y])) * 100), 2)
                for y in np.unique(win_idx.year)}
            seg = (win_idx >= pd.Timestamp(b["mdd_peak"])) & (win_idx <= pd.Timestamp(b["mdd_trough"]))
            out["baseline_dd_segment"] = {"peak": b["mdd_peak"], "trough": b["mdd_trough"],
                                          "sleeve_sum_pct": round(float(slv_w[seg].sum()) * 100, 2)}
    out["pass_any"] = any(v["pass"] for v in out["cells"].values())

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.DataFrame({"date": win_idx.strftime("%Y-%m-%d"), "LB1": base_w,
                  "LB1_a030": book(mix_b + CELLS[-1] * slv, dd_b + CELLS[-1] * s_turn)[win].to_numpy(float),
                  "sleeve": slv_w}).to_csv(HERE / "daily.csv", index=False)
    print(json.dumps(out, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
