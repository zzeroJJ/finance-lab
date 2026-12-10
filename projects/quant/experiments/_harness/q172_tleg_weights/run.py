#!/usr/bin/env python3
"""q172 — T 다리 자산 가중을 등가중·36개월 역변동성으로 바꾸면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q172_tleg_weights.
  기준선 w = f * (inv12 / sum inv12), inv12 = 1/std(월간수익 12개)
  W1 등가중 w = f/5        W2 w = f * (inv36 / sum inv36)
동결: 점수 f({1,3,12} 부호), k = clip(0.08/vol36, 0, 3) 한 달 지연, 혼합 1/2,
배율 1.64, MOC(C0_EXE_LAG=0), 회전 5bp, 조달 T-bill+2.0%.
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
B_BOOT, BLOCK, SEED = 2000, 252, 172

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

    def inv_ratio(inv: pd.DataFrame) -> pd.DataFrame:
        return inv.div(inv.sum(axis=1), axis=0)

    inv12 = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
    inv36 = (1.0 / p1.rolling(36, min_periods=24).std()).replace([np.inf, -np.inf], np.nan)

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
    rat12 = inv_ratio(inv12)
    rat36 = inv_ratio(inv36)
    ones = pd.DataFrame(1.0, index=inv12.index, columns=list(ASSETS_T))

    W = {
        "BASE": (ss * rat12).fillna(0.0),
        "W1_eq": (ss * inv_ratio(ones)).fillna(0.0),
        "W2_inv36": (ss * rat36).fillna(0.0),
    }
    # 항등 점검: 등가중 == inv를 상수 1로 둔 판
    eq_check = float((W["W1_eq"] - (ss / len(ASSETS_T))).abs().max().max())

    C0T = A.c0_targets(A.monthly_view(0)[0]).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": C0T["S"].to_numpy(float), "B10": C0T["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(C0T["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    S_d = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    B_d = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
    tgtC = pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(wC.index)
    rC = sim(rmat[["SPX", "BOND"]], tgtC, 0.004)

    kk: dict = {}
    rT: dict = {}
    raw: dict = {}
    wT: dict = {}
    for name, Wt in W.items():
        raw[name] = sim(rmat, Wt)
        rT[name], kk[name] = scale(raw[name])
        wT[name] = pd.DataFrame({a: at(Wt[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)

    # 진단: 기준선 월말 총노출에 맞춘 판(가중 형태만 바꾸고 T 다리 gross 동일)
    Wg0 = W["BASE"].abs().sum(axis=1)
    for name in ("W1_eq", "W2_inv36"):
        sc = (Wg0 / W[name].abs().sum(axis=1).replace(0.0, np.nan)).fillna(1.0)
        W[name + "_sg"] = W[name].mul(sc, axis=0)

    tbv = tb.to_numpy(float)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    cells: dict = {}
    for name in W:
        if name.endswith("_sg"):
            raw[name] = sim(rmat, W[name])
            rT[name], kk[name] = scale(raw[name])
            wT[name] = pd.DataFrame({a: at(W[name][a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        w_d = pd.DataFrame({a: 0.5 * (S_d.to_numpy() if a == "SPX" else 0.0)
                            + 0.5 * (B_d.to_numpy() if a == "BOND" else 0.0)
                            + 0.5 * kk[name].to_numpy() * wT[name][a].to_numpy()
                            for a in ASSETS_T}, index=cal)
        dd = w_d.diff().abs().sum(axis=1).fillna(0.0)
        mix = (0.5 * rC + 0.5 * rT[name]).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
        cells[name] = {"series": pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal),
                       "gross": w_d.abs().sum(axis=1), "dd": dd,
                       "w": wT[name], "k": kk[name]}

    # k 고정 진단: 기준선 k를 그대로 써서 가중 형태만 바꾼다
    k0d = kk["BASE"]
    diag_r = {}
    for name in ("W1_eq", "W2_inv36", "W1_eq_sg", "W2_inv36_sg"):
        w_d = pd.DataFrame({a: 0.5 * (S_d.to_numpy() if a == "SPX" else 0.0)
                            + 0.5 * (B_d.to_numpy() if a == "BOND" else 0.0)
                            + 0.5 * k0d.to_numpy() * wT[name][a].to_numpy()
                            for a in ASSETS_T}, index=cal)
        dd = w_d.diff().abs().sum(axis=1).fillna(0.0)
        mix = (0.5 * rC + 0.5 * (tb + k0d * (raw[name] - tb))).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
        diag_r[name] = pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    base = cells["BASE"]["series"]
    b = mets(base)

    def boot_p(x: pd.Series, y: pd.Series):
        a = x[win].to_numpy(float)
        z = y[win].to_numpy(float)
        nb = len(a) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        rng = np.random.default_rng(SEED)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(z[sel]) - calmar_of(a[sel])
        return float((diffs <= 0).mean()), diffs

    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=pd.DatetimeIndex(C0T["D"]))
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)
    b0 = r_spx

    res: dict = {"window": [LO, HI], "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["C0_base_1988"] = mets(rC, C0LO)
    res["diag"]["C0_base_window"] = mets(rC)
    res["diag"]["B0"] = mets(b0)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(kk["BASE"][win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(cells["BASE"]["dd"][win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(cells["BASE"]["gross"][win].mean()), 3)
    res["diag"]["eq_identity_maxdiff"] = eq_check
    res["diag"]["W_base_gross_monthly_mean"] = round(float(Wg0.mean()), 4)
    res["diag"]["W_eq_gross_monthly_mean"] = round(float(W["W1_eq"].abs().sum(axis=1).mean()), 4)
    res["diag"]["W_inv36_gross_monthly_mean"] = round(float(W["W2_inv36"].abs().sum(axis=1).mean()), 4)
    res["diag"]["inv36_nan_before_1990"] = int(inv36.loc[:"1989-12-31"].isna().all(axis=1).sum())

    for name in ("W1_eq", "W2_inv36", "W1_eq_sg", "W2_inv36_sg"):
        c = cells[name]
        o = mets(c["series"])
        h1 = mets(c["series"], *H1)
        h2 = mets(c["series"], *H2)
        p, diffs = boot_p(base, c["series"])
        lo5, md50, hi95 = np.percentile(diffs, [5, 50, 95])
        keep = (diffs >= lo5) & (diffs <= hi95)
        mde_trim = float(2.8 * diffs[keep].std())
        leg_m = (1.0 + raw[name].reindex(cal)).resample("ME").prod() - 1.0
        leg_tb = (1.0 + tb.reindex(cal)).resample("ME").prod() - 1.0
        tvol = float((leg_m - leg_tb).loc[LO:HI].std() * np.sqrt(12.0))
        dm = mets(diag_r[name])
        wm = c["w"][win].mean()
        # 가중 회전: 월말 가중 벡터 변화
        wmm = c["w"].reindex(Dm).fillna(0.0)
        wturn = float(wmm.diff().abs().sum(axis=1).mean())
        wturn0 = float(wT["BASE"].reindex(Dm).fillna(0.0).diff().abs().sum(axis=1).mean())
        res["cells"][name] = {
            "mets": o,
            "d_cagr": round(o["cagr"] - b["cagr"], 2),
            "d_mdd": round(o["mdd"] - b["mdd"], 2),
            "d_calmar": round(o["calmar"] - b["calmar"], 3),
            "halves": {"d_calmar": round(h1["calmar"] - mets(base, *H1)["calmar"], 3),
                       "d_calmar_h2": round(h2["calmar"] - mets(base, *H2)["calmar"], 3),
                       "h1": h1, "h2": h2},
            "p": round(p, 4),
            "mde": round(float(2.8 * diffs.std()), 4),
            "boot_pct": [round(float(lo5), 3), round(float(md50), 3), round(float(hi95), 3)],
            "mde_trim": round(mde_trim, 4),
            "tleg_vol_ann": round(tvol, 4),
            "gross_mean": round(float(c["gross"][win].mean()), 3),
            "turnover_yr": round(float(c["dd"][win].mean()) * 252.0, 2),
            "k_mean": round(float(c["k"][win].mean()), 3),
            "k_cap_share": round(float((c["k"][win] >= VOL_CAP - 1e-9).mean()), 3),
            "w_mean": {a: round(float(wm[a]), 4) for a in ASSETS_T},
            "w_turnover_monthly": round(wturn, 3),
            "diag_kfixed": {**dm, "d_calmar": round(dm["calmar"] - b["calmar"], 3)},
        }
    res["diag"]["w_turnover_base_monthly"] = round(wturn0, 3)
    res["diag"]["w_mean_base"] = {a: round(float(wT["BASE"][win][a].mean()), 4) for a in ASSETS_T}
    res["diag"]["f_mean"] = round(float(ss.reindex(Dm).sum(axis=1).mean()), 4)
    _b = (1.0 + raw["BASE"].reindex(cal)).resample("ME").prod() - 1.0
    _t = (1.0 + tb.reindex(cal)).resample("ME").prod() - 1.0
    res["diag"]["tleg_vol_base_ann"] = round(float((_b - _t).loc[LO:HI].std() * np.sqrt(12.0)), 4)
    yb = {}
    for a in ("BASE", "W1_eq", "W2_inv36"):
        y = (1.0 + cells[a]["series"].loc[LO:HI]).groupby(cells[a]["series"].loc[LO:HI].index.year).prod() - 1.0
        yb[a] = {int(k): round(float(v) * 100.0, 2) for k, v in y.items()}
    base_y = yb["BASE"]
    res["diag"]["year_diffs"] = {a: {k: round(v - base_y[k], 2) for k, v in yb[a].items()}
                                 for a in ("W1_eq", "W2_inv36")}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    pd.DataFrame({k: v["series"] for k, v in cells.items()}).to_csv(HERE / "daily.csv")

    print(json.dumps(res, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
