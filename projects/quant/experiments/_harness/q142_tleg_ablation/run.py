#!/usr/bin/env python3
"""q142 — T 다리 5자산 중 하나를 빼면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q142_tleg_ablation (커밋 570df5e).

칸 a ∈ {SPX, BOND, GOLD, COM, USD}: 5자산 − {a} 4자산 T 다리.
f = (1[1m>0]+1[3m>0]+1[12m>0])/3, w ∝ f/σ12, k = clip(0.08/σ36_T, 0, 3),
mix = 0.5·C0 + 0.5·T′, LB1 = 1.64·mix − 0.64·(tb+2.0%) − 1.64·Σ|Δw|·5bp.
창 2004-01-02~2026-11-30, MOC(당일 종가).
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
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HV = (1, 3, 12)
VARIANTS = ["SPX", "BOND", "GOLD", "COM", "USD"]
B_BOOT, BLOCK, SEED = 2000, 252, 142
HALF = "2015-12-31"

A.COST_BPS = 0.0
cal_all = pd.DatetimeIndex(A.CAL)
cal_all = cal_all[cal_all <= pd.Timestamp(HI)]
tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal_all).fillna(0.0)
r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal_all).fillna(0.0)
r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal_all).fillna(0.0)
spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal_all).ffill()
b10_px = (1.0 + r_b10).cumprod()
tb_px = (1.0 + tb).cumprod()
gold_px = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal_all).ffill()
com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal_all).ffill()
usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal_all).ffill()

px_all = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px}
rd_all = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
          "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}


def at(p: pd.Series, dates) -> np.ndarray:
    idx = p.index.to_numpy()
    pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
    out = np.full(len(pos), np.nan)
    ok = pos >= 0
    out[ok] = p.to_numpy(float)[pos[ok]]
    return out


def sim(assets, tgt, spread):
    idx = assets.index
    Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
    pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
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


me = pd.DatetimeIndex(A.ME)
Dm = me[me <= cal_all[-1]]
m, _ = A.monthly_view(0)
c0t = A.c0_targets(m).dropna(subset=["S", "B"])
wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                  index=pd.DatetimeIndex(c0t["D"]))
wC = wC[~wC.index.duplicated(keep="last")]
rmat_all = pd.DataFrame({a: rd_all[a].to_numpy(float) for a in ASSETS_T}, index=cal_all)
rC = sim(rmat_all[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal_all), "BOND": at(wC["B10"], cal_all)},
                       index=cal_all).fillna(0.0)

tbx_m = at(tb_px, Dm)
p1_all = pd.DataFrame(index=Dm)
for a in ASSETS_T:
    x = at(px_all[a], Dm) / at(px_all[a], Dm - pd.DateOffset(months=1)) - 1.0
    if a in EXC:
        x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
    p1_all[a] = x
inv_all = (1.0 / p1_all.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)


def sign_score(D, assets):
    tbx = at(tb_px, D)
    f = pd.DataFrame(0.0, index=D, columns=list(assets))
    cc = pd.DataFrame(0, index=D, columns=list(assets))
    for hh in HV:
        base_d = D - pd.DateOffset(months=hh)
        for a in assets:
            r_h = at(px_all[a], D) / at(px_all[a], base_d) - 1.0
            if a in EXC:
                r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
            fin = np.isfinite(r_h)
            f[a] += np.where(r_h > 0, 1.0, 0.0) * fin
            cc[a] += fin.astype(int)
    return (f / cc.replace(0, np.nan)).fillna(0.0)


def weights_T(D, assets):
    f = sign_score(D, assets)
    inv = pd.DataFrame({a: at(inv_all[a].dropna(), D) for a in assets}, index=D)
    return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)


def build(assets, k_fix: float | None = None, k_scale: float = 1.0):
    """칸 하나의 LB1 곡선. k_fix가 있으면 k를 그 값으로 고정(민감도)."""
    rmat = rmat_all[list(assets)]
    wT_m = weights_T(Dm, assets)
    rT_m = sim(rmat, wT_m, 0.0)
    segn = np.searchsorted(Dm.to_numpy(), cal_all.to_numpy(), side="right") - 1
    keepd = cal_all[(segn >= 0) & (cal_all <= Dm[-1])]
    sg = pd.Series(segn, index=cal_all).reindex(keepd)
    per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
    tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                    index=idxs)
    sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    k_d = pd.Series(at(Kv, cal_all), index=cal_all).ffill().fillna(1.0)
    if k_fix is not None:
        k_d = pd.Series(k_fix, index=cal_all)
    else:
        k_d = k_d * k_scale
    rT2 = tb + k_d * (rT_m.reindex(cal_all).fillna(0.0) - tb)
    mix = 0.5 * rC + 0.5 * rT2

    U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
    U = U[(U >= cal_all[0]) & (U <= cal_all[-1])]
    zero = np.zeros(len(U))
    cols = {}
    for a in ("SPX", "BOND"):
        wc = wC_asof[a].reindex(U).fillna(0.0).to_numpy() if a in wC_asof.columns else zero
        wt = at(wT_m[a], U) if a in wT_m.columns else zero
        cols[a] = 0.5 * wc + 0.5 * at(k_d, U) * wt
    for a in assets:
        if a in ("SPX", "BOND"):
            continue
        cols[a] = 0.5 * at(k_d, U) * at(wT_m[a], U)
    tgt = pd.DataFrame(cols, index=U)
    to = tgt.diff().abs().sum(axis=1).fillna(0.0).reindex(cal_all).fillna(0.0)
    wT_d = pd.DataFrame({a: at(wT_m[a], cal_all) for a in assets}, index=cal_all).fillna(0.0)
    return dict(r=mix, to=to, k=k_d, wT=wT_d, rT=rT_m.reindex(cal_all).fillna(0.0))


def curve(r: np.ndarray, dates: pd.DatetimeIndex):
    e = np.cumprod(1.0 + r)
    days = float((dates[-1] - dates[0]).days)
    cagr = float(e[-1] ** (365.25 / days) - 1.0) * 100.0
    mdd = float((e / np.maximum.accumulate(e) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd), e


def main() -> int:
    fund = tb + SPREAD / 252.0
    base = build(ASSETS_T)
    W = cal_all >= pd.Timestamp(LO)
    cal = cal_all[W]
    NN = len(cal)
    DAYS = float((cal[-1] - cal[0]).days)
    ANN = 365.25 / DAYS

    def lb1_from(d):
        mixn = d["r"].reindex(cal).fillna(0.0).to_numpy(float)
        ton = d["to"].reindex(cal).fillna(0.0).to_numpy(float)
        return LEV * mixn - (LEV - 1.0) * fund.reindex(cal).fillna(0.0).to_numpy(float) - LEV * ton * (BPS / 1e4)

    R_base = lb1_from(base)
    c_base = curve(R_base, cal)
    k_bar_base = float(base["k"].reindex(cal).mean())
    notional_base = float((base["k"].reindex(cal) * base["wT"].reindex(cal).sum(axis=1)).mean())

    cells = {}
    R = {"base": R_base}
    for a in VARIANTS:
        sub = tuple(x for x in ASSETS_T if x != a)
        d = build(sub)
        r = lb1_from(d)
        R[a] = r
        c = curve(r, cal)
        # 노출 정합 민감도 1: k를 자기 표본 평균으로 고정
        k_bar = float(d["k"].reindex(cal).mean())
        d1 = build(sub, k_fix=k_bar)
        c1 = curve(lb1_from(d1), cal)
        # 노출 정합 민감도 2: 기준선 평균 명목 T 노출에 맞춤
        not_a = float((d["k"].reindex(cal) * d["wT"].reindex(cal).sum(axis=1)).mean())
        d2 = build(sub, k_scale=notional_base / not_a if not_a > 0 else 1.0)
        c2 = curve(lb1_from(d2), cal)
        cells[a] = {
            "assets": list(sub),
            "cagr": round(c[0], 3), "mdd": round(c[0 + 1], 3), "calmar": round(c[2], 4),
            "d_cagr": round(c[0] - c_base[0], 3), "d_mdd": round(c[1] - c_base[1], 3),
            "d_calmar": round(c[2] - c_base[2], 4),
            "k_mean": round(k_bar, 3), "k_max": round(float(d["k"].reindex(cal).max()), 3),
            "t_notional_mean": round(not_a, 3),
            "w_mean": {x: round(float(d["wT"][x].reindex(cal).mean()), 3) for x in sub},
            "turnover_yr": round(float(d["to"].reindex(cal).mean()) * 252.0, 2),
            "sens_k_fixed": {"cagr": round(c1[0], 3), "mdd": round(c1[1], 3), "calmar": round(c1[2], 4),
                             "d_calmar": round(c1[2] - c_base[2], 4)},
            "sens_notional_matched": {"cagr": round(c2[0], 3), "mdd": round(c2[1], 3), "calmar": round(c2[2], 4),
                                      "d_calmar": round(c2[2] - c_base[2], 4)},
        }

    # ---------------- 부트스트랩 ΔCalmar (기준 대비, 이동 블록 252일) ----------------
    rng = np.random.default_rng(SEED)
    nb = NN // BLOCK
    tail = NN - nb * BLOCK
    picks = []
    for _ in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([np.arange(b * BLOCK, (b + 1) * BLOCK) for b in pick] +
                             ([np.arange(nb * BLOCK, NN)] if tail else []))
        picks.append(idx)

    def boot_stats(r):
        out = np.empty(B_BOOT)
        for i, idx in enumerate(picks):
            e = np.cumprod(1.0 + r[idx])
            c = e[-1] ** ANN - 1.0
            d = (e / np.maximum.accumulate(e) - 1.0).min()
            out[i] = c / abs(d)
        return out

    cb = boot_stats(R_base)
    pvals = {}
    boot_d = {}
    for a in VARIANTS:
        ca = boot_stats(R[a])
        g = ca - cb
        pvals[a] = float((g <= 0).mean())
        boot_d[a] = {"p05": round(float(np.percentile(g, 5)), 3),
                     "median": round(float(np.median(g)), 3),
                     "p95": round(float(np.percentile(g, 95)), 3)}

    order = sorted(VARIANTS, key=lambda a: pvals[a])
    holm = {}
    for i, a in enumerate(order):
        thr = 0.10 / (len(order) - i)
        holm[a] = {"rank": i + 1, "p": round(pvals[a], 4), "thr": round(thr, 4),
                   "pass": bool(pvals[a] <= thr)}

    # ---------------- 반쪽 분할 ----------------
    for a in VARIANTS:
        for lab, msk in (("h1", cal <= pd.Timestamp(HALF)), ("h2", cal > pd.Timestamp(HALF))):
            cs = curve(R[a][msk], cal[msk])[2]
            bs = curve(R_base[msk], cal[msk])[2]
            cells[a].setdefault("halves", {})[lab] = round(cs - bs, 4)

    # ---------------- 판정 ----------------
    for a in VARIANTS:
        c = cells[a]
        crit = {
            "c1_dcalmar": c["d_calmar"] >= 0.030,
            "c2_dmdd": c["d_mdd"] >= 2.0,
            "c3_dcagr": c["d_cagr"] >= -0.50,
            "c4_holm": holm[a]["pass"],
            "c5_halves": (c["halves"]["h1"] > 0) and (c["halves"]["h2"] > 0),
        }
        c["criteria"] = crit
        c["pass"] = all(crit.values())

    # ---------------- B0 / B1 ----------------
    bench = {}
    for lab, w in (("B0", {"SPX": 1.0, "B10": 0.0}), ("B1", {"SPX": 0.6, "B10": 0.4})):
        wf = pd.DataFrame(w, index=wC.index)
        r = sim(rmat_all[["SPX", "BOND"]], wf.rename(columns={"B10": "BOND"}), 0.0)
        rt = wf.rename(columns={"B10": "BOND"}).reindex(cal).ffill().fillna(0.0)
        toB = rt.diff().abs().sum(axis=1).fillna(0.0).to_numpy(float)
        rr = r.reindex(cal).fillna(0.0).to_numpy(float) - toB * BPS / 1e4
        cc = curve(rr, cal)
        bench[lab] = {"cagr": round(cc[0], 3), "mdd": round(cc[1], 3), "calmar": round(cc[2], 4)}

    out = {
        "prereg_sha": "570df5e",
        "window": [str(cal[0].date()), str(cal[-1].date())],
        "n_days": NN,
        "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                 "exe": "MOC", "bps": BPS, "half": HALF, "boot": B_BOOT, "block": BLOCK, "seed": SEED},
        "baseline": {"assets": list(ASSETS_T), "cagr": round(c_base[0], 3), "mdd": round(c_base[1], 3),
                     "calmar": round(c_base[2], 4), "k_mean": round(k_bar_base, 3),
                     "t_notional_mean": round(notional_base, 3),
                     "turnover_yr": round(float(base["to"].reindex(cal).mean()) * 252.0, 2)},
        "cells": cells,
        "p_boot": {a: round(pvals[a], 4) for a in VARIANTS},
        "boot_dcalmar": boot_d,
        "holm": holm,
        "B0_B1": bench,
        "verdict": {
            "any_pass": any(cells[a]["pass"] for a in VARIANTS),
            "passing": [a for a in VARIANTS if cells[a]["pass"]],
            "best_dcalmar": max(VARIANTS, key=lambda a: cells[a]["d_calmar"]),
            "best_dcalmar_val": round(max(cells[a]["d_calmar"] for a in VARIANTS), 4),
        },
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    cols = {"date": cal, "lb1_base": R_base}
    for a in VARIANTS:
        cols[f"lb1_no_{a}"] = R[a]
    pd.DataFrame(cols).to_csv(HERE / "daily.csv", index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
