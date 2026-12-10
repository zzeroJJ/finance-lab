#!/usr/bin/env python3
"""q182 — C0 주식 슬리브 30·50%를 19개국 ETF 12-1 모멘텀 단면 북으로 바꾸면
정적 미국 외 배분(q177)보다 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q182_country_momentum_sleeve.
  주식 = (1-w)·SPX TR + w·북, w_i ∝ max(z_i,0)^3 정규화, z = 12-1 T-bill 초과수익 단면 z.
  w in {0.30, 0.50}, 결정일 리셋(적용은 다음 거래일부터).
신호(12개월 SMA·EY·INFL·VOL·F2)는 SPX 기준 그대로. T 다리·혼합 1/2·배율 1.64·
MOC(C0_EXE_LAG=0)·회전 5bp·조달 T-bill+2.0% 동결.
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
HI = "2026-11-27"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-27")
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 182
CELLS = {"A_w030": 0.30, "B_w050": 0.50}
CTY_DIR = REPO / "data/raw/country_etf_20261210"
CTY = ("EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWL", "EWM", "EWN",
       "EWO", "EWP", "EWQ", "EWS", "EWT", "EWU", "EWW", "EWY", "EWZ")
INTL_DIR = REPO / "data/raw/intl_equity_etf_20261204"
GAMMA = 3.0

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


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    c = float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0
    return c / abs(dd)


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

    # ---- 19개국 ETF ----
    cty_px, cty_first = {}, {}
    for k in CTY:
        df = pd.read_csv(CTY_DIR / (k + ".csv"))
        df.columns = [c.strip().lower() for c in df.columns]
        df["date"] = pd.to_datetime(df["date"])
        s = pd.to_numeric(df.set_index("date")["adjclose"], errors="coerce").dropna().sort_index()
        cty_first[k] = str(s.index[0].date())
        cty_px[k] = s.reindex(cal).ffill(limit=5)
    r_cty = {k: v.pct_change().fillna(0.0) for k, v in cty_px.items()}

    # 정적 대조(q177 A: EFA 60·EEM 40)
    intl_px = {}
    for k in ("EFA", "EEM"):
        df = pd.read_csv(INTL_DIR / (k + ".csv"))
        df.columns = [c.strip().lower() for c in df.columns]
        df["date"] = pd.to_datetime(df["date"])
        s = pd.to_numeric(df.set_index("date")["adjclose"], errors="coerce").dropna().sort_index()
        intl_px[k] = s.reindex(cal).ffill(limit=5)
    r_intl = {k: v.pct_change().fillna(0.0) for k, v in intl_px.items()}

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
    inv12 = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
    rat12 = inv12.div(inv12.sum(axis=1), axis=0)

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

    def scale(leg: pd.Series):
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
        r2 = tb + k_d * (leg.reindex(cal).fillna(0.0) - tb)
        return r2, k_d

    ss = sign_score(Dm, HS_BASE)
    Wt = (ss * rat12).fillna(0.0)
    rawT = sim(rmat, Wt)
    rT, kd = scale(rawT)
    wT = pd.DataFrame({a: at(Wt[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)

    # ---- C0 목표 ----
    C0T = A.c0_targets(A.monthly_view(0)[0]).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": C0T["S"].to_numpy(float), "B10": C0T["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(C0T["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    Dec = pd.DatetimeIndex(wC.index)
    S_d = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    B_d = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)

    tgtC = pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec)
    rC = sim(rmat[["SPX", "BOND"]], tgtC, 0.004)

    # ---- 국가 단면 모멘텀 가중(결정일) ----
    tbx_d = at(tb_px, Dm)
    mom = pd.DataFrame(index=Dm, columns=list(CTY), dtype=float)
    for k in CTY:
        p_now = at(cty_px[k], Dm - pd.DateOffset(months=1))
        p_old = at(cty_px[k], Dm - pd.DateOffset(months=13))
        base = at(tb_px, Dm - pd.DateOffset(months=1)) / at(tb_px, Dm - pd.DateOffset(months=13)) - 1.0
        mom[k] = p_now / p_old - 1.0 - base
    mom = mom.replace([np.inf, -np.inf], np.nan)

    def book_weights(D: pd.DatetimeIndex, gamma: float) -> pd.DataFrame:
        W = pd.DataFrame(0.0, index=D, columns=list(CTY))
        for d in D:
            m = mom.loc[d].to_numpy(float)
            ok = np.isfinite(m)
            if ok.sum() < 3:
                W.loc[d] = 0.0
                continue
            mm = m[ok]
            sd = float(np.std(mm))
            z = np.zeros_like(m)
            z[ok] = (mm - mm.mean()) / sd if sd > 0 else 0.0
            pos = np.where(z > 0, z, 0.0) ** gamma
            tot = pos.sum()
            if tot <= 0:
                W.loc[d, ok] = 1.0 / ok.sum()
            else:
                W.loc[d, :] = pos / tot
        return W

    Wcty = book_weights(Dm, GAMMA)
    Wcty1 = book_weights(Dm, 1.0)  # 진단 전용

    # ---- 슬리브: 결정일 다음 거래일부터 새 가중 ----
    legs = pd.DataFrame({k: r_cty[k].to_numpy(float) for k in CTY}, index=cal)
    legs["SPX"] = r_spx.to_numpy(float)
    legs["CASH"] = tb.to_numpy(float)
    LMAT = legs.to_numpy(float)
    cols = list(legs.columns)
    icol = {c: i for i, c in enumerate(cols)}
    tbv = tb.to_numpy(float)
    decset = set(Dec)

    def sleeve(Wc: pd.DataFrame, w: float):
        ret = np.zeros(len(cal))
        turn = np.zeros(len(cal))
        cur = np.zeros(len(cols))
        cur[icol["SPX"]] = 1.0
        cur[icol["CASH"]] = 0.0
        pend = None
        for t, d in enumerate(cal):
            if d in decset and d in Wc.index:
                u = Wc.loc[d].to_numpy(float)
                tgt = np.zeros(len(cols))
                tgt[icol["SPX"]] = 1.0 - w
                for j, k in enumerate(CTY):
                    tgt[icol[k]] = w * u[j]
                tgt[icol["CASH"]] = 0.0
                pend = tgt
            if pend is not None:
                turn[t] = float(np.abs(pend - cur).sum())
                cur = pend.copy()
                pend = None
            r = float(cur @ LMAT[t])
            ret[t] = r
            if 1.0 + r > 0:
                cur = cur * (1.0 + LMAT[t]) / (1.0 + r)
        return pd.Series(ret, index=cal), pd.Series(turn, index=cal)

    def sleeve_static(w: float):
        """q177 A 판(EFA 60·EEM 40) 같은 창 대조."""
        ret = np.zeros(len(cal))
        turn = np.zeros(len(cal))
        lg = (r_spx.to_numpy(float), r_intl["EFA"].to_numpy(float), r_intl["EEM"].to_numpy(float))
        tg = (1.0 - w, 0.6 * w, 0.4 * w)
        cur = list(tg)
        for t, d in enumerate(cal):
            if d in decset:
                turn[t] = sum(abs(tg[i] - cur[i]) for i in range(3))
                cur = list(tg)
            r = sum(cur[i] * lg[i][t] for i in range(3))
            ret[t] = r
            if 1.0 + r > 0:
                cur = [cur[i] * (1.0 + lg[i][t]) / (1.0 + r) for i in range(3)]
        return pd.Series(ret, index=cal), pd.Series(turn, index=cal)

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    base_w = pd.DataFrame({"SPX": 0.5 * S_d.to_numpy(),
                           "BOND": 0.5 * B_d.to_numpy()}, index=cal)
    for a in ASSETS_T:
        if a not in base_w:
            base_w[a] = 0.0
        base_w[a] = base_w[a] + 0.5 * kd.to_numpy() * wT[a].to_numpy()
    base_w = base_w[list(ASSETS_T)]
    dd_base = base_w.diff().abs().sum(axis=1).fillna(0.0)
    mix_base = (0.5 * rC + 0.5 * rT).reindex(cal).fillna(0.0)
    r_base = LEV * mix_base.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) \
        - LEV * dd_base.to_numpy(float) * BPS / 1e4
    base = pd.Series(np.where(1.0 + r_base > 0, r_base, -0.999), index=cal)
    b = mets(base)

    def book(rC_leg: pd.Series, sleeve_turn: pd.Series | None = None,
             scale_sleeve: bool = True) -> pd.Series:
        if sleeve_turn is None:
            extra = 0.0 * dd_base.to_numpy(float)
        else:
            wgt = S_d.to_numpy(float) if scale_sleeve else np.ones(len(cal))
            extra = 0.5 * wgt * sleeve_turn.to_numpy(float)
        dd = dd_base.to_numpy(float) + extra
        mix = (0.5 * rC_leg + 0.5 * rT).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) \
            - LEV * dd * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    def boot_p(x: pd.Series, y: pd.Series):
        a_ = x[win].to_numpy(float)
        z = y[win].to_numpy(float)
        nb = len(a_) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        rng = np.random.default_rng(SEED)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(z[sel]) - calmar_of(a_[sel])
        return float((diffs <= 0).mean()), diffs

    b0 = r_spx
    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=Dec)
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)

    res: dict = {"window": [LO, HI], "n": 2, "lev": LEV, "gamma": GAMMA,
                 "seed": SEED, "thr_calmar": 0.03, "alpha": 0.10, "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["C0_base_1988"] = mets(rC, C0LO, HI)
    res["diag"]["C0_base_window"] = mets(rC)
    res["diag"]["B0"] = mets(b0)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(kd[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd_base[win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(base_w[win].abs().sum(axis=1).mean()), 3)
    res["diag"]["cty_first_date"] = cty_first

    # 가중 진단
    srow = Wcty.sum(axis=1)
    nmid = int((srow > 1e-9).sum())
    hold = (Wcty > 1e-6).sum(axis=1)
    inw = Wcty.loc[(Wcty.index >= pd.Timestamp(LO)) & (Wcty.index <= pd.Timestamp(HI))]
    res["diag"]["book"] = {
        "n_dates": int(len(Dm)), "n_nonempty": nmid,
        "avg_n_held": round(float(hold[hold > 0].mean()), 2),
        "avg_top_weight": round(float(Wcty.max(axis=1).mean()), 3),
        "avg_sum_nonempty": round(float(srow[srow > 1e-9].mean()), 6),
        "window_sum_maxdev": float((inw.sum(axis=1) - 1.0).abs().max()),
        "mean_z_positive_share": None,
    }
    zpos = []
    for d in Dm:
        m = mom.loc[d].to_numpy(float)
        ok = np.isfinite(m)
        if ok.sum() < 3:
            continue
        zpos.append(float((m[ok] > np.nanmean(m[ok])).mean()))
    res["diag"]["book"]["mean_z_positive_share"] = round(float(np.mean(zpos)), 3)

    # w=0 항등 점검
    rE_id, _ = sleeve(Wcty, 0.0)
    id_check = float((rE_id[win] - r_spx[win]).abs().max())
    dd5_base = float((1.0 + base.loc["2015-08-19":"2015-08-25"]).prod() - 1.0) * 100
    bm1 = mets(base, *H1)
    bm2 = mets(base, *H2)

    def run_cell(name, Wc, w, gamma):
        rE, sturn = sleeve(Wc, w)
        rCv = sim(pd.DataFrame({"SPX": rE, "BOND": r_b10}, index=cal),
                  pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec),
                  0.004)
        ser = book(rCv, sturn, True)
        o = mets(ser)
        h1 = mets(ser, *H1)
        h2 = mets(ser, *H2)
        p, diffs = boot_p(base, ser)
        lo5, md50, hi95 = np.percentile(diffs, [5, 50, 95])
        mde = float(2.8 * diffs.std())
        best = None
        for L in np.round(np.arange(1.00, 2.50, 0.01), 2):
            rL = L * (0.5 * rCv + 0.5 * rT).reindex(cal).fillna(0.0).to_numpy(float) \
                - (L - 1.0) * (tbv + SPREAD / 252.0) \
                - L * (dd_base.to_numpy(float) + 0.5 * S_d.to_numpy(float) * sturn.to_numpy(float)) * BPS / 1e4
            mm = mets(pd.Series(np.where(1.0 + rL > 0, rL, -0.999), index=cal))
            gap = abs(mm["mdd"] - b["mdd"])
            if best is None or gap < best[0]:
                best = (gap, float(L), mm)
        cell = {
            "w": w, "gamma": gamma, "mets": o,
            "d_cagr": round(o["cagr"] - b["cagr"], 2),
            "d_mdd": round(o["mdd"] - b["mdd"], 2),
            "d_calmar": round(o["calmar"] - b["calmar"], 3),
            "halves": {"d_calmar": round(h1["calmar"] - bm1["calmar"], 3),
                       "d_cagr": round(h1["cagr"] - bm1["cagr"], 2),
                       "d_calmar2": round(h2["calmar"] - bm2["calmar"], 3),
                       "d_cagr2": round(h2["cagr"] - bm2["cagr"], 2)},
            "p": round(p, 4), "mde_calmar": round(mde, 3),
            "boot_ci_calmar": [round(lo5, 3), round(md50, 3), round(hi95, 3)],
            "sleeve_turn_yr": round(float(sturn[win].sum()) / ((cal[win][-1] - cal[win][0]).days / 365.25), 2),
            "sleeve_vol": round(float(rE[win].std() * np.sqrt(252.0) * 100.0), 2),
            "match": {"L": best[1], "gap_mdd": round(best[0], 3), "mets": best[2],
                      "d_cagr_at_L": round(best[2]["cagr"] - b["cagr"], 2),
                      "d_calmar_at_L": round(best[2]["calmar"] - b["calmar"], 3)},
            "yearly": {},
        }
        yy = ser[win]
        bb = base[win]
        g1 = (1.0 + yy).groupby(yy.index.year).prod() - 1.0
        g0 = (1.0 + bb).groupby(bb.index.year).prod() - 1.0
        cell["yearly"] = {int(y): round(float(g1[y] - g0[y]) * 100, 2) for y in g1.index}

        def ddseg(s, a, bl):
            e = (1.0 + s[win]).cumprod()
            e = e.loc[a:bl]
            return float((e / e.cummax() - 1.0).min()) * 100
        seg5 = float((1.0 + ser.loc["2015-08-19":"2015-08-25"]).prod() - 1.0) * 100
        d15 = lambda s: ddseg(s, "2015-01-01", "2015-12-31")
        d2223 = lambda s: ddseg(s, "2021-11-01", "2023-12-31")
        cell["dd_path"] = {
            "d5_201508": round(seg5, 2),
            "dd2015": round(d15(ser) - d15(base), 2),
            "dd2223": round(d2223(ser) - d2223(base), 2),
            "base": {"d5_201508": round(dd5_base, 2), "dd2015": round(d15(base), 2),
                     "dd2223": round(d2223(base), 2)}}
        cell["pass"] = bool(cell["d_calmar"] >= 0.030 and cell["d_mdd"] >= 2.0
                            and cell["d_cagr"] >= -0.10 and p <= 0.05
                            and cell["halves"]["d_calmar"] > 0 and cell["halves"]["d_calmar2"] > 0)
        return cell, ser, rCv, sturn

    for name, w in CELLS.items():
        cell, ser, rCv, sturn = run_cell(name, Wcty, w, GAMMA)
        # 비용 관례 진단(q177 방식: 0.5·turn)
        alt = mets(book(rCv, sturn, False))
        cell["cost_convention_q177"] = {"cagr": alt["cagr"], "mdd": alt["mdd"], "calmar": alt["calmar"]}
        res["cells"][name] = cell

    # 진단: 정적 EFA/EEM (같은 창), γ=1
    stat_ctrl = {}
    for w in (0.30, 0.50):
        rE, st = sleeve_static(w)
        rCv = sim(pd.DataFrame({"SPX": rE, "BOND": r_b10}, index=cal),
                  pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec), 0.004)
        mm = mets(book(rCv, st, True))
        stat_ctrl[str(w)] = {"cagr": mm["cagr"], "mdd": mm["mdd"], "calmar": mm["calmar"],
                             "d_calmar": round(mm["calmar"] - b["calmar"], 3),
                             "d_cagr": round(mm["cagr"] - b["cagr"], 2),
                             "d_mdd": round(mm["mdd"] - b["mdd"], 2)}
    res["diag"]["static_efa_eem_same_window"] = stat_ctrl
    g1 = {}
    for w in (0.30,):
        rE, st = sleeve(Wcty1, w)
        rCv = sim(pd.DataFrame({"SPX": rE, "BOND": r_b10}, index=cal),
                  pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec), 0.004)
        mm = mets(book(rCv, st, True))
        g1[str(w)] = {"cagr": mm["cagr"], "mdd": mm["mdd"], "calmar": mm["calmar"],
                      "d_calmar": round(mm["calmar"] - b["calmar"], 3)}
    res["diag"]["gamma1_diagnostic"] = g1

    ls = []
    for d in Dm:
        if d < pd.Timestamp(LO) or d > pd.Timestamp(HI):
            continue
        m = mom.loc[d].to_numpy(float)
        ok = np.isfinite(m)
        if ok.sum() < 9:
            continue
        nm_ = ok.sum()
        ks = max(1, nm_ // 3)
        order = np.argsort(np.where(ok, -m, np.inf))
        top = order[:ks]
        bot = order[nm_ - ks:nm_]
        j = int(np.searchsorted(cal.to_numpy(), np.datetime64(d), side="right")) - 1
        if j < 0 or j + 1 >= len(cal):
            continue
        rt = float(np.mean([r_cty[CTY[i]].iloc[j + 1] for i in top]))
        rb = float(np.mean([r_cty[CTY[i]].iloc[j + 1] for i in bot]))
        ls.append(rt - rb)
    ls = np.array(ls)
    tstat = float(ls.mean() / (ls.std(ddof=1) / np.sqrt(len(ls)))) if len(ls) > 2 else float("nan")
    res["diag"]["cs_longshort"] = {
        "n_months": int(len(ls)), "mean_monthly_pct": round(float(ls.mean()) * 100, 3),
        "ann_pct": round(float((1.0 + ls).prod() ** (12.0 / len(ls)) - 1.0) * 100, 2),
        "t": round(tstat, 2), "hit": round(float((ls > 0).mean()), 3)}

    res["diag"]["identity_maxdiff"] = id_check
    lad = {}
    for L in np.round(np.arange(1.40, 1.801, 0.01), 2):
        rL = L * mix_base.to_numpy(float) - (L - 1.0) * (tbv + SPREAD / 252.0) \
            - L * dd_base.to_numpy(float) * BPS / 1e4
        mm = mets(pd.Series(np.where(1.0 + rL > 0, rL, -0.999), index=cal))
        lad[float(L)] = {"cagr": mm["cagr"], "mdd": mm["mdd"], "calmar": mm["calmar"]}
    res["diag"]["base_leverage_ladder"] = lad
    passed = [k for k, v in res["cells"].items() if v["pass"]]
    res["verdict"] = ("통과 " + ",".join(passed)) if passed else "미달"

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    day = {"base": base[win]}
    for n, w in CELLS.items():
        rE, sturn = sleeve(Wcty, w)
        rCv = sim(pd.DataFrame({"SPX": rE, "BOND": r_b10}, index=cal),
                  pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec), 0.004)
        day[n] = book(rCv, sturn, True)[win]
    pd.DataFrame(day).to_csv(HERE / "daily.csv")

    print("창", LO, "~", HI, len(base[win]), "일")
    print("기준 LB1 %.2f/%.2f/%.3f k %.3f 회전 %.2f gross %.3f"
          % (b["cagr"], b["mdd"], b["calmar"], res["diag"]["k_base_mean"],
             res["diag"]["turnover_base_yr"], res["diag"]["gross_base_mean"]))
    print("B0 %.2f/%.2f B1 %.2f/%.2f C0 1988 %.2f/%.2f C0 창 %.2f/%.2f"
          % (res["diag"]["B0"]["cagr"], res["diag"]["B0"]["mdd"], res["diag"]["B1"]["cagr"],
             res["diag"]["B1"]["mdd"], res["diag"]["C0_base_1988"]["cagr"],
             res["diag"]["C0_base_1988"]["mdd"], res["diag"]["C0_base_window"]["cagr"],
             res["diag"]["C0_base_window"]["mdd"]))
    for k, v in res["cells"].items():
        print("%-7s %6.2f/%7.2f/%.3f dCAGR %+5.2f dMDD %+5.2f dCal %+6.3f p %.4f 반쪽 %+6.3f %+6.3f 골 %s %s"
              % (k, v["mets"]["cagr"], v["mets"]["mdd"], v["mets"]["calmar"], v["d_cagr"], v["d_mdd"],
                 v["d_calmar"], v["p"], v["halves"]["d_calmar"], v["halves"]["d_calmar2"],
                 v["mets"]["mdd_trough"], "통과" if v["pass"] else "미달"))
        print("   같은낙폭 L %.2f dCAGR %+0.2f 슬리브변동 %.2f 회전 %.2f 2015-08닷새 %+0.2f(기준 %+0.2f) dd2015 %+0.2f dd2223 %+0.2f"
              % (v["match"]["L"], v["match"]["d_cagr_at_L"], v["sleeve_vol"], v["sleeve_turn_yr"],
                 v["dd_path"]["d5_201508"], v["dd_path"]["base"]["d5_201508"],
                 v["dd_path"]["dd2015"], v["dd_path"]["dd2223"]))
    print("진단:", json.dumps({"book": res["diag"]["book"], "static": stat_ctrl, "gamma1": g1,
                              "identity": id_check}, ensure_ascii=False))
    print("판정:", res["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
