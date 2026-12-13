#!/usr/bin/env python3
"""q196 — 조달 스프레드를 총차입 전액에 물리면 2배 상한 사양에서 LB1의 우위가 남는가.

사전등록: projects/quant/prereg.md §q196_borrow_cost_full (6a7ecdc).
  f_t = max(L*sum|W| - 1, 0)          [당일 순차입 배수, NAV=1]
  비용_t = c*f_t/252, 문턱 f>0, 오프셋 없음
  대조: 현행 규약(스프레드를 L-1에만) 같은 배율
  칸: A c=2.0%(주), B c=1.0%
  판정: A에서 dCalmar(LB1-C0 1배) > 0, 부트스트랩 p<=0.05, CAGR(LB1) > CAGR(B1)
창 2004-01-02~2026-11-30, MOC, 회전 5bp, C0 다리 차입 0.4%, L=0.903. N=2.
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
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 0.903
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
LS = tuple(np.round(np.arange(0.80, 1.6001, 0.05), 2))
CELLS = (("A", 0.02), ("B", 0.01))
B_BOOT, BLOCK, SEED = 2000, 252, 196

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
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
            "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]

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

    def weights(ss: pd.DataFrame) -> pd.DataFrame:
        w = ss * inv_m.div(inv_m.sum(axis=1), axis=0)
        return w.fillna(0.0)

    # ---------------- C0 다리 ----------------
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

    # ---------------- T 다리 (기준 사양) ----------------
    wt = weights(sign_score(Dm, HS_BASE))
    leg = sim(rmat, wt)
    segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
    keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
    sg = pd.Series(segn, index=cal).reindex(keepd)
    per_r = (1.0 + leg.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                    - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
    sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
    rT0 = tb + k_d * (leg.reindex(cal).fillna(0.0) - tb)
    wT_cal = pd.DataFrame({a: at(wt[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)

    def build(m: float, L: float, spread: float = SPREAD, mode: str = "old") -> tuple[pd.Series, pd.Series, pd.Series]:
        kk = (m * k_d).to_numpy(float)
        rT = tb + m * (rT0 - tb)
        W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gr = W.abs().sum(axis=1)
        mix = (0.5 * rC_base + 0.5 * rT).reindex(cal).fillna(0.0)
        if mode == "old":
            bor = np.full(len(cal), L - 1.0)
        elif mode == "full":
            bor = np.maximum(L * gr.to_numpy(float) - 1.0, 0.0)
        else:
            raise ValueError(mode)
        r = (L * mix.to_numpy(float) - (L - 1.0) * tbv
             - bor * spread / 252.0 - L * dd.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal), dd, gr


    # ---------------- 기준선 ----------------
    base, dd0, gr0 = build(1.0, LEV, SPREAD, "old")      # 현행 규약 = 대조
    b = mets(base)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    res = {"window": [LO, HI], "days": int(win.sum()), "n": len(CELLS), "cells": {}, "diag": {},
           "lev": LEV, "ths": {"dCalmar": 0.0, "p": 0.05}}
    res["diag"]["LB1_base"] = b
    res["diag"]["k_base_mean"] = round(float(k_d[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd0[win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(gr0[win].mean() * LEV), 3)
    res["diag"]["C0_base"] = mets(rC_base, C0LO)
    res["diag"]["C0_1x_win"] = mets(rC_base)
    f_borrow = np.maximum(LEV * gr0.to_numpy(float) - 1.0, 0.0)
    res["diag"]["f_mean"] = round(float(f_borrow[np.asarray(win)].mean()), 4)
    res["diag"]["f_max"] = round(float(f_borrow[np.asarray(win)].max()), 4)
    res["diag"]["f_lt0_pct"] = round(float((f_borrow[np.asarray(win)] <= 0.0).mean()) * 100.0, 2)

    def period_ret(s: pd.Series, a: str, z: str) -> float:
        q = (s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(z))
        return round(float(((1.0 + s[q]).prod() - 1.0) * 100.0), 2)

    def calmar_of(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        dd = e / np.maximum.accumulate(e) - 1.0
        c = float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0
        return c / abs(float(dd.min()) * 100.0)

    r1_ = r_spx.reindex(cal).fillna(0.0).to_numpy(float)
    rb_ = r_b10.reindex(cal).fillna(0.0).to_numpy(float)
    b1 = np.zeros(len(cal))
    a1, a2 = 0.6, 0.4
    for t in range(len(cal)):
        b1[t] = a1 * r1_[t] + a2 * rb_[t]
        a1 = a1 * (1.0 + r1_[t]) / (1.0 + b1[t])
        a2 = a2 * (1.0 + rb_[t]) / (1.0 + b1[t])
        if cal[t].month != cal[min(t + 1, len(cal) - 1)].month:
            a1, a2 = 0.6, 0.4
    res["baselines"] = {"B0": mets(r_spx), "B1": mets(pd.Series(b1, index=cal))}

    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0
    xb = base[win].to_numpy(float)
    nb = len(xb) // BLOCK
    idxb = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)
    picks = [rng.integers(0, nb, nb) for _ in range(B_BOOT)]

    daily = {"date": cal, "base": base.to_numpy()}
    c0w = rC_base[win].to_numpy(float)

    for nm, cc in CELLS:
        ser, dd, gr = build(1.0, LEV, cc, "full")
        o = mets(ser)
        res["tables" if False else "cells"][nm] = o
        y = ser[win].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i, pk in enumerate(picks):
            sel = idxb[pk].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(c0w[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["calmar"] - mets(rC_base, *H1)["calmar"], 3)
        h2 = round(mets(ser, *H2)["calmar"] - mets(rC_base, *H2)["calmar"], 3)
        dC_vs_c0 = round(o["calmar"] - res["diag"]["C0_1x_win"]["calmar"], 3)
        dC = round(o["calmar"] - b["calmar"], 3)
        dM = round(o["mdd"] - b["mdd"], 2)
        dG = round(o["cagr"] - b["cagr"], 2)
        cond = {"dCalmar_vs_C0": dC_vs_c0 > 0.0, "p_vs_C0": pv <= 0.05,
                "cagr_vs_B1": o["cagr"] > res["baselines"]["B1"]["cagr"]}
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        res["cells"][nm] = {
            "c": cc, "cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
            "n": o["n"], "start": o["start"], "end": o["end"],
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "dCalmar_vs_base": dC, "dMDD_vs_base": dM, "dCAGR_vs_base": dG,
            "dCalmar_vs_C0": dC_vs_c0, "p_vs_C0": pv,
            "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "mde": round(float(2.8 * np.std(diffs)), 3),
            "h1_vs_C0": h1, "h2_vs_C0": h2,
            "cagr_minus_B1": round(o["cagr"] - res["baselines"]["B1"]["cagr"], 2),
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": bool(all(cond.values())),
            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
            "gross_mean": round(float(gr[win].mean() * LEV), 3),
            "cost_pp": round(float((np.maximum(LEV * gr.to_numpy(float) - 1.0, 0.0) * cc / 252.0)[np.asarray(win)].mean() * 252.0 * 100.0), 2),
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "y2008_pct": period_ret(ser, "2008-01-01", "2008-12-31"),
            "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
        daily[f"LB1_{nm}"] = ser.to_numpy()

    # 진단(등급 밖): 조달 0 항등, 1.95배에서 수정 전후, 2배 상한 안 L 사다리
    res["diag"]["spread0"] = {}
    for mode, sp in (("old", 0.0), ("full", 0.0)):
        s0, _, _ = build(1.0, LEV, sp, mode)
        o0 = mets(s0)
        res["diag"]["spread0"][mode] = {"cagr": o0["cagr"], "mdd": o0["mdd"], "calmar": o0["calmar"]}
    res["diag"]["ident_maxdiff"] = float(max((build(1.0, LEV, 0.0, "full")[0] - build(1.0, LEV, 0.0, "old")[0]).abs()))
    res["diag"]["L195"] = {}
    for mode in ("old", "full"):
        s, _, g = build(1.0, 1.95, SPREAD, mode)
        o = mets(s)
        res["diag"]["L195"][mode] = {"cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
                                     "gross_mean": round(float(g[win].mean() * 1.95), 3)}
    res["diag"]["sweep_full"] = {}
    for L in LS:
        s, _, g = build(1.0, float(L), SPREAD, "full")
        o = mets(s)
        gm = float(g[win].mean() * L)
        res["diag"]["sweep_full"][f"L{L:.2f}"] = {"cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
                                                  "gross_mean": round(gm, 3), "le2x": bool(gm <= 2.0)}
    pd.DataFrame(daily).to_csv(HERE / "daily.csv", index=False)

    passed = [k for k, v in res["cells"].items() if v["pass"]]
    res["verdict"] = ("통과 " + ",".join(passed)) if passed else "미달"
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")

    print("창", LO, "~", HI, res["days"], "일")
    print("기준 LB1 %.2f / %.2f / %.3f  (k %.3f, 회전 %.2f/yr, gross %.3f)"
          % (b["cagr"], b["mdd"], b["calmar"], res["diag"]["k_base_mean"],
             res["diag"]["turnover_base_yr"], res["diag"]["gross_base_mean"]))
    print("B0 %.2f/%.2f  B1 %.2f/%.2f  C0 1988~ %.2f/%.2f  C0 창 %.2f/%.2f"
          % (res["baselines"]["B0"]["cagr"], res["baselines"]["B0"]["mdd"],
             res["baselines"]["B1"]["cagr"], res["baselines"]["B1"]["mdd"],
             res["diag"]["C0_base"]["cagr"], res["diag"]["C0_base"]["mdd"],
             res["diag"]["C0_1x_win"]["cagr"], res["diag"]["C0_1x_win"]["mdd"]))
    print("f 평균 %.3f 최대 %.3f f<=0 %.1f%%" % (res["diag"]["f_mean"], res["diag"]["f_max"], res["diag"]["f_lt0_pct"]))
    for k, v in res["cells"].items():
        print("%-3s c=%.2f%% %6.2f / %7.2f / %.3f  대조 Δ %.2f/%.3f  C0 Δ %.3f p %.3f  B1 Δ %.2f  비용 %.2f%%/yr  골 %s"
              % (k, v["c"] * 100.0, v["cagr"], v["mdd"], v["calmar"], v["dCAGR_vs_base"], v["dCalmar_vs_base"],
                 v["dCalmar_vs_C0"], v["p_vs_C0"], v["cagr_minus_B1"], v["cost_pp"], v["mdd_trough"]))
        print("        반쪽 C0 대조 %+.3f / %+.3f  판정 %s" % (v["h1_vs_C0"], v["h2_vs_C0"], v["cond"]))
        print("        2015-08 %+.2f  2008 %+.2f  2022 %+.2f" % (v["w2015_08_pct"], v["y2008_pct"], v["y2022_pct"]))
    print("조달 0 항등(최대차):", res["diag"]["ident_maxdiff"], json.dumps(res["diag"]["spread0"], ensure_ascii=False))
    print("1.95 진단:", json.dumps(res["diag"]["L195"], ensure_ascii=False))
    print("사다리(전액 2.0%):")
    for k, v in res["diag"]["sweep_full"].items():
        print("  %-6s %6.2f / %7.2f / %.3f  gross %.3f %s" % (k, v["cagr"], v["mdd"], v["calmar"], v["gross_mean"], "<-2x" if v["le2x"] else ""))
    print("판정:", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
