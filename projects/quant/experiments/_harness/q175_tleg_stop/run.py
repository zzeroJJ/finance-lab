#!/usr/bin/env python3
"""q175 — T 다리 자산별 고점 대비 낙폭 스톱을 걸면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q175_tleg_stop.
  dd_a(t) = max(0, 1 - P_a(t)/H_a(t)), H = 252거래일 종가 최고(최소 200).
  롱 s = clip(1 - dd(t-1)/D, 0, 1), 숏은 252일 최저 대비 상승분으로 같은 식.
  T 다리 위치 = k_d * s * w(결정일). k는 스톱 미반영 원 다리 월수익으로 추정.
  D in {0.08, 0.15}. 배율 1.64, MOC, 5bp, 조달 2.0%.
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
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 175
CELLS = {"D008": 0.08, "D015": 0.15}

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


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cagr_of(z) / abs(dd)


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

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, fin: float = 0.0):
        """기준 시뮬: 결정일 사이 보유 드리프트. 수익과 진입 포지션(q)을 함께 돌려준다."""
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
        Q = np.zeros((n_, m_))
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            Q[t] = h
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (fin / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx), pd.DataFrame(Q, index=idx, columns=assets.columns)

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
    rawT, Q = sim(rmat, Wt)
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
    rC = sim(rmat[["SPX", "BOND"]], tgtC, 0.004)[0]

    tbv = tb.to_numpy(float)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    base_w = pd.DataFrame({"SPX": 0.5 * S_d.to_numpy(), "BOND": 0.5 * B_d.to_numpy()}, index=cal)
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

    def stop_matrix(D: float) -> pd.DataFrame:
        sm = {}
        for a in ASSETS_T:
            P = px[a]
            hi = P.rolling(252, min_periods=200).max()
            lo = P.rolling(252, min_periods=200).min()
            dd_prev = (1.0 - P.shift(1) / hi.shift(1)).clip(lower=0.0)
            u_prev = (P.shift(1) / lo.shift(1) - 1.0).clip(lower=0.0)
            s_long = (1.0 - dd_prev / D).clip(0.0, 1.0)
            s_short = (1.0 - u_prev / D).clip(0.0, 1.0)
            sm[a] = np.where(wT[a].to_numpy() < 0, s_short.to_numpy(),
                             np.where(wT[a].to_numpy() > 0, s_long.to_numpy(), 1.0))
        s = pd.DataFrame(sm, index=cal)
        return s.ffill().fillna(1.0)

    def scaled_leg(s: pd.DataFrame) -> pd.Series:
        p_ = (s.to_numpy(float) * Q[list(ASSETS_T)].to_numpy(float))
        M = rmat[list(ASSETS_T)].to_numpy(float)
        out = p_.sum(axis=1) * 0.0
        R = (p_ * M).sum(axis=1) + (1.0 - p_.sum(axis=1)) * tbv
        return pd.Series(R, index=cal)

    def book_from(rT_new: pd.Series, w_book: pd.DataFrame) -> pd.Series:
        dd = w_book.diff().abs().sum(axis=1).fillna(0.0)
        mix = (0.5 * rC + 0.5 * rT_new).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) \
            - LEV * dd.to_numpy(float) * BPS / 1e4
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
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)[0]

    res: dict = {"window": [LO, HI], "n": 2, "lev": LEV, "seed": SEED,
                 "thr_calmar": 0.03, "alpha": 0.10, "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["C0_base_1988"] = mets(rC, C0LO, HI)
    res["diag"]["C0_base_window"] = mets(rC)
    res["diag"]["B0"] = mets(b0)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(kd[win].mean()), 3)
    res["diag"]["k_at_cap_frac"] = round(float((kd[win] >= VOL_CAP - 1e-9).mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd_base[win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(base_w[win].abs().sum(axis=1).mean()), 3)

    # s≡1 항등 점검
    s_one = pd.DataFrame(1.0, index=cal, columns=list(ASSETS_T))
    rT_one = tb + kd * (scaled_leg(s_one) - tb)
    w_one = base_w.copy()
    book_one = book_from(rT_one, w_one)
    res["diag"]["identity_maxdiff"] = float((book_one[win] - base[win]).abs().max())
    res["diag"]["leg_identity_maxdiff"] = float((scaled_leg(s_one)[win] - rawT[win]).abs().max())

    for name, D in CELLS.items():
        s = stop_matrix(D)
        leg = scaled_leg(s)
        rT_new = tb + kd * (leg - tb)
        w_book = base_w.copy()
        for a in ASSETS_T:
            w_book[a] = 0.5 * kd.to_numpy() * s[a].to_numpy() * wT[a].to_numpy() \
                + (0.5 * S_d.to_numpy() if a == "SPX" else 0.0) \
                + (0.5 * B_d.to_numpy() if a == "BOND" else 0.0)
        w_book = w_book[list(ASSETS_T)]
        ser = book_from(rT_new, w_book)
        o = mets(ser)
        h1 = mets(ser, *H1)
        h2 = mets(ser, *H2)
        hb1 = mets(base, *H1)
        hb2 = mets(base, *H2)
        p, diffs = boot_p(base, ser)
        lo5, md50, hi95 = np.percentile(diffs, [5, 50, 95])
        mde = float(2.8 * diffs.std())
        # 노출 통계
        act = s[list(ASSETS_T)].to_numpy(float)
        expo_ratio = (s.to_numpy(float) * Q[list(ASSETS_T)].to_numpy(float)).sum(axis=1) / \
            np.maximum(np.abs(Q[list(ASSETS_T)].to_numpy(float)).sum(axis=1), 1e-9)
        # 위약: 같은 평균 스케일 상수
        cbar = float(np.nanmean(expo_ratio[win]))
        q_add = Q[list(ASSETS_T)].to_numpy(float) * cbar
        M = rmat[list(ASSETS_T)].to_numpy(float)
        Rc = (q_add * M).sum(axis=1) + (1.0 - q_add.sum(axis=1)) * tbv
        rTc = tb + kd * (pd.Series(Rc, index=cal) - tb)
        wc = base_w.copy()
        for a in ASSETS_T:
            wc[a] = 0.5 * kd.to_numpy() * cbar * wT[a].to_numpy() \
                + (0.5 * S_d.to_numpy() if a == "SPX" else 0.0) \
                + (0.5 * B_d.to_numpy() if a == "BOND" else 0.0)
        ser_c = book_from(rTc, wc[list(ASSETS_T)])
        o_c = mets(ser_c)
        res["cells"][name] = {
            "D": D,
            "mets": o,
            "d_cagr": round(o["cagr"] - b["cagr"], 2),
            "d_mdd": round(o["mdd"] - b["mdd"], 2),
            "d_calmar": round(o["calmar"] - b["calmar"], 3),
            "halves": {"d_calmar": round(h1["calmar"] - hb1["calmar"], 3),
                       "d_cagr": round(h1["cagr"] - hb1["cagr"], 2),
                       "d_calmar2": round(h2["calmar"] - hb2["calmar"], 3),
                       "d_cagr2": round(h2["cagr"] - hb2["cagr"], 2)},
            "p": round(p, 4), "mde_calmar": round(mde, 3),
            "boot_ci_calmar": [round(lo5, 3), round(md50, 3), round(hi95, 3)],
            "turnover_yr": round(float(w_book.diff().abs().sum(axis=1)[win].mean()) * 252.0, 2),
            "exposure": {"mean_ratio": round(cbar, 3),
                         "frac_s_below1": {a: round(float((s[a][win] < 0.999).mean()), 3)
                                           for a in ASSETS_T},
                         "mean_s": {a: round(float(s[a][win].mean()), 3) for a in ASSETS_T},
                         "min_s": {a: round(float(s[a][win].min()), 3) for a in ASSETS_T},
                         "sd_mean_s": round(float(s[list(ASSETS_T)][win].mean(axis=1).std()), 3)},
            "placebo": {"mets": o_c, "d_calmar": round(o_c["calmar"] - b["calmar"], 3),
                        "d_cagr": round(o_c["cagr"] - b["cagr"], 2),
                        "real_minus_placebo_calmar": round(o["calmar"] - o_c["calmar"], 3)},
            "yearly": {},
        }
        yy = ser[win]
        bb = base[win]
        g1 = (1.0 + yy).groupby(yy.index.year).prod() - 1.0
        g0 = (1.0 + bb).groupby(bb.index.year).prod() - 1.0
        res["cells"][name]["yearly"] = {int(k): round(float(g1[k] - g0[k]) * 100, 2)
                                        for k in g1.index}

        def segret(x, a, bb_):
            return float((1.0 + x.loc[a:bb_]).prod() - 1.0) * 100.0

        def ddseg(sx, a, bb_):
            e = (1.0 + sx[win]).cumprod()
            e = e.loc[a:bb_]
            return float((e / e.cummax() - 1.0).min()) * 100.0

        res["cells"][name]["path"] = {
            "seg_201508": [round(segret(ser, "2015-08-19", "2015-08-25"), 2),
                           round(segret(base, "2015-08-19", "2015-08-25"), 2)],
            "seg_202003": [round(segret(ser, "2020-02-19", "2020-03-23"), 2),
                           round(segret(base, "2020-02-19", "2020-03-23"), 2)],
            "dd2015": [round(ddseg(ser, "2015-01-01", "2015-12-31"), 2),
                       round(ddseg(base, "2015-01-01", "2015-12-31"), 2)],
            "dd2223": [round(ddseg(ser, "2021-11-01", "2023-12-31"), 2),
                       round(ddseg(base, "2021-11-01", "2023-12-31"), 2)],
        }
        c = res["cells"][name]
        c["pass"] = bool(c["d_calmar"] >= 0.030 and c["d_mdd"] >= 2.0
                         and c["d_cagr"] >= -0.50 and p <= 0.05
                         and c["halves"]["d_calmar"] > 0 and c["halves"]["d_calmar2"] > 0)

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    cols = {"base": base[win]}
    for name, D in CELLS.items():
        s = stop_matrix(D)
        rT_new = tb + kd * (scaled_leg(s) - tb)
        w_book = base_w.copy()
        for a in ASSETS_T:
            w_book[a] = 0.5 * kd.to_numpy() * s[a].to_numpy() * wT[a].to_numpy() \
                + (0.5 * S_d.to_numpy() if a == "SPX" else 0.0) \
                + (0.5 * B_d.to_numpy() if a == "BOND" else 0.0)
        cols[name] = book_from(rT_new, w_book[list(ASSETS_T)])[win]
    pd.DataFrame(cols).to_csv(HERE / "daily.csv")

    print(json.dumps({"base": b, "diag": res["diag"]}, ensure_ascii=False, indent=1))
    for name in CELLS:
        c = res["cells"][name]
        print(name, c["mets"], "d", c["d_calmar"], c["d_mdd"], c["d_cagr"],
              "p", c["p"], "halves", c["halves"], "turn", c["turnover_yr"],
              "placebo", c["placebo"]["d_calmar"], "pass", c["pass"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
