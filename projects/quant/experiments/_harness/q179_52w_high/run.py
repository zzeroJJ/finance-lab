#!/usr/bin/env python3
"""q179 — 주식 슬리브 신호를 12개월 SMA 이진에서 52주 고점 근접도 연속 노출로 바꾸면 LB1 MDD가 얕아지는가.

사전등록: projects/quant/prereg.md §q179_52w_high.
  h(D) = P(D) / max(P, D 포함 최근 252거래일),  u = clip((h - L)/(H - L), 0, 1)
  S = u, B = 1 - u  (C0의 다른 분기·T 다리·배율·비용은 그대로)
  칸: A (L,H)=(0.75,0.95), B (L,H)=(0.85,1.00)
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

LO = "2004-01-02"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 179
BASE_H = (1, 3, 12)
CELLS = (("A", 0.75, 0.95), ("B", 0.85, 1.00))
WIN_N = 252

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


def c0_targets_u(m: pd.DataFrame, u: pd.Series, binary: bool = False) -> pd.DataFrame:
    """c0_lib.c0_targets와 같은 분기 구조에 추세 상태만 u(연속)로 바꾼 판.

    binary=True면 u를 0.5 문턱의 이진 상태로 바꾼다(자기검정용).
    """
    mm = pd.PeriodIndex(m.index, freq="M")
    tt = (u.reindex(m.index) > 0.5).astype(float).where(u.reindex(m.index).notna()) if binary else u.reindex(m.index)
    Ta = pd.DataFrame({"S": tt, "B": 1.0 - tt}, index=m.index)

    c = A.cpi.copy()
    c.index = pd.PeriodIndex(c.index, freq="M")
    yoy = (c / c.shift(12) - 1.0) * 100.0
    cnt = yoy.rolling(120, min_periods=120).count()
    base = yoy.rolling(120, min_periods=120).mean().where(cnt == 120)
    infl_cmp = yoy.reindex(mm - 1).to_numpy(float)
    infl_base = base.reindex(mm - 2).to_numpy(float)
    infl_high = np.where(np.isfinite(infl_cmp) & np.isfinite(infl_base), infl_cmp > infl_base, np.nan)

    ey = (100.0 / A.cape.where(A.cape > 0)).copy()
    ey.index = pd.PeriodIndex(ey.index, freq="M")
    yy = A.y10m.copy()
    yy.index = pd.PeriodIndex(yy.index, freq="M")
    ey_v = ey.reindex(mm - 1).to_numpy(float)
    y_v = yy.reindex(mm - 1).to_numpy(float)
    ey_on = np.where(np.isfinite(ey_v) & np.isfinite(y_v), ey_v > y_v, np.nan)

    vol_high = (m["vol63"] > m["vol252"]).to_numpy()

    rows, br = [], []
    for i, ts in enumerate(m.index):
        has = np.isfinite(Ta["S"].iloc[i])
        tr = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i])) if has else (1.0, 0.0)
        if np.isfinite(infl_high[i]) and infl_high[i]:
            s, b = tr
            lab = "INFL"
        elif np.isfinite(ey_on[i]) and ey_on[i]:
            s, b = (1.5, 0.0)
            lab = "EY"
        elif bool(vol_high[i]):
            s, b = tr
            lab = "VOL"
        else:
            s, b = tr
            lab = "TREND"
        rows.append((s, b))
        br.append(lab)
    raw = pd.DataFrame(rows, columns=["S", "B"], index=m.index)
    branch = pd.Series(br, index=m.index)

    f1 = raw.copy()
    for i, ts in enumerate(m.index):
        if branch.iloc[i] != "EY" or not np.isfinite(Ta["S"].iloc[i]):
            continue
        if float(Ta["S"].iloc[i]) > 0.5:
            f1.iloc[i] = (1.5, 0.0)
        else:
            f1.iloc[i] = (float(Ta["S"].iloc[i]), float(Ta["B"].iloc[i]))

    raw2 = f1.copy()
    for i, ts in enumerate(m.index):
        s0, b0 = float(raw2["S"].iloc[i]), float(raw2["B"].iloc[i])
        ta = Ta["S"].iloc[i]
        if s0 < 0.5 and b0 > 0.5 and np.isfinite(ta) and ta < 0.5 and bool(m["b1"].iloc[i]):
            raw2.iloc[i] = (1.0, 0.0)

    s = raw2["S"].to_numpy(float)
    b = raw2["B"].to_numpy(float)
    out = np.full_like(raw2.to_numpy(float), np.nan)
    for i in range(len(s)):
        if i < 2:
            continue
        As, Ab = s[i - 2:i + 1].mean(), b[i - 2:i + 1].mean()
        out[i] = (s[i], b[i]) if s[i] < As - 1e-12 else (As, Ab)
    T = pd.DataFrame(out, columns=["S", "B"], index=m.index).dropna()
    T["D"] = m["D"].reindex(T.index).to_numpy()
    T["branch"] = branch.reindex(T.index).to_numpy()
    return T


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(C0LO)) & (cal <= pd.Timestamp(HI))]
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

    # ---------------- 52주 고점 근접도 ----------------
    rmax = spx_px.rolling(WIN_N, min_periods=WIN_N).max()
    hser = (spx_px / rmax).clip(upper=1.0)

    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]

    # 자기검정: u를 0.5 문턱 이진으로 되돌린 판이 c0_lib.c0_targets와 같아야 한다
    sma_bin = A.sma_state(pd.Series(mview["spx_price"].to_numpy(float), index=mview.index), 12)
    tb_bin = c0_targets_u(mview, sma_bin, binary=False)
    common = tb_bin.index.intersection(c0_base.index)
    wire = float(max(np.abs(tb_bin.loc[common, "S"] - c0_base.loc[common, "S"]).max(),
                     np.abs(tb_bin.loc[common, "B"] - c0_base.loc[common, "B"]).max()))

    rC_base = sim(rmat[["SPX", "BOND"]],
                  pd.DataFrame({"SPX": at(wC_base["SPX"], cal), "BOND": at(wC_base["B10"], cal)}, index=cal).reindex(wC_base.index),
                  0.004)
    wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
    kk = k_d.to_numpy()

    def assemble(wC_src: pd.DataFrame, Scol: str):
        wS = pd.Series(at(wC_src[Scol], cal), index=cal).fillna(0.0)
        wB = pd.Series(at(wC_src["B10"], cal), index=cal).fillna(0.0)
        tgt = pd.DataFrame({"SPX": wS.to_numpy(), "BOND": wB.to_numpy()}, index=cal).reindex(wC_src.index)
        rC = sim(rmat[["SPX", "BOND"]], tgt, 0.004)
        W = pd.DataFrame({a: 0.5 * (wS.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (wB.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gross = W.abs().sum(axis=1)
        mix = (0.5 * rC + 0.5 * rT2).reindex(cal).fillna(0.0)
        return rC, mix, dd, gross, wS

    def book(mix: pd.Series, dd: pd.Series, gross: pd.Series) -> pd.Series:
        mv, ddv, tbv = mix.to_numpy(float), dd.to_numpy(float), tb.to_numpy(float)
        r = LEV * mv - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * ddv * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    rC0b, mix0, dd0, gr0, wS0 = assemble(wC_base, "SPX")
    base = book(mix0, dd0, gr0)

    res: dict = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    b = mets(base)
    res["tables"]["LB1_base"] = b
    res["tables"]["C0_base"] = mets(rC0b, C0LO)

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    x = base[win].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)

    def period_ret(ser: pd.Series, a: str, z: str) -> float:
        m = (ser.index >= pd.Timestamp(a)) & (ser.index <= pd.Timestamp(z))
        return round(float(((1.0 + ser[m]).prod() - 1.0) * 100.0), 2)

    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0

    for nm, L, H in CELLS:
        u = ((hser - L) / (H - L)).clip(0.0, 1.0).fillna(1.0)
        Dm_ = pd.DatetimeIndex(mview["D"])
        u_m = pd.Series(u.reindex(Dm_).to_numpy(float), index=mview.index)
        wC_c = c0_targets_u(mview, u_m).dropna(subset=["S", "B"])
        wC_c = pd.DataFrame({"SPX": wC_c["S"].to_numpy(float), "B10": wC_c["B"].to_numpy(float)},
                            index=pd.DatetimeIndex(wC_c["D"]))
        wC_c = wC_c[~wC_c.index.duplicated(keep="last")]
        rC, mix, dd, gross, wS = assemble(wC_c, "SPX")
        ser = book(mix, dd, gross)
        res["tables"][f"LB1_{nm}"] = mets(ser)
        res["tables"][f"C0_{nm}"] = mets(rC, C0LO)
        o = res["tables"][f"LB1_{nm}"]
        y = ser[win].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
        h2 = round(mets(ser, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
        dC, dM, dG = round(o["calmar"] - b["calmar"], 3), round(o["mdd"] - b["mdd"], 2), round(o["cagr"] - b["cagr"], 2)
        cond = {"dCalmar": dC >= 0.030, "dMDD": dM >= 2.0, "dCAGR": dG >= -0.10, "p": pv <= 0.05,
                "halves": (h1 > 0) and (h2 > 0)}
        grid = np.round(np.arange(1.00, 2.5001, 0.01), 2)
        mv = mix.to_numpy(float)[win]
        best, bestd = None, 9e9
        for Lv in grid:
            z = Lv * mv - (Lv - 1.0) * (tb.to_numpy(float)[win] + SPREAD / 252.0) - Lv * dd.to_numpy(float)[win] * BPS / 1e4
            m2 = mets(pd.Series(z, index=cal[win]))
            if abs(m2["mdd"] - b["mdd"]) < bestd:
                best, bestd = (Lv, m2), abs(m2["mdd"] - b["mdd"])
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        res["cells"][nm] = {
            "L": L, "H": H, "dCalmar": dC, "dMDD": dM, "dCAGR": dG, "p": pv,
            "q05": round(float(np.percentile(diffs, 5)), 3), "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3), "mde": round(float(2.8 * np.std(diffs)), 3),
            "h1": h1, "h2": h2, "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "u_mean": round(float(u[win].mean()), 3), "u_lt_half_pct": round(float((u[win] < 0.5).mean()) * 100.0, 2),
            "eq_w_mean": round(float(wS[win].mean()), 3), "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
            "gross_mean": round(float(gross[win].mean()), 3),
            "matched_L": best[0], "matched_cagr": best[1]["cagr"], "matched_dCAGR": round(best[1]["cagr"] - b["cagr"], 2),
            "matched_mdd": best[1]["mdd"], "matched_calmar": best[1]["calmar"],
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "w2020_03_pct": period_ret(ser, "2020-03-16", "2020-03-23"),
            "big_drop_2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
    res["cells"]["base"] = {
        "w2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "w2020_03_pct": period_ret(base, "2020-03-16", "2020-03-23"),
        "big_drop_2022_pct": period_ret(base, "2022-01-01", "2022-12-31"),
        "turnover_yr": round(float(dd0[win].mean()) * 252.0, 2), "gross_mean": round(float(gr0[win].mean()), 3),
        "eq_w_mean": round(float(wS0[win].mean()), 3)}
    res["diag"] = {"k_mean": round(float(k_d.loc[win].mean()), 3),
                   "h_mean": round(float(hser.loc[win].mean()), 4),
                   "h_below_0p95_pct": round(float((hser[win] < 0.95).mean()) * 100.0, 2)}

    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_wire_targets_vs_c0_lib": wire,
                       "maxdiff_LB1_base_vs_q151": round(float((base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
                       "maxdiff_C0_base_vs_q151": round(float((rC0b.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 12)}

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC_base.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC_base.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    res["verdict"] = {nm: bool(res["cells"][nm]["pass"]) for nm, _, _ in CELLS}
    res["verdict"]["pass"] = any(res["verdict"][nm] for nm, _, _ in CELLS)

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": base, "C0_base": rC0b, "rT2": rT2, "k": k_d, "S": wS0}, index=cal)
    for nm, L, H in CELLS:
        u = ((hser - L) / (H - L)).clip(0.0, 1.0).fillna(1.0)
        Dm_ = pd.DatetimeIndex(mview["D"])
        u_m = pd.Series(u.reindex(Dm_).to_numpy(float), index=mview.index)
        wC_c = c0_targets_u(mview, u_m).dropna(subset=["S", "B"])
        wC_c = pd.DataFrame({"SPX": wC_c["S"].to_numpy(float), "B10": wC_c["B"].to_numpy(float)},
                            index=pd.DatetimeIndex(wC_c["D"]))
        wC_c = wC_c[~wC_c.index.duplicated(keep="last")]
        rC, mix, dd, gross, wS = assemble(wC_c, "SPX")
        out[f"LB1_{nm}"] = book(mix, dd, gross)
        out[f"C0_{nm}"] = rC
        out[f"u_{nm}"] = pd.Series(at(u, cal), index=cal)
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
