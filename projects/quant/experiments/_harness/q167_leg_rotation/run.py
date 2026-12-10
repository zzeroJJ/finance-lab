#!/usr/bin/env python3
"""q167 — C0 다리 낙폭이 깊어질 때 LB1 자본을 T 다리로 옮기면(총노출·배율 고정) Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q167_leg_rotation (커밋 cfdff50).
  a_t = 0.5 - 0.35*clip((-DD_{t-1} - 0.10)/0.10, 0, 1)   # C0 몫, b_t = 1-a_t
  DD_{t-1} = C0 다리(1배) 자산곡선의 전일까지 고점 대비 낙폭
  mix = a*rC0 + (1-a)*rT,  r = 1.64*mix - 0.64*(tb+2.0%/252) - 1.64*Σ|ΔW|*5bp
위약: a 를 실현 평균 상수로 바꾼 판(같은 평균 배분, 시점 정보 없음).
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
DD_LO, DD_HI, SHIFT = 0.10, 0.20, 0.35
B_BOOT, BLOCK, SEED = 2000, 252, 167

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
    peak = eq.cummax()
    ddser = eq / peak - 1.0
    mdd = float(ddser.min()) * 100.0
    trough = ddser.idxmin()
    peak_d = eq.loc[:trough].idxmax()
    return {
        "cagr": round(cagr, 2),
        "mdd": round(mdd, 2),
        "calmar": round(cagr / abs(mdd), 3),
        "mdd_peak": str(peak_d.date()),
        "mdd_trough": str(trough.date()),
    }


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    peak = np.maximum.accumulate(e)
    mdd = float((e / peak - 1.0).min()) * 100.0
    return cagr_of(z) / abs(mdd)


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

    def scale(leg: pd.Series) -> tuple[pd.Series, pd.Series]:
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

    # ---------------- C0 월간 목표, 기준선 조립 ----------------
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

    wt0 = weights(sign_score(Dm, HS_BASE))
    rT0, k0 = scale(sim(rmat, wt0))
    wT0 = pd.DataFrame({a: at(wt0[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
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

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    # ---------------- 다리 회전 배분 ----------------
    # C0 다리 자산곡선(1배)의 낙폭. 전일 값만 쓴다.
    eq_c0 = (1.0 + rC_base).cumprod()
    dd_c0 = (eq_c0 / eq_c0.cummax() - 1.0)                       # 오늘 종가 기준 낙폭(<=0)
    dd_sig = dd_c0.shift(1).ffill().fillna(0.0)                   # 전일까지의 낙폭
    a_raw = 0.5 - SHIFT * ((dd_sig.clip(upper=-DD_LO).abs() - DD_LO) / (DD_HI - DD_LO)).clip(0.0, 1.0)
    a_ser = a_raw.clip(lower=0.5 - SHIFT, upper=0.5).fillna(0.5)

    def run_cell(av: pd.Series) -> tuple[pd.Series, np.ndarray, np.ndarray]:
        an = av.to_numpy(float)
        bn = 1.0 - an
        mix = an * rC_base.to_numpy(float) + bn * rT0.reindex(cal).fillna(0.0).to_numpy(float)
        W = pd.DataFrame({a: an * (base_S.to_numpy() if a == "SPX" else 0.0)
                          + bn * (base_B.to_numpy() if a == "BOND" else 0.0)
                          + bn * kk0 * wT0[a].to_numpy() for a in ASSETS_T}, index=cal)
        ddl = W.diff().abs().sum(axis=1).fillna(0.0)
        r = LEV * mix - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * ddl.to_numpy(float) * BPS / 1e4
        ser = pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)
        return ser, W.abs().sum(axis=1).to_numpy(float), ddl.to_numpy(float)

    def boot_p(x: pd.Series, y: pd.Series) -> tuple[float, np.ndarray]:
        """f = Calmar(y)-Calmar(x), 단측 귀무 f<=0. 블록 부트스트랩 252일."""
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

    def period_ret(s: pd.Series, a: str, z: str) -> float:
        m = (s.index >= pd.Timestamp(a)) & (s.index <= pd.Timestamp(z))
        return round(float(((1.0 + s[m]).prod() - 1.0) * 100.0), 2)

    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)
    b0 = r_spx

    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0

    res = {"window": [LO, HI], "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["C0_base"] = mets(rC_base, C0LO)
    res["diag"]["B0"] = mets(b0)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(k0[win].mean()), 3)
    res["diag"]["gross_base_mean"] = round(float(gr0[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd0[win].mean()) * 252.0, 2)
    res["diag"]["C0_1x_mdd"] = round(float(dd_c0[win].min()) * 100.0, 2)

    ser, gross, ddl_ser = run_cell(a_ser)
    o = mets(ser)
    a_mean = float(a_ser[win].mean())
    plac_ser, _, _ = run_cell(pd.Series(a_mean, index=cal))
    pl = mets(plac_ser)
    pv, diffs = boot_p(base, ser)
    h1 = round(mets(ser, *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
    h2 = round(mets(ser, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
    cond = {
        "dCalmar_vs_base": round(o["calmar"] - b["calmar"], 3) >= 0.030,
        "dMDD_vs_base": round(o["mdd"] - b["mdd"], 2) >= 2.0,
        "dCAGR_vs_base": round(o["cagr"] - b["cagr"], 2) >= -0.50,
        "p_vs_base": pv <= 0.10,
        "halves_vs_base": (h1 > 0) and (h2 > 0),
        "dCalmar_vs_placebo": round(o["calmar"] - pl["calmar"], 3) >= 0.030,
    }
    yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
    shift_days = int((a_ser[win] < 0.4999).sum())
    res["cells"]["rotation"] = {
        "cagr": o["cagr"], "mdd": o["mdd"], "calmar": o["calmar"],
        "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
        "dCalmar": round(o["calmar"] - b["calmar"], 3),
        "dMDD": round(o["mdd"] - b["mdd"], 2),
        "dCAGR": round(o["cagr"] - b["cagr"], 2),
        "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
        "q50": round(float(np.percentile(diffs, 50)), 3),
        "q95": round(float(np.percentile(diffs, 95)), 3),
        "mde": round(2.8 * float(np.std(diffs, ddof=1)), 3),
        "h1_dCalmar": h1, "h2_dCalmar": h2,
        "a_mean": round(a_mean, 4), "a_min": round(float(a_ser[win].min()), 3),
        "shift_days": shift_days, "shift_share": round(shift_days / int(win.sum()) * 100.0, 2),
        "b_mean": round(1.0 - a_mean, 4), "b_max": round(1.0 - float(a_ser[win].min()), 3),
        "gross_mean": round(float(gross[win].mean()), 3),
        "turnover_yr": round(float(ddl_ser[win].mean()) * 252.0, 2),
        "placebo": {"cagr": pl["cagr"], "mdd": pl["mdd"], "calmar": pl["calmar"],
                    "dCalmar": round(o["calmar"] - pl["calmar"], 3),
                    "dMDD": round(o["mdd"] - pl["mdd"], 2),
                    "dCAGR": round(o["cagr"] - pl["cagr"], 2),
                    "mdd_peak": pl["mdd_peak"], "mdd_trough": pl["mdd_trough"]},
        "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
        "base_2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
        "base_y2022_pct": period_ret(base, "2022-01-01", "2022-12-31"),
        "gfc_2008_09_2009_03_pct": period_ret(ser, "2008-09-01", "2009-03-31"),
        "base_gfc_pct": period_ret(base, "2008-09-01", "2009-03-31"),
        "slow_2021_11_2023_02_pct": period_ret(ser, "2021-11-25", "2023-02-24"),
        "base_slow_pct": period_ret(base, "2021-11-25", "2023-02-24"),
        "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        "cond": {k: bool(v) for k, v in cond.items()},
        "pass": bool(all(cond.values())),
    }

    daily = pd.DataFrame({"date": cal, "LB1_base": base.to_numpy(),
                          "LB1_rotation": ser.to_numpy(), "a_t": a_ser.to_numpy(),
                          "placebo": plac_ser.to_numpy()})
    daily = daily[daily["date"] >= pd.Timestamp(LO_WARM)]
    daily.to_csv(HERE / "daily.csv", index=False)
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
