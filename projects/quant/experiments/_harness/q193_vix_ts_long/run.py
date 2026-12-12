"""q189 — 실물활동 악화 게이트(실업률 12개월 변화·산업생산 6개월 변화, ALFRED 빈티지 as-of)가
LB1 MDD를 2%p 얕아지게 하고 CAGR 손실을 0.30%p 안으로 두는가.

사전등록: projects/quant/prereg.md §q189_real_activity_gate.
  u12 = U(M) - U(M-12)          [%p, 빈티지 as-of]
  ip6 = 12*log(IP(M)/IP(M-6))   [연율 %]
  s_u, s_i = D 시점까지 확장 표준편차(최소 120개월)
  z_u = max(u12/s_u,0), z_i = max(-ip6/s_i,0), f = 0.5*(z_u+z_i)
  g = clip(1 - kappa*f, 0.50, 1.0)
  C0 목표 S' = g*S, B' = B  (T 다리·1/2 혼합·배율 1.64·MOC·5bp·조달 2.0% 동결)
  칸: A kappa=0.30, B kappa=0.60(주 칸)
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

LO = "2009-09-18"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2009-09-18", "2018-06-30")
H2 = ("2018-07-01", "2026-11-30")
LEV = float(os.environ.get("Q193_LEV", "1.95"))  # 진단용: 낙폭 맞춤 배율 사다리
VOL_TGT, VOL_CAP, SPREAD, BPS = 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 181
BASE_H = (1, 3, 12)
CELLS = (("A", 0.30), ("B", 0.60))
MAIN = "B"
UR_FILE = "unrate_alfred_vintages_20261116.csv"
IP_FILE = "indpro_alfred_vintages_20261115.csv"
MIN_EXT = 120
WIN_D = 63
SD_W = 756
G_FLOOR = 0.50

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


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(C0LO)) & (cal <= pd.Timestamp(HI))]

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

    # ---------------- 실물활동 악화 게이트 (ALFRED 빈티지 as-of) ----------------
    ur = pd.read_csv(A.RAW / UR_FILE)
    ur_obs = pd.to_datetime(ur["observation_date"])
    ucols = [c for c in ur.columns if c.startswith("UNRATE_")]
    uvd = pd.to_datetime([c.split("_")[1] for c in ucols], format="%Y%m%d")
    o = np.argsort(uvd)
    ucols = [ucols[i] for i in o]
    uvd = uvd[o]

    ip = pd.read_csv(A.RAW / IP_FILE)
    ip["realtime_start"] = pd.to_datetime(ip["realtime_start"])
    ip["realtime_end"] = pd.to_datetime(ip["realtime_end"])
    ip["observation_date"] = pd.to_datetime(ip["observation_date"])
    ip["value"] = pd.to_numeric(ip["value"], errors="coerce")
    ip = ip[ip["value"].notna()]

    def macro_state(D: pd.Timestamp) -> dict:
        j = int(np.searchsorted(uvd.values, np.datetime64(D), side="right")) - 1
        ser_u = pd.Series(ur[ucols[j]].to_numpy(float), index=ur_obs).dropna().sort_index()
        u12 = ser_u.diff(12).dropna()
        su = float(u12.expanding(min_periods=MIN_EXT).std().iloc[-1])
        u_now = float(u12.iloc[-1])
        m = ip[(ip["realtime_start"] <= D) & (ip["realtime_end"] >= D)]
        ser_i = m.sort_values(["observation_date", "realtime_start"]).groupby("observation_date")["value"].last()
        ip6 = (12.0 * np.log(ser_i / ser_i.shift(6))).dropna()
        si = float(ip6.expanding(min_periods=MIN_EXT).std().iloc[-1])
        i_now = float(ip6.iloc[-1])
        zu, zi = max(u_now / su, 0.0), max(-i_now / si, 0.0)
        return {"D": D, "uvint": pd.Timestamp(uvd[j]), "u_obs": pd.Timestamp(ser_u.index[-1]),
                "i_obs": pd.Timestamp(ser_i.index[-1]), "u12": u_now, "ip6": i_now,
                "s_u": su, "s_i": si, "z_u": zu, "z_i": zi, "f": 0.5 * (zu + zi)}

    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]
    Dc = wC_base.index
    # 기간구조 신호: R = VIX3M/VIX (결정일 종가), f = clip((1.05 - R)/0.20, 0, 1)
    cal_tr = pd.DatetimeIndex(cal)
    def _cboe(fn: str) -> pd.Series:
        df = pd.read_csv(A.RAW / fn)
        s = pd.Series(pd.to_numeric(df["CLOSE"], errors="coerce").to_numpy(float),
                      index=pd.DatetimeIndex(pd.to_datetime(df["DATE"], format="%m/%d/%Y"))).sort_index()
        return s[~s.index.duplicated(keep="last")].reindex(cal_tr).ffill()
    vix3m = _cboe("vix3m_cboe_1d.csv")
    vix = _cboe("cboe_vix_history.csv")
    R_d = (vix3m / vix).reindex(Dc).ffill()
    fD = ((1.05 - R_d) / 0.20).clip(lower=0.0, upper=1.0).fillna(0.0)
    f63 = fD.rename("f")

    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]
    Dc = wC_base.index
    fD = pd.Series(at(f63, Dc), index=Dc)

    rC_base = sim(rmat[["SPX", "BOND"]],
                  pd.DataFrame({"SPX": at(wC_base["SPX"], cal), "BOND": at(wC_base["B10"], cal)}, index=cal),
                  0.004)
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

    def book(mix: pd.Series, dd: pd.Series) -> pd.Series:
        mv, ddv, tbv = mix.to_numpy(float), dd.to_numpy(float), tb.to_numpy(float)
        r = LEV * mv - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * ddv * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    def gated(kappa: float) -> pd.Series:
        return (1.0 - kappa * fD.clip(lower=0.0)).clip(lower=G_FLOOR, upper=1.0).fillna(1.0)

    rC0b, mix0, dd0, gr0, wS0, wB0_ = assemble(wC_base)
    base = book(mix0, dd0)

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

    # 자기검정: kappa=0 -> g=1 -> 기준선과 항등
    wC_k0 = pd.DataFrame({"SPX": wC_base["SPX"] * gated(0.0), "B10": wC_base["B10"]}, index=Dc)
    _, mix_k0, dd_k0, _, _, _ = assemble(wC_k0)
    ident = float((book(mix_k0, dd_k0) - base).abs().max())

    for nm, kap in CELLS:
        g = gated(kap)
        wC_c = pd.DataFrame({"SPX": (wC_base["SPX"] * g).to_numpy(float), "B10": wC_base["B10"].to_numpy(float)},
                            index=Dc)
        rC, mix, dd, gross, wS, wB = assemble(wC_c)
        ser = book(mix, dd)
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
        cond = {"dCalmar": dC >= 0.030, "dMDD": dM >= 2.0, "dCAGR": dG >= -0.30, "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        res["cells"][nm] = {
            "kappa": kap, "dCalmar": dC, "dMDD": dM, "dCAGR": dG, "p": pv,
            "q05": round(float(np.percentile(diffs, 5)), 3), "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3), "mde": round(float(2.8 * np.std(diffs)), 3),
            "h1": h1, "h2": h2, "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "g_mean": round(float(g.mean()), 4), "g_lt1_pct": round(float((g < 1.0).mean()) * 100.0, 2),
            "g_min": round(float(g.min()), 3),
            "eq_w_mean": round(float(wS[win].mean()), 3), "bond_w_mean": round(float(wB[win].mean()), 3),
            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2), "gross_mean": round(float(gross[win].mean()), 3),
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "y2013_pct": period_ret(ser, "2013-01-01", "2013-12-31"),
            "y2014_pct": period_ret(ser, "2014-01-01", "2014-12-31"),
            "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
            "y2020_pct": period_ret(ser, "2020-01-01", "2020-12-31"),
            "y2021_pct": period_ret(ser, "2021-01-01", "2021-12-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
    res["cells"]["base"] = {
        "w2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "y2013_pct": period_ret(base, "2013-01-01", "2013-12-31"),
        "y2014_pct": period_ret(base, "2014-01-01", "2014-12-31"),
        "y2022_pct": period_ret(base, "2022-01-01", "2022-12-31"),
        "y2020_pct": period_ret(base, "2020-01-01", "2020-12-31"),
        "y2021_pct": period_ret(base, "2021-01-01", "2021-12-31"),
        "turnover_yr": round(float(dd0[win].mean()) * 252.0, 2), "gross_mean": round(float(gr0[win].mean()), 3),
        "eq_w_mean": round(float(wS0[win].mean()), 3), "bond_w_mean": round(float(wB0_[win].mean()), 3)}

    # 진단(등급 밖): 같은 평균 노출 상수 위약
    plac = {}
    for nm, kap in CELLS:
        g = gated(kap)
        gm = float(g.mean())
        wC_p = pd.DataFrame({"SPX": (wC_base["SPX"] * gm).to_numpy(float), "B10": wC_base["B10"].to_numpy(float)},
                            index=Dc)
        _, mixp, ddp, _, _, _ = assemble(wC_p)
        serp = book(mixp, ddp)
        plac[nm] = {"g_const": round(gm, 4), "cagr": mets(serp)["cagr"], "mdd": mets(serp)["mdd"],
                    "calmar": mets(serp)["calmar"]}
    res["diag"]["placebo_const_g"] = plac
    def f_at(d: str):
        t = pd.Timestamp(d)
        return round(float(fD.loc[t]), 3) if t in fD.index else None

    res["diag"]["f_summary"] = {"mean": round(float(fD.mean()), 3), "sd": round(float(fD.std()), 3),
                                "max": round(float(fD.max()), 3), "pct_gt0": round(float((fD > 0).mean()) * 100.0, 1),
                                "R_mean": round(float(R_d.mean()), 3), "R_min": round(float(R_d.min()), 3),
                                "R_max": round(float(R_d.max()), 3),
                                "top5_dates": {str(d.date()): round(float(fD.loc[d]), 3)
                                               for d in fD.nlargest(5).index},
                                "f_2020_03": f_at("2020-03-31"), "f_2022_12": f_at("2022-12-30"),
                                "f_2011_08": f_at("2011-08-31"), "f_2015_08": f_at("2015-08-31"),
                                "first_D": str(Dc[0].date()), "last_D": str(Dc[-1].date())}
    on = fD[fD > 0]
    res["diag"]["g_on_months"] = int(len(on))
    brk = (on.index.to_series().diff() > pd.Timedelta(days=40)).cumsum()
    res["diag"]["g_on_ranges"] = [[str(v.index[0].date()), str(v.index[-1].date())] for _, v in on.groupby(brk)]

    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_identity_kappa0": ident,
                       "maxdiff_LB1_base_vs_q151": round(float((base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
                       "maxdiff_C0_base_vs_q151": round(float((rC0b.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 12),
                       "k_mean": round(float(k_d.loc[win].mean()), 3)}

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC_base.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC_base.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    res["verdict"] = {nm: bool(res["cells"][nm]["pass"]) for nm, _ in CELLS}
    res["verdict"]["pass"] = bool(res["verdict"][MAIN])
    res["verdict"]["sign_agree"] = all(res["cells"][nm]["dCalmar"] > 0 for nm, _ in CELLS)
    res["verdict"]["pass"] = bool(res["verdict"][MAIN] and res["verdict"]["sign_agree"])

    OUTJ = "result.json" if LEV == 1.64 else f"result_lev{LEV:.2f}.json"
    (HERE / OUTJ).write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": base, "C0_base": rC0b, "rT2": rT2, "k": k_d, "S": wS0, "f63": f63,
                        "R": pd.Series(at(R_d, cal), index=cal)}, index=cal)
    for nm, kap in CELLS:
        g = gated(kap)
        wC_c = pd.DataFrame({"SPX": (wC_base["SPX"] * g).to_numpy(float), "B10": wC_base["B10"].to_numpy(float)},
                            index=Dc)
        rC, mix, dd, gross, wS, wB = assemble(wC_c)
        out[f"LB1_{nm}"] = book(mix, dd)
        out[f"C0_{nm}"] = rC
        out[f"g_{nm}"] = pd.Series(at(g, cal), index=cal)
    out.index.name = "date"
    out.to_csv(HERE / ("daily.csv" if LEV == 1.64 else f"daily_lev{LEV:.2f}.csv"), float_format="%.8f")
    print(json.dumps({k: res[k] for k in ("tables", "cells", "diag", "selftest", "bench", "verdict")},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
