#!/usr/bin/env python3
"""q164 — T 다리를 빠른 지평({1,3})과 느린 지평({12}) 두 하위 다리로 나눠
각자 변동성 스케일하면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q164_speed_split (844f1d9).
  빠름  s_f,i = (sign r1_i + sign r3_i)/2
  느림  s_s,i = sign r12_i
  w_i = s_i * (1/sigma12_i), 횡단면 합 1 정규화
  하위 다리별 k = clip(0.08/sigma36_excess, 0, 3)
  rT = tb + 0.5*k_f*(r_f - tb) + 0.5*k_s*(r_s - tb)
  LB1 = 1.64*(0.5*C0 + 0.5*rT) - 0.64*(tb+2.0%/252) - 1.64*dy_weights*5bp
창: 2004-01-02~2026-11-30. N=1. 위약: 공통 k로 신호만 섞은 판(등급 밖).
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
HS_FAST = (1, 3)
HS_SLOW = (12,)
HS_BASE = (1, 3, 12)
HS_Q132 = (3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 164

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
        # 기준선과 같은 규약: 역변동 가중을 먼저 횡단면 합 1로 정규화한 뒤 부호점수를 곱한다
        w = ss * inv_m.div(inv_m.sum(axis=1), axis=0)
        return w.fillna(0.0)

    def leg_raw(wt: pd.DataFrame) -> pd.Series:
        """월별 목표로 굴린 하위 다리 일별 수익(스케일 전, tb 포함)."""
        return sim(rmat, wt)

    def scale(leg: pd.Series, tag: str) -> tuple[pd.Series, pd.Series, pd.Series]:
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
        _ = tag
        return r2, k_d, tex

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

    def leg_full(hs) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
        wt = weights(sign_score(Dm, hs))
        raw = leg_raw(wt)
        r2, k_d, _ = scale(raw, str(hs))
        wT_cal = pd.DataFrame({a: at(wt[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        return r2, k_d, wT_cal

    # 기준선 자기검정
    rT0, k0, wT0 = leg_full(HS_BASE)
    wt0 = rT0  # keep
    kk0 = k0.to_numpy()
    W0 = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                       + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                       + 0.5 * kk0 * wT0[a].to_numpy() for a in ASSETS_T}, index=cal)
    dd0 = W0.diff().abs().sum(axis=1).fillna(0.0)
    gr0 = W0.abs().sum(axis=1)
    mix0 = (0.5 * rC_base + 0.5 * rT0).reindex(cal).fillna(0.0)
    r0 = LEV * mix0.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd0.to_numpy(float) * BPS / 1e4
    base = pd.Series(np.where(1.0 + r0 > 0, r0, -0.999), index=cal)
    b = mets(base)

    # 빠름 · 느림 하위 다리
    rTf, kf, wTf = leg_full(HS_FAST)
    rTs, ks, wTs = leg_full(HS_SLOW)
    rT_split = 0.5 * rTf + 0.5 * rTs
    # T 가중(레버리지 전, 0.5 몫 안에서) = 0.5*k_f*w_f + 0.5*k_s*w_s
    Wt = 0.5 * wTf.mul(kf, axis=0) + 0.5 * wTs.mul(ks, axis=0)
    W = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                      + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                      + 0.5 * Wt[a].to_numpy() for a in ASSETS_T}, index=cal)
    dd = W.diff().abs().sum(axis=1).fillna(0.0)
    gross = W.abs().sum(axis=1)
    mix = (0.5 * rC_base + 0.5 * rT_split).reindex(cal).fillna(0.0)
    r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
    ser = pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    # 위약: 신호만 0.5/0.5 섞고 공통 k 하나
    raw_mix = 0.5 * leg_raw(weights(sign_score(Dm, HS_FAST))) + 0.5 * leg_raw(weights(sign_score(Dm, HS_SLOW)))
    rT_pl, kpl, _ = scale(raw_mix, "placebo")
    Wt_pl = 0.5 * wTf.mul(kpl, axis=0) + 0.5 * wTs.mul(kpl, axis=0)
    Wp = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                       + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                       + 0.5 * Wt_pl[a].to_numpy() for a in ASSETS_T}, index=cal)
    ddp = Wp.diff().abs().sum(axis=1).fillna(0.0)
    mixp = (0.5 * rC_base + 0.5 * rT_pl).reindex(cal).fillna(0.0)
    rp = LEV * mixp.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * ddp.to_numpy(float) * BPS / 1e4
    plac = pd.Series(np.where(1.0 + rp > 0, rp, -0.999), index=cal)

    # q132 A판 진단({3,12} 단일 다리)
    rTq, kq, wTq = leg_full(HS_Q132)
    Wq = pd.DataFrame({a: 0.5 * (base_S.to_numpy() if a == "SPX" else 0.0)
                       + 0.5 * (base_B.to_numpy() if a == "BOND" else 0.0)
                       + 0.5 * kq.to_numpy() * wTq[a].to_numpy() for a in ASSETS_T}, index=cal)
    ddq = Wq.diff().abs().sum(axis=1).fillna(0.0)
    mixq = (0.5 * rC_base + 0.5 * rTq).reindex(cal).fillna(0.0)
    rq = LEV * mixq.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * ddq.to_numpy(float) * BPS / 1e4
    q132 = pd.Series(np.where(1.0 + rq > 0, rq, -0.999), index=cal)

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    x = base[win].to_numpy(float)
    y = ser[win].to_numpy(float)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)
    diffs = np.empty(B_BOOT)
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = idx[pick].ravel()
        diffs[i] = cagr_of(y[sel]) - cagr_of(x[sel])
    pv = float((diffs <= 0).mean())

    o = mets(ser)
    c0 = mets(rC_base, C0LO)
    h1 = round(mets(ser, *H1)["cagr"] - mets(base, *H1)["cagr"], 2)
    h2 = round(mets(ser, *H2)["cagr"] - mets(base, *H2)["cagr"], 2)
    cond = {"dCAGR": round(o["cagr"] - b["cagr"], 2) >= 0.50,
            "dCalmar": round(o["calmar"] - b["calmar"], 3) >= 0.030,
            "dMDD": round(o["mdd"] - b["mdd"], 2) >= -0.50,
            "p": pv <= 0.10,
            "halves": (h1 > 0) and (h2 > 0)}

    def period_ret(s: pd.Series, a: str, z: str) -> float:
        m = (s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(z))
        return round(float(((1.0 + s[m]).prod() - 1.0) * 100.0), 2)

    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0
    yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0

    res = {"window": [LO, HI], "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["C0_base"] = c0
    res["diag"]["q132_A_diag"] = mets(q132)
    res["diag"]["placebo_common_k"] = mets(plac)
    res["diag"]["k_f_mean"] = round(float(kf[win].mean()), 3)
    res["diag"]["k_s_mean"] = round(float(ks[win].mean()), 3)
    res["diag"]["k_base_mean"] = round(float(k0[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd0[win].mean()) * 252.0, 2)
    res["diag"]["k_placebo_mean"] = round(float(kpl[win].mean()), 3)
    res["diag"]["gross_mean"] = round(float(gross[win].mean()), 3)
    res["diag"]["gross_base_mean"] = round(float(gr0[win].mean()), 3)
    res["cells"]["split"] = {
        "dCalmar": round(o["calmar"] - b["calmar"], 3),
        "dMDD": round(o["mdd"] - b["mdd"], 2),
        "dCAGR": round(o["cagr"] - b["cagr"], 2),
        "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
        "q50": round(float(np.percentile(diffs, 50)), 3),
        "q95": round(float(np.percentile(diffs, 95)), 3),
        "h1_dCAGR": h1, "h2_dCAGR": h2,
        "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
        "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
        "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
        "base_2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "slow_2021_11_2023_02_pct": period_ret(ser, "2021-11-25", "2023-02-24"),
        "gfc_2008_09_2009_03_pct": period_ret(ser, "2008-09-01", "2009-03-31"),
        "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
        "base_y2022_pct": period_ret(base, "2022-01-01", "2022-12-31"),
        "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
    }

    daily = pd.DataFrame({"date": cal, "LB1_base": base.to_numpy(), "LB1_split": ser.to_numpy(),
                          "LB1_placebo": plac.to_numpy(), "LB1_q132A": q132.to_numpy()})
    daily = daily[(daily["date"] >= pd.Timestamp(LO_WARM))]
    daily.to_csv(HERE / "daily.csv", index=False)
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
