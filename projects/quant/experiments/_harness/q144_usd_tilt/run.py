#!/usr/bin/env python3
"""q144 — T 다리 안에서 달러 비중을 1.5·2.0배로 키우면 LB1 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q144_usd_tilt (커밋 1bf0137).

T 다리 w_i = f_i·(1/σ12_i) 정규화(Σ ≤ 1). 틸트 m_i(USD) 적용 후 총노출 g = Σw 보존:
w'_i = g·(m_i·w_i)/Σ_j(m_j·w_j).
칸 m ∈ {1.5, 2.0}. 위약 진단: m=2.0을 다른 다리 넷에 각각.
LB1 = 1.64·mix − 0.64·(tb+2.0%/252) − 1.64·회전·5bp, mix = 0.5·C0 + 0.5·T'.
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
TILT = {"m1.5": ("USD", 1.5), "m2.0": ("USD", 2.0)}
PLACEBO = {f"p_{a}": (a, 2.0) for a in ("SPX", "BOND", "GOLD", "COM")}
B_BOOT, BLOCK, SEED = 2000, 252, 144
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


def tilt_w(w: pd.DataFrame, leg: str, mult: float) -> pd.DataFrame:
    """총노출 g = Σw 보존, leg만 mult배."""
    g = w.sum(axis=1)
    mm = pd.Series(1.0, index=w.columns)
    mm[leg] = mult
    num = w.mul(mm, axis=1)
    den = num.sum(axis=1)
    out = num.div(den.replace(0, np.nan), axis=0).mul(g, axis=0)
    return out.fillna(w)


def build(tilt: tuple[str, float] | None = None):
    """칸 하나의 LB1 곡선. tilt가 있으면 T 다리 가중을 틸트."""
    assets = ASSETS_T
    rmat = rmat_all[list(assets)]
    wT_m = weights_T(Dm, assets)
    if tilt is not None:
        wT_m = tilt_w(wT_m, tilt[0], tilt[1])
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
    base = build(None)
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
    base_turn = float(base["to"].reindex(cal).mean()) * 252.0

    cells = {}
    R = {"base": R_base}
    for name, tilt in list(TILT.items()) + list(PLACEBO.items()):
        d = build(tilt)
        r = lb1_from(d)
        R[name] = r
        c = curve(r, cal)
        cells[name] = {
            "leg": tilt[0], "mult": tilt[1],
            "cagr": round(c[0], 3), "mdd": round(c[1], 3), "calmar": round(c[2], 4),
            "d_cagr": round(c[0] - c_base[0], 3), "d_mdd": round(c[1] - c_base[1], 3),
            "d_calmar": round(c[2] - c_base[2], 4),
            "k_mean": round(float(d["k"].reindex(cal).mean()), 3),
            "t_notional_mean": round(float((d["k"].reindex(cal) * d["wT"].reindex(cal).sum(axis=1)).mean()), 3),
            "w_mean": {x: round(float(d["wT"][x].reindex(cal).mean()), 3) for x in ASSETS_T},
            "turnover_yr": round(float(d["to"].reindex(cal).mean()) * 252.0, 2),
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
            dd = (e / np.maximum.accumulate(e) - 1.0).min()
            out[i] = c / abs(dd)
        return out

    cb = boot_stats(R_base)
    pvals, boot_d = {}, {}
    for name in R:
        if name == "base":
            continue
        ca = boot_stats(R[name])
        g = ca - cb
        pvals[name] = float((g <= 0).mean())
        boot_d[name] = {"p05": round(float(np.percentile(g, 5)), 3),
                        "median": round(float(np.median(g)), 3),
                        "p95": round(float(np.percentile(g, 95)), 3)}

    # ---------------- 반쪽 분할 ----------------
    for name in R:
        if name == "base":
            continue
        for lab, msk in (("h1", cal <= pd.Timestamp(HALF)), ("h2", cal > pd.Timestamp(HALF))):
            cs = curve(R[name][msk], cal[msk])[2]
            bs = curve(R_base[msk], cal[msk])[2]
            cells[name].setdefault("halves", {})[lab] = round(cs - bs, 4)

    # ---------------- 판정 (m=2.0 주 칸) ----------------
    pri = cells["m2.0"]
    crit = {
        "c1_dcalmar": pri["d_calmar"] >= 0.030,
        "c2_dmdd": pri["d_mdd"] >= 2.0,
        "c3_dcagr": pri["d_cagr"] >= -0.50,
        "c4_p": pvals["m2.0"] <= 0.10,
        "c5_halves": (pri["halves"]["h1"] > 0) and (pri["halves"]["h2"] > 0),
    }
    pri["criteria"] = crit
    pri["p"] = round(pvals["m2.0"], 4)
    pri["pass"] = all(crit.values())
    sec = cells["m1.5"]
    sec["p"] = round(pvals["m1.5"], 4)
    for name in PLACEBO:
        cells[name]["p"] = round(pvals[name], 4)

    # ---------------- 낙폭 진단: 해별 수익과 낙폭 골 ----------------
    def dd_peak(r):
        e = np.cumprod(1.0 + r)
        peak = np.maximum.accumulate(e)
        i = int(np.argmin(e / peak - 1.0))
        j = int(np.argmax(e[:i + 1])) if i > 0 else 0
        return str(cal[j].date()), str(cal[i].date()), float(e[i] / peak[i] - 1.0) * 100.0

    yrs = {}
    for y in (2008, 2015, 2020, 2022):
        msk = np.array([d.year == y for d in cal])
        yrs[str(y)] = {
            "base": round(float(np.prod(1.0 + R_base[msk]) - 1.0) * 100.0, 2),
            "m2.0": round(float(np.prod(1.0 + R["m2.0"][msk]) - 1.0) * 100.0, 2),
            "m1.5": round(float(np.prod(1.0 + R["m1.5"][msk]) - 1.0) * 100.0, 2),
        }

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
        "prereg_sha": "1bf0137",
        "window": [str(cal[0].date()), str(cal[-1].date())],
        "n_days": NN,
        "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                 "exe": "MOC", "bps": BPS, "half": HALF, "boot": B_BOOT, "block": BLOCK, "seed": SEED,
                 "tilt": "w'_i = g·m_i·w_i / Σ_j m_j·w_j, g = Σw"},
        "baseline": {"cagr": round(c_base[0], 3), "mdd": round(c_base[1], 3), "calmar": round(c_base[2], 4),
                     "k_mean": round(k_bar_base, 3), "t_notional_mean": round(notional_base, 3),
                     "turnover_yr": round(base_turn, 2),
                     "w_mean": {x: round(float(base["wT"][x].reindex(cal).mean()), 3) for x in ASSETS_T},
                     "dd_peak": dd_peak(R_base)},
        "cells": cells,
        "p_boot": {k: round(v, 4) for k, v in pvals.items()},
        "boot_dcalmar": boot_d,
        "yearly": yrs,
        "B0_B1": bench,
        "verdict": {"pass": pri["pass"], "criteria": crit,
                    "placebo_beaten_by_all": all(cells["m2.0"]["d_calmar"] > cells[k]["d_calmar"] for k in PLACEBO)},
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    cols = {"date": cal, "lb1_base": R_base}
    for name in R:
        if name != "base":
            cols[f"lb1_{name}"] = R[name]
    pd.DataFrame(cols).to_csv(HERE / "daily.csv", index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
