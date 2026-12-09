#!/usr/bin/env python3
"""q133 — T 다리 가중을 12개월 추세 기울기 t값(품질)으로 조절하면 LB1의 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q133_trend_quality_gate.
규칙은 보드 사양 그대로: LB1 = 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T는 기준 지평 판의 값으로 고정, 조달 T-bill + 2.0%/yr, 회전 5bp, MOC.
바꾸는 것은 T 다리 가중 하나: f_i = s_i × clip(T_i/τ, 0, 1), T_i는 12개월 월간 ln 가격 회귀 기울기 t값.
τ 격자 {1.5, 2.5, 4.0}. 창 2004-01-02~2026-11-30.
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
B_BOOT, BLOCK, SEED = 2000, 21, 133
BASE_H = (1, 3, 12)
CELLS = {"tau_1.5": 1.5, "tau_2.5": 2.5, "tau_4.0": 4.0}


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

    # ---------------- 역변동성 (기준 지평의 1개월 초과수익 12구간) ----------------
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
        return f / cc.replace(0, np.nan)

    # ---------------- 추세 품질: 12개월 월간 ln 가격 회귀 기울기 t값 ----------------
    U = np.arange(11, -1, -1, dtype=float)  # 최근이 큰 값
    Uc = U - U.mean()
    SXX = float((Uc ** 2).sum())

    def tstat(D: pd.DatetimeIndex) -> pd.DataFrame:
        out = pd.DataFrame(index=D)
        for a in ASSETS_T:
            cols = [np.log(at(px[a], D - pd.DateOffset(months=j))) for j in range(12)]
            X = np.column_stack(cols)  # 열 j: D - j개월
            xc = X - X.mean(axis=1, keepdims=True)
            b = (xc @ Uc) / SXX
            fitted = X.mean(axis=1, keepdims=True) + b[:, None] * U[None, :]
            resid = X - fitted
            s2 = (resid ** 2).sum(axis=1) / 10.0
            se = np.sqrt(s2 / SXX)
            with np.errstate(divide="ignore", invalid="ignore"):
                t = b / se
            out[a] = np.where(np.isfinite(t), t, 0.0)
        return out

    T_ts = tstat(Dm)

    def quality(tau: float) -> pd.DataFrame:
        return np.clip(T_ts / tau, 0.0, 1.0)

    def weights(D: pd.DatetimeIndex, hs, tau: float | None) -> pd.DataFrame:
        f = sign_score(D, hs)
        if tau is not None:
            q = quality(tau).reindex(D)
            f = f * q
        inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
        return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)

    # ---------------- k (기준 지평 판의 월간 T 초과수익 σ36, 칸 공통 고정) ----------------
    wT_m = weights(Dm, BASE_H, None)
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

    def mets(x: pd.Series) -> dict:
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date())}

    def book(D: pd.DatetimeIndex, hs, tau: float | None, label: str) -> dict:
        wT = weights(D, hs, tau)
        rT = sim(rmat, wT, 0.0)
        rT2 = tb_d + k_d * (rT - tb_d)
        mix = 0.5 * rC + 0.5 * rT2.reindex(cal).fillna(0.0)
        r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)

        Uu = pd.DatetimeIndex(sorted(set(D).union(set(wC.index))))
        Uu = Uu[(Uu >= cal[0]) & (Uu <= cal[-1])]
        tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(Uu).to_numpy() + 0.5 * at(k_d, Uu) * at(wT["SPX"], Uu),
                            "BOND": 0.5 * wC_asof["BOND"].reindex(Uu).to_numpy() + 0.5 * at(k_d, Uu) * at(wT["BOND"], Uu),
                            "GOLD": 0.5 * at(k_d, Uu) * at(wT["GOLD"], Uu),
                            "COM": 0.5 * at(k_d, Uu) * at(wT["COM"], Uu),
                            "USD": 0.5 * at(k_d, Uu) * at(wT["USD"], Uu)}, index=Uu)
        to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        cost = pd.Series(0.0, index=cal)
        cost.loc[Uu[Uu >= D[0]]] = (to[Uu >= D[0]].to_numpy(float) * LEV * BPS / 1e4)
        r = r - cost
        win = r[(r.index >= LO) & (r.index <= HI)]
        q = quality(tau).reindex(D) if tau is not None else None
        return {"label": label, "tau": tau, "horizons": list(hs), "book": mets(r), "T": mets(rT), "T2": mets(rT2),
                "k_mean": round(float(k_d[(k_d.index >= LO)].mean()), 3),
                "grossT": round(float(wT[list(ASSETS_T)].sum(axis=1).mean()), 3),
                "q_mean": (round(float(q.mean().mean()), 3) if q is not None else None),
                "q_by_asset": ({a: round(float(q[a].mean()), 3) for a in ASSETS_T} if q is not None else None),
                "to_yr": round(float(to[Uu >= D[0]].mean() * 12.0), 2),
                "cost_drag_pct": round(float(cost[(cost.index >= LO) & (cost.index <= HI)].sum() * 100), 2),
                "ret": win}

    out = {"prereg_sha": "TBD", "window": [LO, HI], "half_split": HALF,
           "spec": {"lev": LEV, "vol_k_tgt": VOL_K_TGT, "vol_k_cap": VOL_K_CAP, "spread": SPREAD,
                    "bps": BPS, "base_horizons": list(BASE_H), "tau_grid": list(CELLS.values()),
                    "exe": "MOC", "bench_ccy": "USD"},
           "cells": {}, "basis": {}}

    base = book(Dm, BASE_H, None, "base_1_3_12")
    bret = base.pop("ret")
    out["cells"]["base_1_3_12"] = base
    print("BASE", base["book"], "k", base["k_mean"], "TO", base["to_yr"], flush=True)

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
    for lab, tau in CELLS.items():
        c = book(Dm, BASE_H, tau, lab)
        ret = c.pop("ret")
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
        c["d"] = {"dcagr": round(c["book"]["cagr"] - out["cells"]["base_1_3_12"]["book"]["cagr"], 2),
                  "dmdd": round(c["book"]["mdd"] - out["cells"]["base_1_3_12"]["book"]["mdd"], 2),
                  "dcalmar": round(c["book"]["calmar"] - out["cells"]["base_1_3_12"]["book"]["calmar"], 3)}
        c["ret"] = None
        out["cells"][lab] = c
        print(lab, c["book"], c["d"], c["p_dcalmar"], c["half"], "TO", c["to_yr"],
              "drag", c["cost_drag_pct"], "q", c["q_mean"], c["q_by_asset"], flush=True)

    # 연도별 수익률 (서술용)
    def yearly(r: pd.Series) -> dict:
        y = r[(r.index >= LO) & (r.index <= HI)].fillna(0.0)
        g = (1.0 + y).groupby(y.index.year).prod() - 1.0
        return {int(k): round(float(v) * 100, 2) for k, v in g.items()}

    out["yearly"] = {"base": yearly(bret)}
    for lab, tau in CELLS.items():
        out["yearly"][lab] = yearly(book(Dm, BASE_H, tau, lab)["ret"])

    passed = []
    for lab in CELLS:
        c = out["cells"][lab]
        ok = (c["d"]["dcalmar"] >= 0.030 and c["d"]["dmdd"] >= 0.0 and c["d"]["dcagr"] >= -0.5
              and c["p_dcalmar"] <= 0.10 and c["half"]["h1"] > 0 and c["half"]["h2"] > 0)
        c["pass"] = bool(ok)
        if ok:
            passed.append(lab)
    out["judge"] = {"passed": passed, "verdict": ("채택" if passed else "미달"),
                    "note": ("세 칸 다 미달이면 T 다리 추세 품질 축을 닫는다" if not passed else "조건 충족 칸 채택")}
    (HERE / os.environ.get("Q133_OUT", "result.json")).write_text(
        json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print("JUDGE", out["judge"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
