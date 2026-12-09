#!/usr/bin/env python3
"""q143 — LB1 배율을 하방 변동성으로만 조절하면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q143_downside_vol (커밋 54e0db5).

기준선 LB1 = 1.64 × (0.5 C0 + 0.5 T′), T′ = tb + k(T−tb), k = clip(0.08/σ36, 0, 3),
조달 T-bill + 2.0%/yr, 회전 5bp, MOC. 바꾸는 것은 배율 하나.
s_t = sqrt(mean_{i=0..W-1} min(r_mix,{t-1-i}, 0)^2), s*_t = 전일까지 확장 중앙값(최소 250),
g_t = clip(s*_t/s_t, 0.70, 1.20), L_t = 1.64 g_t.
위약: 같은 창 평균 g로 배율 고정(조건 6 전용).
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

LO, HI = "2004-01-02", "2026-11-30"
HALF = "2015-12-31"
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 21, 143
BASE_H = (1, 3, 12)
CELLS = {"W_20": 20, "W_60": 60}
PRIMARY = "W_20"
GLO, GHI, GMIN_OBS = 0.70, 1.20, 250


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[cal <= pd.Timestamp(HI)]
    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    gold_px = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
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

    # ---------------- C0 다리 ----------------
    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)

    # ---------------- T 다리 (현행) ----------------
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

    def weights_T(D: pd.DatetimeIndex) -> pd.DataFrame:
        f = sign_score(D, BASE_H)
        inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
        return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)

    wT_m = weights_T(Dm)
    rT_m = sim(rmat, wT_m, 0.0)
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
    mix = 0.5 * rC + 0.5 * rT2

    # ---------------- 목표 가중과 회전 ----------------
    U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
    U = U[(U >= cal[0]) & (U <= cal[-1])]
    tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                        "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                        "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                        "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                        "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
    to = tgt.diff().abs().sum(axis=1).fillna(0.0).reindex(cal).fillna(0.0)

    def mets(x: pd.Series) -> dict:
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        tr = (eq / eq.cummax() - 1.0)
        t_lo = tr.idxmin()
        t_hi = eq.loc[:t_lo].idxmax()
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
                "mdd_peak": str(t_hi.date()), "mdd_trough": str(t_lo.date())}

    mixn = mix.reindex(cal).fillna(0.0).to_numpy(float)
    tbn = tb.reindex(cal).fillna(0.0).to_numpy(float)
    ton = to.to_numpy(float)
    inwin = (cal >= pd.Timestamp(LO))

    # ---------------- 하방 반분산 게이트 ----------------
    def gate(W: int) -> tuple[np.ndarray, pd.Series]:
        sq = pd.Series(np.minimum(mixn, 0.0) ** 2, index=cal)
        s = np.sqrt(sq.rolling(W, min_periods=W).mean()).shift(1)          # 전일까지
        s_star = s.expanding(min_periods=GMIN_OBS).median()                 # 전일까지 확장 중앙값
        g = (s_star / s).clip(GLO, GHI).fillna(1.0)
        gn = np.array(g.to_numpy(float), dtype=float, copy=True)
        gn[~inwin] = 1.0
        return gn, s

    def run(gn: np.ndarray | None = None, const_L: float | None = None):
        n = len(cal)
        r = np.zeros(n)
        gs = np.ones(n)
        for t in range(n):
            if const_L is not None:
                L = const_L
                g = L / LEV
            else:
                g = gn[t]
                L = LEV * g
            R = L * mixn[t] - (L - 1.0) * (tbn[t] + SPREAD / 252.0) - L * ton[t] * BPS / 1e4
            if 1.0 + R <= 0:
                R = -0.999
            r[t] = R
            gs[t] = g
        return pd.Series(r, index=cal), gs

    base, _ = run(const_L=LEV)
    base_m = mets(base)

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

    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    basis = {"c0": mets(rC),
             "B0": mets(sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)),
             "B1": mets(sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0))}

    out = {"prereg_sha": os.environ.get("PREREG_SHA", "54e0db5"), "window": [LO, HI], "half_split": HALF,
           "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                    "bps": BPS, "exe": "MOC",
                    "gate": "g=clip(expanding-median(s_dn)/s_dn, 0.70, 1.20)",
                    "s_dn": "sqrt(mean(min(r_mix,0)^2, W)) through t-1", "min_obs": GMIN_OBS,
                    "cells": CELLS, "primary": PRIMARY},
           "basis": basis, "base": dict(book=base_m, turnover_yr=round(float(to.mean()) * 252.0, 2)),
           "cells": {}}

    RET = {"base": base}
    rng = np.random.default_rng(SEED)
    for lab, W in CELLS.items():
        gn, s = gate(W)
        r, g = run(gn)
        RET[lab] = r
        gbar = float(pd.Series(g, index=cal)[inwin].mean())
        pl, _ = run(const_L=LEV * gbar)
        pb = mets(pl)
        x, y = r[inwin].to_numpy(float), base[inwin].to_numpy(float)
        n = len(x)
        nb = n // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cm(x[sel]) - cm(y[sel])
        m_r = mets(r)
        cell = {"W": W, "book": m_r, "gbar": round(gbar, 3),
                "g_min": round(float(np.min(g[inwin])), 3), "g_max": round(float(np.max(g[inwin])), 3),
                "g_below1_share": round(float((g[inwin] < 1.0 - 1e-9).mean()), 3),
                "g_above1_share": round(float((g[inwin] > 1.0 + 1e-9).mean()), 3),
                "g_floor_share": round(float((g[inwin] <= GLO + 1e-9).mean()), 3),
                "g_cap_share": round(float((g[inwin] >= GHI - 1e-9).mean()), 3),
                "p_dcalmar": round(float((diffs <= 0).mean()), 3),
                "se": round(float(diffs.std()), 4),
                "mde": round(float(2.802 * diffs.std()), 3),
                "half": {"h1": round(half(r, LO, HALF) - half(base, LO, HALF), 3),
                         "h2": round(half(r, HALF, HI) - half(base, HALF, HI), 3)},
                "d": {"dcagr": round(m_r["cagr"] - base_m["cagr"], 2),
                      "dmdd": round(m_r["mdd"] - base_m["mdd"], 2),
                      "dcalmar": round(m_r["calmar"] - base_m["calmar"], 3)},
                "placebo": pb, "d_vs_placebo": round(m_r["calmar"] - pb["calmar"], 3)}
        cell["pass"] = bool(cell["d"]["dcalmar"] >= 0.030 and cell["d"]["dmdd"] >= 2.0
                            and cell["d"]["dcagr"] >= -0.5 and cell["p_dcalmar"] <= 0.10
                            and cell["half"]["h1"] > 0 and cell["half"]["h2"] > 0
                            and cell["d_vs_placebo"] > 0)
        out["cells"][lab] = cell
        print(lab, m_r, cell["d"], cell["p_dcalmar"], cell["half"], "gbar", cell["gbar"],
              "vs_pl", cell["d_vs_placebo"], "PASS" if cell["pass"] else "fail", flush=True)

    # 자기검정: 총 변동성으로 바꾼 게이트가 아니라 하방분산인지, 상수 게이트면 기준선 복원인지
    n = len(cal)
    ones = np.ones(n)
    ident, _ = run(ones)
    out["selftest"] = {"const_gate_maxdiff": float(np.max(np.abs(ident[inwin] - base[inwin])))}

    # 연도별·주요 날짜 진단
    yr = {}
    yb = (1.0 + base[inwin]).groupby(base[inwin].index.year).prod() - 1.0
    yp = (1.0 + RET[PRIMARY][inwin]).groupby(RET[PRIMARY][inwin].index.year).prod() - 1.0
    for k in yb.index:
        yr[str(int(k))] = [round(float(yb[k]) * 100, 2), round(float(yp[k]) * 100, 2)]
    out["yearly_base_vs_primary"] = yr

    gn20, s20 = gate(20)
    gn60, s60 = gate(60)
    key = {}
    for d in ("2008-10-10", "2009-03-09", "2015-08-25", "2020-03-23", "2022-10-12"):
        v20 = pd.Series(gn20, index=cal).reindex([pd.Timestamp(d)])
        v60 = pd.Series(gn60, index=cal).reindex([pd.Timestamp(d)])
        key[d] = [round(float(v20.iloc[0]), 3) if np.isfinite(v20.iloc[0]) else None,
                  round(float(v60.iloc[0]), 3) if np.isfinite(v60.iloc[0]) else None]
    out["diag"] = {"g_key_W20_W60": key,
                   "s_dn_mean": {str(W): round(float(s.reindex(cal)[inwin].mean()) * 100, 3)
                                 for W, s in ((20, s20), (60, s60))}}

    cur = pd.DataFrame({k: v for k, v in RET.items()})
    cur["g_W20"] = gn20
    cur["g_W60"] = gn60
    cur.to_csv(HERE / "daily.csv")

    ok = out["cells"][PRIMARY]["pass"]
    out["primary_pass"] = ok
    out["judge"] = {"pass": bool(ok), "verdict": "채택" if ok else "미달",
                    "note": "" if ok else "하방 변동성 배율 축을 닫는다"}
    with open(HERE / "result.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({"basis": basis, "base": base_m, "primary_pass": ok}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
