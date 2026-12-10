#!/usr/bin/env python3
"""q173 — T 다리 자산 유니버스를 5개에서 7·10개로 넓히면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q173_tleg_universe (`bec3831`).
  기준선 U5 = SPX·BOND·GOLD·COM·USD
  U7  = U5 + SILVER(si_f 연속물) + NG(DHHNGSP 현물)
  U10 = U5 + FX 5쌍(EUR·JPY·GBP·CHF·CAD)
동결: f({1,3,12} 부호), w = f*(inv12/Σinv12), k = clip(0.08/σ36, 0, 3) 한 달 지연,
혼합 1/2, 배율 1.64, MOC(C0_EXE_LAG=0), 회전 5bp, 조달 T-bill+2.0%.
판정 창 2004-01-02~2026-10-20 (NG·FX 원자료 끝), 기준선도 같은 창.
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
HI = "2026-10-20"          # 판정 창 끝
HI_SERIES = "2026-11-30"   # 곡선 계산 끝(항등 점검용)
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-10-20")
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
BASE_ASSETS = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 173

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI_SERIES
os.environ["C0_LIVE_TAIL"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

FX = {"EUR": ("dexuseu_fred_1d.csv", "DEXUSEU", +1),
      "JPY": ("dexjpus_fred_1d.csv", "DEXJPUS", -1),
      "GBP": ("dexusuk_fred_1d.csv", "DEXUSUK", +1),
      "CHF": ("dexszus_fred_1d.csv", "DEXSZUS", -1),
      "CAD": ("dexcaus_fred_1d.csv", "DEXCAUS", -1)}


def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    ex = y - y.mean() * 0.0
    sd = float(y.std(ddof=1))
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "calmar": round(cagr / abs(mdd), 3) if mdd != 0 else None,
            "sharpe": round(float(y.mean() / sd * np.sqrt(252.0)), 3) if sd else None,
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cagr_of(z) / abs(dd)


def load_fx(name: str) -> pd.Series:
    fn, col, sign = FX[name]
    d = pd.read_csv(A.RAW / fn)
    s = pd.Series(pd.to_numeric(d[col], errors="coerce").to_numpy(float),
                  index=pd.to_datetime(d["observation_date"]))
    s = s[~s.index.duplicated(keep="last")].sort_index().dropna()
    return s if sign > 0 else 1.0 / s


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI_SERIES))]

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
    sil_px = S.price("si_f_yahoo_1d.csv").reindex(cal).ffill()
    ngd = pd.read_csv(A.RAW / "dhhngsp_fred_1d.csv")
    ng = pd.Series(pd.to_numeric(ngd["DHHNGSP"], errors="coerce").to_numpy(float),
                   index=pd.to_datetime(ngd["observation_date"]))
    ng = ng[~ng.index.duplicated(keep="last")].sort_index().dropna()
    ng_px = ng.reindex(cal).ffill()

    PX = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px,
          "SILVER": sil_px, "NG": ng_px}
    for k, v in FX.items():
        PX[k] = load_fx(k).reindex(cal).ffill()

    tb_d = tb

    def at(p: pd.Series, dates) -> np.ndarray:
        idx = p.index.to_numpy()
        pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
        out = np.full(len(pos), np.nan)
        ok = pos >= 0
        out[ok] = p.to_numpy(float)[pos[ok]]
        return out

    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]

    def build(assets) -> dict:
        px = {a: PX[a] for a in assets}
        rd = {a: (r_spx if a == "SPX" else r_b10 if a == "BOND" else px[a].pct_change().fillna(0.0))
              for a in assets}
        rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in assets}, index=cal)
        return {"assets": list(assets), "px": px, "rd": rd, "rmat": rmat}

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, fin: float) -> pd.Series:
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

    tb_x = at(tb_px, Dm)
    tbx_m = tb_x
    tbv = tb.to_numpy(float)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))

    C0T = A.c0_targets(A.monthly_view(0)[0]).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": C0T["S"].to_numpy(float), "B10": C0T["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(C0T["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    S_d = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    B_d = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
    tgtC = pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(wC.index)
    rmat_c = pd.DataFrame({"SPX": r_spx.to_numpy(), "BOND": r_b10.to_numpy()}, index=cal)
    rC = sim(rmat_c, tgtC, 0.004)

    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=pd.DatetimeIndex(C0T["D"]))
    b1 = sim(pd.DataFrame({"SPX": r_spx.to_numpy(), "BOND": r_b10.to_numpy()}, index=cal),
             tgt_b1, 0.0)

    def run_cell(name: str, assets) -> dict:
        cfg = build(assets)
        rmat, px = cfg["rmat"], cfg["px"]
        # 월별 12개월 수익(초과: SPX·BOND·GOLD)
        p1 = pd.DataFrame(index=Dm)
        for a in assets:
            x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
            if a in EXC:
                x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
            p1[a] = x
        inv12 = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
        rat = inv12.div(inv12.sum(axis=1), axis=0)

        ff = pd.DataFrame(0.0, index=Dm, columns=list(assets))
        cc = pd.DataFrame(0, index=Dm, columns=list(assets))
        for hh in HS_BASE:
            base_d = Dm - pd.DateOffset(months=hh)
            for a in assets:
                r_h = at(px[a], Dm) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx_m / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        ss = (ff / cc.replace(0, np.nan)).fillna(0.0)
        Wt = (ss * rat).fillna(0.0)

        raw = sim(rmat, Wt, 0.0)
        rT, kk = scale(raw)
        wT = pd.DataFrame({a: at(Wt[a], cal) for a in assets}, index=cal).fillna(0.0)

        w_d = pd.DataFrame({a: 0.5 * (S_d.to_numpy() if a == "SPX" else B_d.to_numpy() if a == "BOND" else 0.0)
                            + 0.5 * kk.to_numpy() * wT[a].to_numpy() for a in assets}, index=cal)
        dd = w_d.diff().abs().sum(axis=1).fillna(0.0)
        w_leg = w_d.sum(axis=1).to_numpy()
        mix = (0.5 * rC + 0.5 * rT).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd.to_numpy(float) * BPS / 1e4
        series = pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)
        return {"series": series, "raw": raw, "k": kk, "wT": wT, "dd": dd,
                "gross": w_d.abs().sum(axis=1), "rT": rT, "assets": list(assets)}

    cells = {"U5": run_cell("U5", BASE_ASSETS),
             "U7": run_cell("U7", BASE_ASSETS + ("SILVER", "NG")),
             "U10": run_cell("U10", BASE_ASSETS + tuple(FX.keys()))}

    base = cells["U5"]["series"]
    b = mets(base)
    b_full = mets(base, LO, HI_SERIES)

    x = base[(base.index >= LO) & (base.index <= HI)]
    def rebuild(name: str, kd: pd.Series) -> pd.Series:
        c = cells[name]
        assets = c["assets"]
        w_d = pd.DataFrame({a: 0.5 * (S_d.to_numpy() if a == "SPX" else B_d.to_numpy() if a == "BOND" else 0.0)
                            + 0.5 * kd.to_numpy() * c["wT"][a].to_numpy() for a in assets}, index=cal)
        dd_ = w_d.diff().abs().sum(axis=1).fillna(0.0)
        mix_ = (0.5 * rC + 0.5 * (tb + kd * (c["raw"].reindex(cal).fillna(0.0) - tb))).reindex(cal).fillna(0.0)
        r_ = LEV * mix_.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * dd_.to_numpy(float) * BPS / 1e4
        return pd.Series(np.where(1.0 + r_ > 0, r_, -0.999), index=cal)

    def boot_p(y: pd.Series):
        a = x.to_numpy(float)
        z = y[(y.index >= LO) & (y.index <= HI)].to_numpy(float)
        nb = len(a) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        rng = np.random.default_rng(SEED)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(z[sel]) - calmar_of(a[sel])
        return float((diffs <= 0).mean()), diffs

    res: dict = {"window": [LO, HI], "series_end": HI_SERIES, "cells": {}, "diag": {}}
    res["diag"]["base_U5_window"] = b
    res["diag"]["base_U5_1130"] = b_full
    res["diag"]["C0_base_1988"] = mets(rC, C0LO, HI)
    res["diag"]["C0_base_window"] = mets(rC)
    res["diag"]["B0"] = mets(r_spx)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(cells["U5"]["k"][win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(cells["U5"]["dd"][win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(cells["U5"]["gross"][win].mean()), 3)
    res["diag"]["tleg_U5"] = mets(cells["U5"]["rT"])

    h1b = mets(base, *H1)
    h2b = mets(base, *H2)
    for name in ("U7", "U10"):
        c = cells[name]
        o = mets(c["series"])
        h1 = mets(c["series"], *H1)
        h2 = mets(c["series"], *H2)
        p, diffs = boot_p(c["series"])
        lo5, md50, hi95 = np.percentile(diffs, [5, 50, 95])
        keep = (diffs >= lo5) & (diffs <= hi95)
        leg = mets(c["rT"])
        wm = c["wT"][win].mean()
        res["cells"][name] = {
            "assets": c["assets"], "mets": o,
            "d_cagr": round(o["cagr"] - b["cagr"], 2),
            "d_mdd": round(o["mdd"] - b["mdd"], 2),
            "d_calmar": round(o["calmar"] - b["calmar"], 3),
            "halves": {"d_calmar_h1": round(h1["calmar"] - h1b["calmar"], 3),
                       "d_calmar_h2": round(h2["calmar"] - h2b["calmar"], 3),
                       "h1": h1, "h2": h2},
            "p": round(p, 4),
            "mde": round(float(2.8 * diffs.std()), 4),
            "boot_pct": [round(float(lo5), 3), round(float(md50), 3), round(float(hi95), 3)],
            "mde_trim": round(float(2.8 * diffs[keep].std()), 4),
            "tleg": leg,
            "k_mean": round(float(c["k"][win].mean()), 3),
            "gross_mean": round(float(c["gross"][win].mean()), 3),
            "turnover_yr": round(float(c["dd"][win].mean()) * 252.0, 2),
            "w_mean": {a: round(float(wm[a]), 4) for a in c["assets"]},
        }
    yb = {}
    for a in ("U5", "U7", "U10"):
        s_ = cells[a]["series"].loc[LO:HI]
        y = (1.0 + s_).groupby(s_.index.year).prod() - 1.0
        yb[a] = {int(k): round(float(v) * 100.0, 2) for k, v in y.items()}
    res["diag"]["year_diffs"] = {a: {k: round(v - yb["U5"][k], 2) for k, v in yb[a].items()}
                                 for a in ("U7", "U10")}
    res["diag"]["year_base"] = yb["U5"]
    k0 = cells["U5"]["k"]
    for name in ("U7", "U10"):
        sx = rebuild(name, k0)
        mx = mets(sx)
        res["cells"][name]["diag_kfixed"] = {**mx, "d_calmar": round(mx["calmar"] - b["calmar"], 3),
                                             "d_mdd": round(mx["mdd"] - b["mdd"], 2),
                                             "d_cagr": round(mx["cagr"] - b["cagr"], 2)}
    # 5자산 칸 항등
    res["diag"]["identity_U5_maxdiff_1130"] = float(
        (cells["U5"]["series"].loc[LO:HI_SERIES] - base.loc[LO:HI_SERIES]).abs().max())

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    daily = pd.DataFrame({k: v["series"] for k, v in cells.items()}).loc[LO:HI_SERIES]
    daily.index.name = "date"
    daily.to_csv(HERE / "daily.csv", float_format="%.10f")
    print(json.dumps({"base": b, "base_full": b_full,
                      "U7": {k: res["cells"]["U7"][k] for k in ("mets", "d_cagr", "d_mdd", "d_calmar", "p", "halves")},
                      "U10": {k: res["cells"]["U10"][k] for k in ("mets", "d_cagr", "d_mdd", "d_calmar", "p", "halves")},
                      "C0": res["diag"]["C0_base_1988"]}, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
