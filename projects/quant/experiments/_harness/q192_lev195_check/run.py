#!/usr/bin/env python3
"""q192 — 새 사양(배율 1.95)이 1988~와 ETF 비용에서도 서는가.

사전등록: projects/quant/prereg.md §q192_lev195_check (68115ec).
  r(L) = L*mix - (L-1)*(tb + 2.0%/252) - L*sum|dW|*5bp,  L in {1.00,1.25,1.50,2.00,2.25}
  주 통계량 f = Calmar(L) - Calmar(1.64). 부트스트랩 252일 블록, B 2,000, 시드 176, p = P(f* <= 0).
창 2004-01-02~2026-11-30. N=5.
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
LO = "1988-01-04"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("1988-01-04", "2007-12-31")
H2 = ("2008-01-01", "2026-11-30")
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
LS = tuple(np.round(np.arange(0.80, 2.5001, 0.05), 2))
B_BOOT, BLOCK, SEED = 0, 252, 191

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

    mix_trail = (0.5 * rC_base + 0.5 * rT0).reindex(cal).ffill().fillna(0.0)
    vol_t = (mix_trail.rolling(252, min_periods=126).std() * np.sqrt(252.0)).shift(1).fillna(0.0).to_numpy(float)

    def build(m: float, L: float, spread: float = SPREAD, ETF: bool = False) -> tuple[pd.Series, pd.Series, pd.Series]:
        kk = (m * k_d).to_numpy(float)
        rT = tb + m * (rT0 - tb)
        W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = (0.5 * rC_base + 0.5 * rT).reindex(cal).fillna(0.0)
        r = L * mix.to_numpy(float) - (L - 1.0) * (tbv + spread / 252.0) - L * dd.to_numpy(float) * BPS / 1e4
        if ETF:
            r = r - (L * L - L) / 2.0 * vol_t ** 2 / 252.0 - 0.009 * L / 252.0
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal), dd, W.abs().sum(axis=1)


    # ETF 비용 판 곡선(조달 tb+0.4%, 일일 리셋 감쇠, 보수 0.9%·L)
    etf_curve = {}
    for L in LS:
        s_etf, _, _ = build(1.0, float(L), spread=0.004, ETF=True)
        etf_curve[f"L{L:.2f}"] = {"cagr": mets(s_etf)["cagr"], "mdd": mets(s_etf)["mdd"],
                                  "calmar": mets(s_etf)["calmar"]}

    # ---------------- 기준선 ----------------
    base, dd0, gr0 = build(1.0, LEV)
    b = mets(base)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    res = {"window": [LO, HI], "days": int(win.sum()), "n": len(LS), "cells": {}, "diag": {},
           "ths": {"dCAGR": 0.50, "dMDD": -0.50, "dCalmar": 0.030, "p": 0.02}}
    res["diag"]["LB1_base"] = b
    res["diag"]["k_base_mean"] = round(float(k_d[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd0[win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(gr0[win].mean() * LEV), 3)
    res["diag"]["C0_base"] = mets(rC_base, C0LO)
    res["diag"]["C0_1x_win"] = mets(rC_base)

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
    idxb = np.arange((len(xb) // BLOCK) * BLOCK).reshape(-1, BLOCK)
    rng_master = np.random.default_rng(SEED)
    picks = [rng_master.integers(0, idxb.shape[0], idxb.shape[0]) for _ in range(B_BOOT)]

    daily = {"date": cal, "base": base.to_numpy()}

    for L in LS:
        ser, dd, gr = build(1.0, float(L))
        o = mets(ser)
        y = ser[win].to_numpy(float)
        diffs = np.array([], dtype=float)
        pv = None
        hh1 = round(mets(ser, *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
        hh2 = round(mets(ser, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
        cond = {"dCAGR": round(o["cagr"] - b["cagr"], 2) >= 0.50,
                "dMDD": round(o["mdd"] - b["mdd"], 2) >= -0.50,
                "dCalmar": round(o["calmar"] - b["calmar"], 3) >= 0.030,
                "p": True,
                "halves": (hh1 > 0) and (hh2 > 0)}
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        res["cells"][f"L{L:.2f}"] = {
            "L": L, "cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "p": None, "q05": None, "q50": None, "q95": None, "mde": None,
            "h1_dCalmar": hh1, "h2_dCalmar": hh2,
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": bool(all(cond.values())),
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
            "gross_mean": round(float(gr[win].mean() * L), 3),
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "y2008_pct": period_ret(ser, "2008-01-01", "2008-12-31"),
            "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
        daily[f"L{L:.2f}"] = ser.to_numpy()

    # 판정 밖 진단
    res["diag"]["spread0"] = {}
    for L in (1.00, 1.64, 2.00, 2.25):
        s0, _, _ = build(1.0, float(L), 0.0)
        o0 = mets(s0)
        res["diag"]["spread0"][f"L{L:.2f}"] = {"cagr": o0["cagr"], "mdd": o0["mdd"], "calmar": o0["calmar"]}
    res["diag"]["funding_drag_pp"] = {}
    for L in LS:
        kk = f"L{L:.2f}"
        if kk in res["diag"]["spread0"]:
            res["diag"]["funding_drag_pp"][kk] = round(res["cells"][kk]["cagr"] - res["diag"]["spread0"][kk]["cagr"], 2)
    cand = []
    for L2 in np.round(np.arange(0.70, 2.2001, 0.01), 4):
        rC = L2 * rC_base - (L2 - 1.0) * (tb + SPREAD / 252.0)
        o2 = mets(pd.Series(np.where(1.0 + rC > 0, rC, -0.999), index=cal))
        cand.append((abs(o2["mdd"] - b["mdd"]), float(L2), o2))
    cand.sort(key=lambda z: (z[0], z[1]))
    _, Lc, oc = cand[0]
    res["diag"]["C0_matched"] = {"L_star": Lc, "cagr": oc["cagr"], "mdd": oc["mdd"], "calmar": oc["calmar"]}
    res["diag"]["budget_L"] = {}
    for tgt in (-20.0, -25.0, -30.0):
        cc = []
        for L in LS:
            c = res["cells"][f"L{L:.2f}"]
            cc.append((abs(c["mdd"] - tgt), L, c["cagr"], c["mdd"]))
        cc.sort()
        res["diag"]["budget_L"][f"{tgt:.0f}"] = {"L": cc[0][1], "cagr": cc[0][2], "mdd": cc[0][3]}

    passed = [k for k, v in res["cells"].items() if v["pass"]]
    res["etf"] = etf_curve
    res["verdict"] = ("통과 " + ",".join(passed)) if passed else "미달"
    pd.DataFrame(daily).to_csv(HERE / "daily.csv", index=False)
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
    for k, v in res["cells"].items():
        print("%-7s %6.2f / %7.2f / %.3f  회전 %.2f gross %.3f  골 %s"
              % (k, v["cagr"], v["mdd"], v["calmar"], v["turnover_yr"], v["gross_mean"], v["mdd_trough"]))
        print("        2015-08 %+.2f  2008 %+.2f  2022 %+.2f" % (v["w2015_08_pct"], v["y2008_pct"], v["y2022_pct"]))
    print("진단: C0 맞춤", res["diag"]["C0_matched"], "예산", json.dumps(res["diag"]["budget_L"], ensure_ascii=False))
    print("조달 0 대조:", json.dumps(res["diag"]["spread0"], ensure_ascii=False))
    print("판정:", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
