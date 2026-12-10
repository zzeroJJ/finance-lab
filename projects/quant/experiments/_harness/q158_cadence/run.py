#!/usr/bin/env python3
"""q158 — C0 결정 주기를 월 1회에서 주 1회·일 1회로 올리면(월말 스냅 없음) LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q158_cadence.
  f_t = ln(P_t / S_t), S_t = (직전 11개 월말 종가 + 오늘 종가 P_t)/12   (q151과 같은 식)
  g_D = clip(1 + f_D/0.04, 0, 1) 을 결정일 D 에서만 계산하고 다음 결정일까지 유지한다.
  주식 목표 = 월간 S × g(유지값), 채권 목표 = 월간 B 그대로. 월말 스냅 없음.
  칸: W = 각 ISO 주 마지막 거래일 종가, D = 매 거래일 종가. 기준 = 월간(스냅, g≡1).
그 밖의 규칙(인플레·EY·F1·B1 재진입·F2 평활·T 다리·k·배율 1.64·MOC·5bp·조달 T-bill+2.0%) 동결.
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

LO_WARM = "1988-01-04"
LO = "2004-01-02"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
RAMP = 0.04
RAMP_SENS = 0.02
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 158
BASE_H = (1, 3, 12)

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
    mdd_trough = dd.idxmin()
    mdd_peak = eq.loc[:mdd_trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(mdd_peak.date()), "mdd_trough": str(mdd_trough.date())}


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd) if dd < 0 else float("nan")


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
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
        """tgt 행 날짜의 종가에 목표로 체결, 그 사이는 보유 드리프트."""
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

    # ---------------- C0 월간 목표 (기준) ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    mview, _ = A.monthly_view(0)
    c0t = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)

    # ---------------- 일별 12개월 SMA (q151과 같은 식) ----------------
    me_px = spx_px.reindex(Dm).to_numpy(float)
    per = pd.PeriodIndex(cal, freq="M")
    me_per = pd.PeriodIndex(Dm, freq="M")
    pos_of_per = pd.Series(np.arange(len(me_per)), index=me_per)
    j_of_day = pos_of_per.reindex(per).to_numpy()
    cum = np.concatenate([[0.0], np.cumsum(me_px)])
    P = spx_px.to_numpy(float)
    SMA = np.full(n, np.nan)
    for i in range(n):
        j = j_of_day[i]
        if not np.isfinite(j) or j < 11:
            continue
        j = int(j)
        SMA[i] = (cum[j] - cum[j - 11] + P[i]) / 12.0
    with np.errstate(invalid="ignore", divide="ignore"):
        f = np.log(P / SMA)
    g_d = np.clip(1.0 + f / RAMP, 0.0, 1.0)
    g_d[~np.isfinite(g_d)] = 1.0
    g_s = np.clip(1.0 + f / RAMP_SENS, 0.0, 1.0)
    g_s[~np.isfinite(g_s)] = 1.0

    g_daily = pd.Series(g_d, index=cal)
    # 주간 결정일: 각 ISO 주(연-주)의 마지막 거래일
    iso = pd.Series(cal, index=cal).groupby([cal.isocalendar().year.values,
                                             cal.isocalendar().week.values]).last()
    Dweek = pd.DatetimeIndex(iso.to_numpy())
    g_week = g_daily.reindex(Dweek).reindex(cal).ffill().fillna(1.0)

    c0_base = pd.DataFrame({"SPX": base_S.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    c0_w = pd.DataFrame({"SPX": base_S.to_numpy() * g_week.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    c0_d = pd.DataFrame({"SPX": base_S.to_numpy() * g_daily.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    c0_s = pd.DataFrame({"SPX": base_S.to_numpy() * g_s, "B10": base_B.to_numpy()}, index=cal)

    def dated(df: pd.DataFrame) -> pd.DataFrame:
        chg = df.diff().abs().sum(axis=1).fillna(0.0) > 1e-12
        take = chg | df.index.isin(wC.index)
        return df[take]

    tgt_base = c0_base.reindex(wC.index)
    tgt_w, tgt_d, tgt_s = dated(c0_w), dated(c0_d), dated(c0_s)
    rC_base = sim(rmat[["SPX", "BOND"]], tgt_base.rename(columns={"B10": "BOND"}), 0.004)
    rC_w = sim(rmat[["SPX", "BOND"]], tgt_w.rename(columns={"B10": "BOND"}), 0.004)
    rC_d = sim(rmat[["SPX", "BOND"]], tgt_d.rename(columns={"B10": "BOND"}), 0.004)
    rC_s = sim(rmat[["SPX", "BOND"]], tgt_s.rename(columns={"B10": "BOND"}), 0.004)

    # ---------------- T 다리 (q151 판) ----------------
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

    # ---------------- LB1 조립 ----------------
    def lb1(rC: pd.Series, c0df: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
        c0as = pd.DataFrame({"SPX": at(c0df["SPX"], cal), "BOND": at(c0df["B10"], cal)}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * (c0as[a].to_numpy() if a in ("SPX", "BOND") else 0.0)
                          + 0.5 * kk * at(wT_m[a], cal) for a in ASSETS_T}, index=cal)
        d = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC + 0.5 * rT2
        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), d, W

    lb1_base, to_base, Wb = lb1(rC_base, c0_base)
    lb1_w, to_w, Ww = lb1(rC_w, c0_w)
    lb1_d, to_d, Wd = lb1(rC_d, c0_d)
    lb1_s, to_s, _ = lb1(rC_s, c0_s)

    res: dict = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    tab = {"LB1_base": mets(lb1_base), "LB1_weekly": mets(lb1_w), "LB1_daily": mets(lb1_d),
           "C0_base": mets(rC_base, C0LO), "C0_weekly": mets(rC_w, C0LO), "C0_daily": mets(rC_d, C0LO)}
    res["tables"] = tab
    b = tab["LB1_base"]

    x = lb1_base[(lb1_base.index >= LO) & (lb1_base.index <= HI)].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)

    for name, ser, tov in (("weekly", lb1_w, to_w), ("daily", lb1_d, to_d)):
        o = tab[f"LB1_{name}"]
        y = ser[(ser.index >= LO) & (ser.index <= HI)].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["calmar"] - mets(lb1_base, *H1)["calmar"], 3)
        h2 = round(mets(ser, *H2)["calmar"] - mets(lb1_base, *H2)["calmar"], 3)
        cond = {"dCalmar": round(o["calmar"] - b["calmar"], 3) >= 0.030,
                "dMDD": round(o["mdd"] - b["mdd"], 2) >= 2.0,
                "dCAGR": round(o["cagr"] - b["cagr"], 2) >= -0.50,
                "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        w15 = (ser.index >= pd.Timestamp("2015-08-19")) & (ser.index <= pd.Timestamp("2015-08-25"))
        yr_o = (1.0 + ser[ser.index >= LO]).groupby(ser[ser.index >= LO].index.year).prod() - 1.0
        yr_b = (1.0 + lb1_base[lb1_base.index >= LO]).groupby(lb1_base[lb1_base.index >= LO].index.year).prod() - 1.0
        w22 = (ser.index >= pd.Timestamp("2021-11-25")) & (ser.index <= pd.Timestamp("2023-02-24"))
        res["cells"][name] = {
            "dCalmar": round(o["calmar"] - b["calmar"], 3),
            "dMDD": round(o["mdd"] - b["mdd"], 2),
            "dCAGR": round(o["cagr"] - b["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "h1": h1, "h2": h2,
            "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "turnover_yr": round(float(tov[tov.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
            "w2015_08_pct": round(float(((1 + ser[w15]).prod() - 1) * 100), 2),
            "slow_2021_11_2023_02_pct": round(float(((1 + ser[w22]).prod() - 1) * 100), 2),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }
    m15 = (lb1_base.index >= pd.Timestamp("2015-08-19")) & (lb1_base.index <= pd.Timestamp("2015-08-25"))
    m22 = (lb1_base.index >= pd.Timestamp("2021-11-25")) & (lb1_base.index <= pd.Timestamp("2023-02-24"))
    res["cells"]["base"] = {
        "turnover_yr": round(float(to_base[to_base.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
        "w2015_08_pct": round(float(((1 + lb1_base[m15]).prod() - 1) * 100), 2),
        "slow_2021_11_2023_02_pct": round(float(((1 + lb1_base[m22]).prod() - 1) * 100), 2)}

    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    for name, gs in (("weekly", g_week), ("daily", g_daily)):
        gw = gs.reindex(win)
        act = gw < 1.0 - 1e-12
        res["diag"][name] = {"days_g_lt1_pct": round(float(act.mean()) * 100.0, 1),
                             "mean_g": round(float(gw.mean()), 4),
                             "mean_g_when_lt1": round(float(gw[act].mean()), 4) if act.any() else None,
                             "act_pct_by_year": {int(k): float(v) for k, v in
                                                 pd.Series(act.to_numpy(), index=win).groupby(win.year).mean().round(3).items()}}
    res["diag"]["n_week_decisions"] = int(len(Dweek[(Dweek >= pd.Timestamp(LO)) & (Dweek <= pd.Timestamp(HI))]))
    res["diag"]["k_mean"] = round(float(k_d.loc[win].mean()), 3)

    sb = mets(lb1_s)
    res["sens_ramp002_weekly"] = {"LB1": sb, "dCalmar_vs_base": round(sb["calmar"] - b["calmar"], 3),
                                  "dMDD_vs_base": round(sb["mdd"] - b["mdd"], 2),
                                  "dCAGR_vs_base": round(sb["cagr"] - b["cagr"], 2)}

    # 자기검정
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q147_exec_lag/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb1_base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_base_vs_q147L0": round(float((lb1_base.loc[j] - ref.loc[j, "LB1_L0"]).abs().max()), 10),
                       "maxdiff_C0_base_vs_q147L0": round(float((rC_base.loc[j] - ref.loc[j, "C0_L0"]).abs().max()), 10),
                       "month_end_days_g_lt1_pct": round(float((g_week.reindex(wC.index) < 1.0 - 1e-12).mean()) * 100.0, 1)}

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    res["verdict"] = {"weekly": res["cells"]["weekly"]["pass"], "daily": res["cells"]["daily"]["pass"],
                      "pass": res["cells"]["weekly"]["pass"] or res["cells"]["daily"]["pass"]}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": lb1_base, "LB1_weekly": lb1_w, "LB1_daily": lb1_d,
                        "C0_base": rC_base, "C0_weekly": rC_w, "C0_daily": rC_d,
                        "rT2": rT2, "k": k_d, "g_week": g_week, "g_daily": g_daily,
                        "to_base": to_base, "to_weekly": to_w, "to_daily": to_d}, index=cal)
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
