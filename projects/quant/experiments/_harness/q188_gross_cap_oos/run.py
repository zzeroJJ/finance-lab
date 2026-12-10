#!/usr/bin/env python3
"""q188 — 총노출 상한 1.65를 지도 창 밖(1988~2026)에서 검증한다.

사전등록: projects/quant/prereg.md §q188_gross_cap_oos.

  q185 파이프라인 그대로, 창만 1988-01-04~2026-11-30 으로 넓힌다.
  f = 0.5(wS+wB) + 0.5·k·Σ|wT|,  s = min(1, c/f),  k' = s·k,  c = 1.65.
  증거금 = 월초 리셋 명목 대비 시가 갭 경로.
  대조: 상한 없음(s≡1). 판정 밖 진단: c 1.50·1.80·1.95.
창: 1988-01-04~2026-11-30(9,801일). 표본 밖 하위 창 1988-01-04~2003-12-31.
N=1. 판정은 부트스트랩 p 와 반쪽 분할.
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

LO = "1988-01-04"
HI = "2026-11-30"
H1 = ("1988-01-04", "2007-06-29")
H2 = ("2007-07-02", "2026-11-30")
OOS = ("1988-01-04", "2003-12-31")
Q185W = ("2004-01-02", "2026-11-30")
C_MAIN = 1.65
DIAG = (1.50, 1.80, 1.95)
LEV = 1.64
VOL_TGT, VOL_CAP, SPREAD, BPS = 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 188
BASE_H = (1, 3, 12)
CUSHION = 0.0305

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"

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
    cal = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]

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

    # ---------------- T 다리 (최종 규칙 그대로) ----------------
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

    # ---------------- C0 다리 ----------------
    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]

    wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    kk = k_d.to_numpy()

    wS0 = pd.Series(at(wC_base["SPX"], cal), index=cal).fillna(0.0)
    wB0_ = pd.Series(at(wC_base["B10"], cal), index=cal).fillna(0.0)
    tgtC = pd.DataFrame({"SPX": at(wC_base["SPX"], cal), "BOND": at(wC_base["B10"], cal)},
                        index=cal).reindex(wC_base.index)
    rC = sim(rmat[["SPX", "BOND"]], tgtC, 0.004)

    def wmat(wS: pd.Series, wB: pd.Series, kvec: np.ndarray) -> pd.DataFrame:
        return pd.DataFrame({a: 0.5 * (wS.to_numpy() if a == "SPX" else 0.0)
                             + 0.5 * (wB.to_numpy() if a == "BOND" else 0.0)
                             + 0.5 * kvec * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)

    def book(mix: pd.Series, dd: pd.Series, lev: float = 1.64) -> pd.Series:
        mv, ddv, tbv = mix.to_numpy(float), dd.to_numpy(float), tb.to_numpy(float)
        r = lev * mv - (lev - 1.0) * (tbv + SPREAD / 252.0) - lev * ddv * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    # ---------------- 기준 (상한 없음) ----------------
    W0 = wmat(wS0, wB0_, kk)
    dd0 = W0.diff().abs().sum(axis=1).fillna(0.0)
    gr0 = W0.abs().sum(axis=1)
    mix0 = (0.5 * rC + 0.5 * rT2).reindex(cal).fillna(0.0)
    base = book(mix0, dd0, LEV)
    res: dict = {"window": [LO, HI], "days": int(len(cal)), "lev": LEV, "c_main": C_MAIN,
                 "spread": SPREAD, "cost_bps": BPS, "n": 1, "cells": {}, "diag": {}, "selftest": {}}

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    # 시가 갭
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

    def margin_path(W: pd.DataFrame, lev: float) -> dict:
        Ws = W[win]
        gs = GAP[list(Ws.columns)].reindex(Ws.index).fillna(0.0)
        gr = Ws.abs().sum(axis=1)
        gaps = ((Ws * gs).sum(axis=1) / gr.replace(0.0, np.nan)).fillna(0.0)
        E, P, Dd, cur, ratios = 1.0, None, None, None, []
        for ts, gv, gg in zip(gaps.index, gr.to_numpy(), gaps.to_numpy()):
            if not np.isfinite(gv) or gv <= 0.0:
                ratios.append(1.0)
                continue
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
        out = {"min_pct": round(float(r.min()) * 100.0, 2), "min_date": str(gaps.index[int(r.argmin())].date()),
               "days_below_30": int((r < 0.30).sum()), "days_below_32": int((r < 0.32).sum()),
               "median_pct": round(float(np.median(r)) * 100.0, 2),
               "days_cushion_lt_worst_gap": int(((r - 0.30) < CUSHION).sum()),
               "days_cushion_lt_1pct": int(((r - 0.30) < 0.01).sum()),
               "worst_gap_pct": round(float(gaps.min()) * 100.0, 2), "worst_gap_date": str(gaps.idxmin().date())}
        return out

    def capped(C: float):
        gT = pd.Series(sum(wT_cal[a].abs() for a in ASSETS_T), index=cal)
        lim = (2.0 * C - (wS0 + wB0_)).clip(lower=0.0) / gT.replace(0.0, np.nan)
        kk2 = np.minimum(k_d, lim.fillna(np.inf)).fillna(k_d)
        rT2b = tb + kk2 * (rT_m.reindex(cal).fillna(0.0) - tb)
        W = wmat(wS0, wB0_, kk2.to_numpy())
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gross = W.abs().sum(axis=1)
        mix = (0.5 * rC + 0.5 * rT2b).reindex(cal).fillna(0.0)
        return W, dd, gross, mix, kk2

    b = mets(base)
    res["base"] = b
    res["base_margin"] = margin_path(W0, LEV)
    res["C0_1x"] = mets(rC)
    x_b = base[win].to_numpy(float)

    W, dd, gross, mix, kk2 = capped(C_MAIN)
    ser = book(mix, dd, LEV)
    o = mets(ser)
    mr = margin_path(W, LEV)
    y = ser[win].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x_b) // BLOCK
    ix = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    diffs = np.empty(B_BOOT)
    for i_ in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = ix[pick].ravel()
        diffs[i_] = calmar_of(y[sel]) - calmar_of(x_b[sel])
    pv = float((diffs <= 0).mean())
    dh1 = round(mets(ser, *H1)["cagr"] - mets(base, *H1)["cagr"], 2)
    dh2 = round(mets(ser, *H2)["cagr"] - mets(base, *H2)["cagr"], 2)
    h1m = mets(ser, *H1)
    h2m = mets(ser, *H2)
    oos = mets(ser, *OOS)
    oosb = mets(base, *OOS)
    bind = int((gr0[win] > C_MAIN + 0.001).sum())
    bind_gt = gr0 > C_MAIN + 0.001
    bind_h1 = int((bind_gt & (cal >= pd.Timestamp(H1[0])) & (cal <= pd.Timestamp(H1[1]))).sum())
    bind_h2 = int((bind_gt & (cal >= pd.Timestamp(H2[0])) & (cal <= pd.Timestamp(H2[1]))).sum())
    bind_oos = int((bind_gt & (cal >= pd.Timestamp(OOS[0])) & (cal <= pd.Timestamp(OOS[1]))).sum())
    bind_mean_gross = round(float(gr0[win][bind_gt[win]].mean()), 3) if bind else None
    cond = {"worst_gap": bool(mr["min_pct"] >= 33.05), "no_days_below": bool(mr["days_below_30"] == 0),
            "dcagr": bool(o["cagr"] - b["cagr"] >= -0.30), "dmdd": bool(o["mdd"] - b["mdd"] >= 0.0),
            "dcalmar_p": bool(o["calmar"] - b["calmar"] >= 0.0 and pv <= 0.10),
            "halves": bool(dh1 >= -0.40 and dh2 >= -0.40),
            "oos": bool(oos["cagr"] - oosb["cagr"] >= -0.50)}
    res["cells"][f"C{C_MAIN:.2f}"] = {
        **o, "margin": mr, "bind_days": bind, "bind_h1": bind_h1, "bind_h2": bind_h2,
        "bind_oos": bind_oos, "bind_mean_gross": bind_mean_gross,
        "k_mean": round(float(kk2[win].mean()), 3), "gross_max": round(float(gross[win].max()), 3),
        "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
        "dCAGR": round(o["cagr"] - b["cagr"], 2), "dMDD": round(o["mdd"] - b["mdd"], 2),
        "dCalmar": round(o["calmar"] - b["calmar"], 3), "p": pv,
        "half1": h1m, "half2": h2m, "half1_dcagr": dh1, "half2_dcagr": dh2,
        "oos": oos, "oos_base": oosb, "oos_dcagr": round(oos["cagr"] - oosb["cagr"], 2),
        "oos_dmdd": round(oos["mdd"] - oosb["mdd"], 2),
        "cond": cond, "pass": all(cond.values())}
    res["verdict"] = bool(res["cells"][f"C{C_MAIN:.2f}"]["pass"])

    for C in DIAG:
        W_, dd_, gross_, mix_, kk_ = capped(C)
        s_ = book(mix_, dd_, LEV)
        o_ = mets(s_)
        m_ = margin_path(W_, LEV)
        res["diag"][f"{C:.2f}"] = {"cagr": o_["cagr"], "mdd": o_["mdd"], "calmar": o_["calmar"],
                                   "min_pct": m_["min_pct"], "min_date": m_["min_date"],
                                   "days_below_30": m_["days_below_30"],
                                   "days_cushion_lt_worst_gap": m_["days_cushion_lt_worst_gap"],
                                   "bind_days": int((gr0[win] > C + 0.001).sum()),
                                   "k_mean": round(float(kk_[win].mean()), 3),
                                   "dCAGR": round(o_["cagr"] - b["cagr"], 2),
                                   "dMDD": round(o_["mdd"] - b["mdd"], 2),
                                   "q185_window": mets(s_, *Q185W),
                                   "q185_window_base": mets(base, *Q185W)}

    # 자기검정
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = base.index.intersection(ref.index)
    res["selftest"] = {
        "q185_window_base": mets(base, *Q185W),
        "maxdiff_LB1_base_vs_q151": round(float((base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
        "k_mean": round(float(k_d[win].mean()), 3),
        "turnover_yr": round(float(dd0[win].mean()) * 252.0, 2),
        "gross_mean_base": round(float(gr0[win].mean()), 3),
        "gross_max_base": round(float(gr0[win].max()), 3),
        "gross_max_base_date": str(gr0[win].idxmax().date()),
        "C0_1x": mets(rC)}

    # 기준선 B0 / B1
    b0 = sim(rmat[["SPX", "BOND"]], pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC_base.index))
    dfb = pd.DataFrame({"s": r_spx, "b": r_b10})
    per = pd.PeriodIndex(dfb.index, freq="M")
    first = ~per.duplicated()
    w_s = pd.Series(np.where(first, 0.6, np.nan), index=dfb.index).ffill()
    prev = w_s.shift(1).fillna(0.6)
    r_bs = prev * dfb["s"] + (1.0 - prev) * dfb["b"]
    turn = np.where(first, 0.0, np.abs(prev - prev.shift(1).fillna(0.6)))
    b1 = r_bs - turn * 5.0 / 1e4
    res["bench"] = {"B0": mets(b0), "B1_2002": mets(b1, "2002-07-30", HI)}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": base, "gross_base": gr0, "LB1_cap165": ser, "gross_cap165": gross,
                        "k_cap165": kk2}, index=cal)
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")

    print(json.dumps({k: res[k] for k in ("window", "days", "base", "base_margin", "C0_1x", "cells",
                                          "diag", "selftest", "bench", "verdict")},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
