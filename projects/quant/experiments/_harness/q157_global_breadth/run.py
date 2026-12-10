#!/usr/bin/env python3
"""q157 — 세계 15개 지수 12개월 추세 폭(breadth)으로 C0 주식 노출을 연속 축소하면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q157_global_breadth (커밋 d49fbba).
  f_t = b_t = (1/15) Σ 1[r_i^(12m) > 0], 미국 밖 15지수(ftse gdaxi fchi aex ibex ssmi axjo gsptse n225 ks11 bsesn twii hsi sti bvsp).
  m_t = clip(b_t / 0.60, 0, 1), 한 달 지연해 다음 달 C0 주식 가중에 곱하고 줄인 몫은 현금.
  나머지는 동결: T 다리 5자산·지평 {1,3,12}·역변동 가중·k=clip(0.08/36개월 vol,0,3)·혼합 1/2·배율 1.64·MOC·5bp·조달 2.0%.
창: 판정 LB1 1.64배 2004-01-02~2026-11-30. 보조 C0 1배 1988-01-04~2026-11-30.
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
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 157
BASE_H = (1, 3, 12)
IDX = ("ftse", "gdaxi", "fchi", "aex", "ibex", "ssmi", "axjo",
       "gsptse", "n225", "ks11", "bsesn", "twii", "hsi", "sti", "bvsp")
THR = 0.60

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


def load_index(fn: str) -> pd.Series:
    d = pd.read_csv(A.RAW / "e307_idx15_20261113" / f"{fn}.csv")
    d.columns = [c.strip().lower() for c in d.columns]
    d["date"] = pd.to_datetime(d["date"])
    s = pd.to_numeric(d.set_index("date")["close"], errors="coerce").dropna().sort_index()
    s = s[~s.index.duplicated(keep="last")]
    return s[s > 0]


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    n = len(cal)

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxp_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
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

    # ---------------- C0 월간 목표 ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    m_, _ = A.monthly_view(0)
    c0t = A.c0_targets(m_).dropna(subset=["S", "B"])
    DD = pd.DatetimeIndex(c0t["D"])
    S_w = pd.Series(c0t["S"].to_numpy(float), index=DD)
    B_w = pd.Series(c0t["B"].to_numpy(float), index=DD)
    keep = ~DD.duplicated(keep="last")
    S_w, B_w = S_w[keep], B_w[keep]

    # ---------------- 세계 추세 폭 ----------------
    ix = {k: load_index(k) for k in IDX}
    sign = pd.DataFrame({k: (at(ix[k], S_w.index) / at(ix[k], S_w.index - pd.DateOffset(months=12)) - 1.0) > 0
                         for k in IDX}, index=S_w.index)
    have = pd.DataFrame({k: np.isfinite(at(ix[k], S_w.index) / at(ix[k], S_w.index - pd.DateOffset(months=12)))
                         for k in IDX}, index=S_w.index)
    b = (sign & have).sum(axis=1) / have.sum(axis=1).replace(0, np.nan)
    b = b.astype(float)
    m_br = (b / THR).clip(lower=0.0, upper=1.0)
    m_app = m_br.shift(1).fillna(1.0)          # 한 달 지연, 워밍업은 1

    def c0_frame(mult: pd.Series) -> pd.DataFrame:
        f = pd.DataFrame(0.0, index=S_w.index, columns=list(ASSETS_T))
        f["SPX"] = S_w.to_numpy(float) * mult.reindex(S_w.index).fillna(1.0).to_numpy(float)
        f["BOND"] = B_w.to_numpy(float)
        return f

    c0df = c0_frame(m_app)
    c0df_base = c0_frame(pd.Series(1.0, index=S_w.index))
    rC0_b = sim(rmat, c0df_base, 0.004)
    rC0 = sim(rmat, c0df, 0.004)

    # ---------------- T 다리 ----------------
    tb_px = (1.0 + tb).cumprod()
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
                fin_ = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin_
                cc[a] += fin_.astype(int)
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

    W = 36
    sig = tex.rolling(W, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)

    def book(c0_series: pd.Series, c0_targets: pd.DataFrame) -> pd.Series:
        c0as = pd.DataFrame({a: at(c0_targets[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        Wdf = pd.DataFrame({a: 0.5 * c0as[a].to_numpy() + 0.5 * kk * at(wT_m[a], cal) for a in ASSETS_T},
                           index=cal)
        d = Wdf.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * c0_series.reindex(cal).fillna(0.0) + 0.5 * rT2
        rs = (LEV * mix.to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), d

    lb1, turn = book(rC0, c0df)
    lb1_base, turn_b = book(rC0_b, c0df_base)

    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    res: dict = {"window": [LO, HI], "cells": {}, "grid": {}, "tables": {}, "diag": {}}
    res["tables"]["LB1_base"] = mets(lb1_base)
    res["tables"]["LB1_breadth"] = mets(lb1)
    res["tables"]["C0_1x_base"] = mets(rC0_b, C0LO)
    res["tables"]["C0_1x_breadth"] = mets(rC0, C0LO)
    res["tables"]["C0_breadth_in_window"] = mets(rC0, LO)

    x = lb1_base[(lb1_base.index >= LO) & (lb1_base.index <= HI)].to_numpy(float)
    y = lb1[(lb1.index >= LO) & (lb1.index <= HI)].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    bidx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    diffs = np.empty(B_BOOT)
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = bidx[pick].ravel()
        diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
    pv = float((diffs <= 0).mean())
    ob, obb = res["tables"]["LB1_breadth"], res["tables"]["LB1_base"]
    h1 = round(mets(lb1, *H1)["calmar"] - mets(lb1_base, *H1)["calmar"], 3)
    h2 = round(mets(lb1, *H2)["calmar"] - mets(lb1_base, *H2)["calmar"], 3)
    cond = {"dCalmar": round(ob["calmar"] - obb["calmar"], 3) >= 0.030,
            "dMDD": round(ob["mdd"] - obb["mdd"], 2) >= 2.0,
            "dCAGR": round(ob["cagr"] - obb["cagr"], 2) >= -0.50,
            "p": pv <= 0.10,
            "halves": (h1 > 0) and (h2 > 0)}
    res["grid"]["breadth_0.60"] = {
        "dCalmar": round(ob["calmar"] - obb["calmar"], 3),
        "dMDD": round(ob["mdd"] - obb["mdd"], 2),
        "dCAGR": round(ob["cagr"] - obb["cagr"], 2),
        "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
        "q50": round(float(np.percentile(diffs, 50)), 3),
        "q95": round(float(np.percentile(diffs, 95)), 3),
        "h1": h1, "h2": h2, "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
        "turnover_yr": round(float(turn.loc[win].mean()) * 252.0, 2),
        "turnover_base_yr": round(float(turn_b.loc[win].mean()) * 252.0, 2)}

    # 진단(등급 밖)
    diag_cells = {}
    for label, thr in (("thr0.50", 0.50), ("thr0.75", 0.75)):
        mm = (b / thr).clip(lower=0.0, upper=1.0).shift(1).fillna(1.0)
        cdf = c0_frame(mm)
        r_c0 = sim(rmat, cdf, 0.004)
        s_, _ = book(r_c0, cdf)
        diag_cells[label] = mets(s_)
        diag_cells[label]["dCalmar"] = round(diag_cells[label]["calmar"] - obb["calmar"], 3)
    # SPX 포함 16지수
    spx_in = (at(spx_px, S_w.index) / at(spx_px, S_w.index - pd.DateOffset(months=12)) - 1.0) > 0
    b16 = (b * have.sum(axis=1) + spx_in.astype(float)) / (have.sum(axis=1) + 1.0)
    mm16 = (b16 / THR).clip(lower=0.0, upper=1.0).shift(1).fillna(1.0)
    cdf16 = c0_frame(mm16)
    r16 = sim(rmat, cdf16, 0.004)
    s16, _ = book(r16, cdf16)
    diag_cells["with_spx_16"] = mets(s16)
    diag_cells["with_spx_16"]["dCalmar"] = round(diag_cells["with_spx_16"]["calmar"] - obb["calmar"], 3)
    res["diag"]["variants"] = diag_cells

    wmask = (m_app.index >= pd.Timestamp(LO)) & (m_app.index <= pd.Timestamp(HI))
    res["diag"]["m"] = {
        "mean": round(float(m_app[wmask].mean()), 3),
        "below1_pct": round(float((m_app[wmask] < 1 - 1e-9).mean()) * 100.0, 1),
        "full_months_pct": round(float((m_app[wmask] >= 1 - 1e-9).mean()) * 100.0, 1),
        "zero_months": int((m_app[wmask] <= 1e-9).sum()),
        "b_mean": round(float(b[wmask].mean()), 3),
        "b_sd": round(float(b[wmask].std()), 3),
        "b_min": round(float(b[wmask].min()), 3)}
    res["diag"]["m_by_year"] = {y: round(float(m_app.loc[(m_app.index >= f"{y}-01-01") &
                                                         (m_app.index <= f"{y}-12-31")].mean()), 3)
                                for y in range(2004, 2027)}
    res["diag"]["b_by_year"] = {y: round(float(b.loc[(b.index >= f"{y}-01-01") &
                                                     (b.index <= f"{y}-12-31")].mean()), 3)
                                for y in range(2004, 2027)}

    def yr(s):
        t = s[s.index >= LO]
        return ((1.0 + t).groupby(t.index.year).prod() - 1.0) * 100.0

    yb, yc, ybr = yr(lb1_base), yr(lb1), yr(rC0)
    res["diag"]["year_pct"] = {int(i): {"base": round(float(yb[i]), 1), "breadth": round(float(yc[i]), 1),
                                        "diff": round(float(yc[i] - yb[i]), 1),
                                        "C0_breadth": round(float(ybr[i]), 1)} for i in yb.index}

    def win5(w0, w1):
        w = (lb1.index >= pd.Timestamp(w0)) & (lb1.index <= pd.Timestamp(w1))
        wb = (lb1_base.index >= pd.Timestamp(w0)) & (lb1_base.index <= pd.Timestamp(w1))
        return {"base": round(float(((1 + lb1_base[wb]).prod() - 1) * 100), 2),
                "breadth": round(float(((1 + lb1[w]).prod() - 1) * 100), 2)}

    res["diag"]["episodes"] = {k: win5(*v) for k, v in {
        "2015-08": ("2015-08-17", "2015-08-25"), "2020-02": ("2020-02-19", "2020-03-23"),
        "2021-11-25_2023-02-24": ("2021-11-25", "2023-02-24"),
        "2022": ("2022-01-01", "2022-12-31"), "2023Q1": ("2023-02-01", "2023-03-31")}.items()}

    # 자기검정
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb1_base.index.intersection(ref.index)
    jr = rC0_b.index.intersection(ref.index)
    # 합성 15지수 폭 검정: 9개 상승·6개 하락 가짜 지수를 만들었을 때 b가 0.60인지
    fake = {}
    for k_, up in zip(IDX, [1] * 9 + [0] * 6):
        dd_ = pd.date_range("2000-01-31", "2026-11-30", freq="ME")
        lvl = 100.0 * (1.01 ** np.arange(len(dd_))) if up else 100.0 * (0.99 ** np.arange(len(dd_)))
        fake[k_] = pd.Series(lvl, index=dd_)
    fb = pd.DataFrame({k_: (at(fake[k_], S_w.index) / at(fake[k_], S_w.index - pd.DateOffset(months=12)) - 1.0) > 0
                       for k_ in IDX}, index=S_w.index).mean(axis=1)
    res["selftest"] = {
        "n_overlap": int(len(j)),
        "maxdiff_base_vs_q151": float((lb1_base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()),
        "maxdiff_C0base_vs_q151": float((rC0_b.loc[jr] - ref.loc[jr, "C0_base"]).abs().max()),
        "expected": "15.03/-25.61/0.587",
        "synth_breadth": round(float(fb.tail(12).mean()), 4),
        "synth_note": "가짜 15지수 중 9개 상승·6개 하락 → b 0.60"}

    wB0 = pd.DataFrame({"SPX": 1.0}, index=S_w.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=S_w.index)
    res["bench"] = {"B0": mets(sim(rmat, wB0)), "B1": mets(sim(rmat, wB1))}
    res["verdict"] = {"pass": res["grid"]["breadth_0.60"]["pass"],
                      "note": "단일 칸. 미달이면 세계 추세 폭 게이트 축을 닫는다."}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": lb1_base, "LB1_breadth": lb1, "C0_base": rC0_b,
                        "C0_breadth": rC0, "m": m_app.reindex(cal).ffill(),
                        "b": b.reindex(cal).ffill(), "k": k_d}, index=cal)
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps({k: res[k] for k in ("tables", "grid", "selftest", "verdict", "diag")},
                     ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
