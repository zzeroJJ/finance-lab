#!/usr/bin/env python3
"""q131 — VXV/VIX 기간구조로 LB1 배율을 조절하면 MDD가 얕아지는가.

사전등록: projects/quant/prereg.md §q131_vix_ts_gate (커밋 d3c1719).
f_t = ln(VXV_t / VIX_t) 결정일 종가, z_t = (f_t - 직전 확장평균)/직전 확장표준편차(최소 24개),
L_t = 1.64 * clip(1 + c*z_t, 0.60, 1.40), c ∈ {0.10, 0.20}, z 없으면 1.64.
LB1 = L_t * (0.5 C0 + 0.5 T′), T′ = T-bill + k (T - T-bill), k = clip(0.08/σ36, 0, 3),
조달 T-bill + 2.0%/yr, 회전 5bp, 결정일 월말 마지막 거래일 종가(MOC). 창 2004-01-02~2026-11-30.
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

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LO, HI, HALF = "2004-01-02", "2026-11-30", "2015-06-30"
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 21, 131
CELLS = (0.10, 0.20)


def metrics(x: pd.Series) -> dict:
    y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date())}


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd)


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    tb = pd.Series(np.asarray(A.R_TB, float), index=cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    gold_px = pd.Series(np.asarray(A.gold_d, float), index=cal).ffill()
    com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal).ffill()
    usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal).ffill()
    px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px, "TB": tb_px}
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

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, spread: float) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        if (pos < 0).any():
            raise ValueError("결정일이 달력에 없다")
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n, m = M.shape
        h = np.zeros(m)
        out = np.zeros(n)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (spread / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    # ---------------- C0 다리 (월간 고정) ----------------
    me = pd.DatetimeIndex(A.ME)
    Dm = cal[cal.get_indexer(me)]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)

    # ---------------- T 다리 신호 (q130 기준 판) ----------------
    tbx_m = at(tb_px, Dm)
    vote = pd.DataFrame(0.0, index=Dm, columns=list(ASSETS_T))
    cnt = pd.DataFrame(0, index=Dm, columns=list(ASSETS_T))
    for hh in (1, 3, 12):
        base_d = Dm - pd.DateOffset(months=hh)
        for a in ASSETS_T:
            r_h = at(px[a], Dm) / at(px[a], base_d) - 1.0
            if a in EXC:
                r_h = r_h - (tbx_m / at(tb_px, base_d) - 1.0)
            fin = np.isfinite(r_h)
            vote[a] += np.where(r_h > 0, 1.0, 0.0) * fin
            cnt[a] += fin.astype(int)
    vote = vote / cnt.replace(0, np.nan)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS_T:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
    wT_long = (vote * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)

    tb_d = tb.reindex(cal).fillna(0.0)
    segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
    keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
    sg = pd.Series(segn, index=cal).reindex(keepd)

    def k_series(rT: pd.Series) -> pd.Series:
        per_r = (1.0 + rT.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        per_tb = (1.0 + tb_d.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
        tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                        - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
        s = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        Kv = (VOL_K_TGT / s).clip(upper=VOL_K_CAP).shift(1).fillna(1.0)
        return pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)

    # ---------------- 기간구조 신호 f ----------------
    vix = S.price("cboe_vix_history.csv").reindex(cal).ffill()
    _v = pd.read_csv(A.RAW / "vxvcls_fred_1d.csv", parse_dates=["observation_date"])
    vxv = pd.Series(pd.to_numeric(_v["VXVCLS"], errors="coerce").to_numpy(),
                    index=pd.DatetimeIndex(_v["observation_date"])).sort_index().reindex(cal).ffill()
    f_m = pd.Series(np.log(at(vxv, Dm) / at(vix, Dm)), index=Dm)
    prior = f_m.shift(1)
    zc = (f_m - prior.expanding(min_periods=24).mean()) / prior.expanding(min_periods=24).std()

    def lev_series(c: float) -> pd.Series:
        z = zc.reindex(Dm)
        Lv = LEV * (1.0 + c * z).clip(0.60, 1.40)
        Lv = Lv.where(z.notna(), LEV)
        return pd.Series(at(Lv, cal), index=cal).ffill().fillna(LEV)

    def book(wT: pd.DataFrame, Ld: pd.Series) -> dict:
        rT = sim(rmat, wT, 0.0)
        kd = k_series(rT)
        rT2 = tb_d + kd * (rT - tb_d)
        mix = 0.5 * rC + 0.5 * rT2.reindex(cal).fillna(0.0)
        L = Ld.reindex(cal).fillna(LEV)
        r = L * mix - (L - 1.0) * (tb_d + SPREAD / 252.0)
        U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
        U = U[(U >= cal[0]) & (U <= cal[-1])]
        kU = pd.Series(at(kd, U), index=U)
        LU = pd.Series(at(L, U), index=U)
        cols = {}
        for a in ASSETS_T:
            c0w = wC_asof["SPX"].reindex(U).fillna(0.0) if a == "SPX" else (
                wC_asof["BOND"].reindex(U).fillna(0.0) if a == "BOND" else 0.0)
            cols[a] = LU * (0.5 * c0w + 0.5 * kU * pd.Series(at(wT[a], U), index=U))
        tgt = pd.DataFrame(cols, index=U)
        to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        cost = pd.Series(0.0, index=cal)
        cost.loc[U] = to.to_numpy(float) * BPS / 1e4
        r = r - cost
        win = r[(r.index >= LO) & (r.index <= HI)]
        return {"ret": win, "book": metrics(r), "T": metrics(rT), "T2": metrics(rT2),
                "k_mean": round(float(kd[(kd.index >= LO)].mean()), 3),
                "L_mean": round(float(L[(L.index >= LO) & (L.index <= HI)].mean()), 3),
                "L_min": round(float(L[(L.index >= LO) & (L.index <= HI)].min()), 3),
                "L_max": round(float(L[(L.index >= LO) & (L.index <= HI)].max()), 3),
                "gross": round(float(tgt.abs().sum(axis=1).mean()), 3),
                "net": round(float(tgt.sum(axis=1).mean()), 3),
                "cost_drag_pct": round(float(cost[(cost.index >= LO) & (cost.index <= HI)].sum() * 100), 2)}

    fixed = pd.Series(LEV, index=cal)
    base = book(wT_long, fixed)
    cells = {c: book(wT_long, lev_series(c)) for c in CELLS}

    # 기준선
    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    basis = {"c0": metrics(rC),
             "B0": metrics(sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)),
             "B1": metrics(sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0))}
    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {c: metrics(bd[c].pct_change().fillna(0.0)) for c in ("B0", "B1", "C0", "EQ3T", "LB1")}

    def half(z: pd.Series, lo, hi) -> float:
        y = z[(z.index >= lo) & (z.index <= hi)].fillna(0.0)
        e = (1.0 + y).cumprod()
        d = (y.index[-1] - y.index[0]).days
        c = float(e.iloc[-1] ** (365.25 / d) - 1.0) * 100.0
        mdd = float((e / e.cummax() - 1.0).min()) * 100.0
        return c / abs(mdd)

    out = {"window": [LO, HI], "n": 2, "lev": LEV, "bps": BPS, "spread": SPREAD, "seed": SEED,
           "spec": "L = 1.64*clip(1+c*z,0.60,1.40), z = prior-expanding z of ln(VXV/VIX), MOC",
           "base": {k: v for k, v in base.items() if k != "ret"},
           "cells": {}, "basis": basis, "board": board,
           "thresholds": {"dcalmar": 0.030, "p": 0.10, "dmdd": 0.0, "dcagr": -0.5}}
    common = base["ret"].index
    y = base["ret"].reindex(common).to_numpy(float)
    n = len(common)
    nb = n // BLOCK
    blocks = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)
    for c, alt in cells.items():
        x = alt["ret"].reindex(common).to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = blocks[pick].ravel()
            diffs[i] = calmar_of(x[sel]) - calmar_of(y[sel])
        p = float((diffs <= 0).mean())
        h1 = half(alt["ret"], LO, HALF) - half(base["ret"], LO, HALF)
        h2 = half(alt["ret"], HALF, HI) - half(base["ret"], HALF, HI)
        d = {"dcagr": round(alt["book"]["cagr"] - base["book"]["cagr"], 2),
             "dmdd": round(alt["book"]["mdd"] - base["book"]["mdd"], 2),
             "dcalmar": round(alt["book"]["calmar"] - base["book"]["calmar"], 3)}
        ok = (d["dcalmar"] >= 0.030 and d["dmdd"] >= 0.0 and d["dcagr"] >= -0.5
              and p <= 0.10 and h1 > 0 and h2 > 0)
        out["cells"][str(c)] = {"book": alt["book"], "delta": d, "p_dcalmar": round(p, 3),
                                "half": {"h1": round(h1, 3), "h2": round(h2, 3)},
                                "L_mean": alt["L_mean"], "L_min": alt["L_min"], "L_max": alt["L_max"],
                                "k_mean": alt["k_mean"], "gross": alt["gross"], "net": alt["net"],
                                "cost_drag_pct": alt["cost_drag_pct"], "pass": bool(ok)}
    out["pass_any"] = any(v["pass"] for v in out["cells"].values())
    out["verdict"] = "채택" if out["pass_any"] else "미달"

    ya = pd.DataFrame({"base": base["ret"]} | {f"c{c}": v["ret"] for c, v in cells.items()}).dropna()
    yr = ((1.0 + ya).groupby(ya.index.year).prod() - 1.0) * 100.0
    out["yearly_pct"] = {str(i): [round(float(v), 1) for v in row] for i, row in yr.iterrows()}

    # 게이트가 켜진 구간과 z 분포 (서술용)
    zvalid = zc.dropna()
    out["z_span"] = [str(zvalid.index[0].date()), str(zvalid.index[-1].date()), int(len(zvalid))]

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s (%d행, 5bp, MOC), z 구간 %s~%s (%d개월)" % (LO, HI, n, out["z_span"][0], out["z_span"][1], out["z_span"][2]))
    b = base["book"]
    print("기준(1.64 고정) CAGR %.2f MDD %.2f Calmar %.3f gross %.2f net %.2f 비용 %.2f%%"
          % (b["cagr"], b["mdd"], b["calmar"], base["gross"], base["net"], base["cost_drag_pct"]))
    for c, v in out["cells"].items():
        bk = v["book"]
        print("c=%s  CAGR %.2f MDD %.2f Calmar %.3f | Δ %s p %.3f half %.3f/%.3f | L %.2f[%.2f,%.2f] gross %.2f net %.2f | %s"
              % (c, bk["cagr"], bk["mdd"], bk["calmar"], v["delta"], v["p_dcalmar"],
                 v["half"]["h1"], v["half"]["h2"], v["L_mean"], v["L_min"], v["L_max"],
                 v["gross"], v["net"], "통과" if v["pass"] else "미달"))
    print("판정", out["verdict"])
    print("기준선", basis)
    print("보드", board)
    print(yr.round(1).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
