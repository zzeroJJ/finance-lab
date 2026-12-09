#!/usr/bin/env python3
"""q136 — T 다리 부호 점수를 지수가중으로 평활하면 LB1의 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q136_score_smoothing.
규칙은 보드 사양 그대로: LB1 = 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, 회전 5bp, MOC.
바꾸는 것은 T 다리 신호의 월별 요동을 지수가중으로 평활하는 것 하나:
s_t = λ·s_{t−1} + (1−λ)·f_t, f는 현행 {1,3,12}개월 부호 평균, W ∝ s/σ12.
λ = 0.50(주 시험) · 0.75(민감도). 기준은 λ = 0(평활 없음, 현행).
k는 기준 판(평활 없음)의 값으로 고정한다.
창 2004-01-02~2026-11-30.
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

LO, HI = "2004-01-02", "2026-11-30"
HALF = "2015-06-30"
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 21, 136
BASE_H = (1, 3, 12)
PRIMARY = "S_0.50"
CELLS = {"S_0.50": 0.50, "S_0.75": 0.75}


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

    px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px}
    rd = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
          "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}
    rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in ASSETS_T}, index=cal)
    tb_d = tb.reindex(cal).fillna(0.0)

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

    # ---------------- 역변동성 (1개월 초과수익 12구간) ----------------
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
        f = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for hh in hs:
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS_T:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                f[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        return (f / cc.replace(0, np.nan)).fillna(0.0)

    def smoothed(D: pd.DatetimeIndex, hs, lam: float) -> pd.DataFrame:
        f = sign_score(D, hs)
        if lam <= 0.0:
            return f
        s = pd.DataFrame(0.0, index=f.index, columns=f.columns)
        prev = None
        for i in range(len(f)):
            row = f.iloc[i]
            prev = row if prev is None else lam * prev + (1.0 - lam) * row
            s.iloc[i] = prev
        return s

    def weights(D: pd.DatetimeIndex, hs, lam: float) -> pd.DataFrame:
        f = smoothed(D, hs, lam)
        inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
        return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)

    # ---------------- k (기준 판: 평활 없음 고정) ----------------
    wT_m = weights(Dm, BASE_H, 0.0)
    rT_m = sim(rmat, wT_m, 0.0)
    segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
    keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
    sg = pd.Series(segn, index=cal).reindex(keepd)
    per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    per_tb = (1.0 + tb_d.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                    index=idxs)
    sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_K_TGT / sig).clip(upper=VOL_K_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
    k_fixed = float(k_d[(k_d.index >= LO) & (k_d.index <= HI)].mean())

    def mets(x: pd.Series) -> dict:
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date())}

    def book(D: pd.DatetimeIndex, hs, lam: float, label: str) -> dict:
        wT = weights(D, hs, lam)
        rT = sim(rmat, wT, 0.0)
        rT2 = tb_d + k_d * (rT - tb_d)
        mix = 0.5 * rC + 0.5 * rT2.reindex(cal).fillna(0.0)
        r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)

        U = pd.DatetimeIndex(sorted(set(D).union(set(wC.index))))
        U = U[(U >= cal[0]) & (U <= cal[-1])]
        tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT["SPX"], U),
                            "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT["BOND"], U),
                            "GOLD": 0.5 * at(k_d, U) * at(wT["GOLD"], U),
                            "COM": 0.5 * at(k_d, U) * at(wT["COM"], U),
                            "USD": 0.5 * at(k_d, U) * at(wT["USD"], U)}, index=U)
        to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        cost = pd.Series(0.0, index=cal)
        cost.loc[U[U >= D[0]]] = (to[U >= D[0]].to_numpy(float) * LEV * BPS / 1e4)
        r = r - cost
        win = r[(r.index >= LO) & (r.index <= HI)]
        return {"label": label, "lambda": lam, "book": mets(r), "T": mets(rT), "T2": mets(rT2),
                "k_mean": round(float(k_d[(k_d.index >= LO)].mean()), 3),
                "grossT": round(float(wT[list(ASSETS_T)].sum(axis=1).mean()), 3),
                "to_yr": round(float(to[U >= D[0]].mean() * 12.0), 2),
                "cost_drag_pct": round(float(cost[(cost.index >= LO) & (cost.index <= HI)].sum() * 100), 2),
                "ret": win}

    out = {"prereg_sha": "", "window": [LO, HI], "half_split": HALF,
           "spec": {"lev": LEV, "vol_k_tgt": VOL_K_TGT, "vol_k_cap": VOL_K_CAP, "spread": SPREAD,
                    "bps": BPS, "base_horizons": list(BASE_H), "exe": "MOC", "bench_ccy": "USD",
                    "primary_cell": PRIMARY, "k_fixed_mean": round(k_fixed, 3)},
           "cells": {}, "basis": {}}

    base = book(Dm, BASE_H, 0.0, "base_nosmooth")
    bret = base.pop("ret")
    RET = {"base_nosmooth": bret}
    out["cells"]["base_nosmooth"] = base

    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    out["basis"] = {"c0": mets(rC),
                    "B0": mets(sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)),
                    "B1": mets(sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0))}

    def half(x: pd.Series, lo, hi) -> float:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        d = (y.index[-1] - y.index[0]).days
        c = float(eq.iloc[-1] ** (365.25 / d) - 1.0) * 100.0
        m_ = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return c / abs(m_)

    def cm(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        cg = e[-1] ** (252.0 / len(z)) - 1.0
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cg / abs(dd)

    rng = np.random.default_rng(SEED)
    for lab, lam in CELLS.items():
        c = book(Dm, BASE_H, lam, lab)
        ret = c.pop("ret")
        RET[lab] = ret
        common = ret.index.intersection(bret.index)
        x, y = ret.reindex(common).to_numpy(float), bret.reindex(common).to_numpy(float)
        n = len(common)
        nb = n // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cm(x[sel]) - cm(y[sel])
        c["p_dcalmar"] = round(float((diffs <= 0).mean()), 3)
        c["half"] = {"h1": round(half(ret, LO, HALF) - half(bret, LO, HALF), 3),
                     "h2": round(half(ret, HALF, HI) - half(bret, HALF, HI), 3)}
        c["d"] = {"dcagr": round(c["book"]["cagr"] - out["cells"]["base_nosmooth"]["book"]["cagr"], 2),
                  "dmdd": round(c["book"]["mdd"] - out["cells"]["base_nosmooth"]["book"]["mdd"], 2),
                  "dcalmar": round(c["book"]["calmar"] - out["cells"]["base_nosmooth"]["book"]["calmar"], 3)}
        out["cells"][lab] = c
        print(lab, c["book"], c["d"], c["p_dcalmar"], c["half"], "TO", c["to_yr"], "drag", c["cost_drag_pct"], flush=True)

    def judge_one(c) -> bool:
        return bool(c["d"]["dcalmar"] >= 0.030 and c["d"]["dmdd"] >= 0.0 and c["d"]["dcagr"] >= -0.5
                    and c["p_dcalmar"] <= 0.10 and c["half"]["h1"] > 0 and c["half"]["h2"] > 0)

    for lab in CELLS:
        out["cells"][lab]["pass"] = judge_one(out["cells"][lab])
    p_primary = out["cells"][PRIMARY]["pass"]
    sens = [lab for lab in CELLS if lab != PRIMARY and out["cells"][lab]["pass"]]
    if p_primary:
        verdict, note = "채택", "주 시험 칸이 다섯 조건을 모두 넘었다"
    elif sens:
        verdict, note = "미달", "주 시험 칸 미달. 민감도 칸만 넘었으므로 등급 없이 기록만"
    else:
        verdict, note = "미달", "모든 칸 미달이면 T 다리 신호 평활 축을 닫는다"
    def yearly(x):
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        g = (1.0 + y).groupby(y.index.year).prod() - 1.0
        return {str(k): round(float(v) * 100.0, 2) for k, v in g.items()}

    def episodes(x):
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod(); peak = eq.cummax(); dd = eq / peak - 1.0
        outl = []
        for yr in (2008, 2015, 2020, 2022):
            z = dd[dd.index.year == yr]
            if len(z):
                outl.append({"year": yr, "mdd": round(float(z.min()) * 100.0, 2), "trough": str(z.idxmin().date())})
        return outl

    out["yearly"] = {k: yearly(v) for k, v in RET.items()}
    out["episodes"] = {k: episodes(v) for k, v in RET.items()}
    out["judge"] = {"primary": PRIMARY, "primary_pass": bool(p_primary), "sens_pass": sens,
                    "verdict": verdict, "note": note}
    (HERE / os.environ.get("Q136_OUT", "result.json")).write_text(
        json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("JUDGE", out["judge"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
