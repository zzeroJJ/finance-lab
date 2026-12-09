#!/usr/bin/env python3
"""q137 — 주요 통화쌍 12개월 추세 슬리브를 LB1에 더하면 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q137_fx_momentum.
LB1은 보드 사양 그대로: 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, 회전 5bp, MOC.
바꾸는 것은 자본 배분 하나: r_c = (1−c)·r_LB1 + c·(T-bill + r_FX).
통화 슬리브: EUR·JPY·GBP·CAD·CHF, f = clip(r12/(σ12·√12), −1, 1), W ∝ f/σ12 (Σ|W|=1),
k_FX = clip(0.08/σ36_sleeve, 0, 3). 캐리 없음(모멘텀만).
창 2004-01-02~2026-10-23 (FRED H.10 종료).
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

LO, HI = "2004-01-02", "2026-10-23"
HALF = "2015-06-30"
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 21, 137
BASE_H = (1, 3, 12)
PRIMARY = "c_0.10"
CELLS = {"c_0.10": 0.10, "c_0.20": 0.20}
FX = {"EUR": ("dexuseu_fred_1d.csv", "DEXUSEU", +1),
      "JPY": ("dexjpus_fred_1d.csv", "DEXJPUS", -1),
      "GBP": ("dexusuk_fred_1d.csv", "DEXUSUK", +1),
      "CAD": ("dexcaus_fred_1d.csv", "DEXCAUS", -1),
      "CHF": ("dexszus_fred_1d.csv", "DEXSZUS", -1)}


def load_fx(name, fn, col, sign) -> pd.Series:
    d = pd.read_csv(A.RAW / fn)
    d[col] = pd.to_numeric(d[col], errors="coerce")
    s = pd.Series(d[col].to_numpy(float), index=pd.to_datetime(d["observation_date"]))
    s = s[~s.index.duplicated(keep="last")].sort_index().dropna()
    lvl = s if sign > 0 else 1.0 / s
    return lvl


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
    tb_d = tb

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
    k_fixed = float(k_d[(k_d.index >= LO)].mean())

    # ---------------- 통화 슬리브 ----------------
    fx_lvl = {}
    for k, (fn, col, sgn) in FX.items():
        fx_lvl[k] = load_fx(k, fn, col, sgn).reindex(cal).ffill()
    fx_ret = pd.DataFrame({k: v.pct_change() for k, v in fx_lvl.items()}, index=cal).fillna(0.0)
    # 월별 수익(결정구간)
    # 월 수익 = 직전 결정일 다음날부터 이번 결정일까지의 일별 수익 복리
    fx_m = pd.DataFrame(0.0, index=Dm, columns=list(FX))
    for k in FX:
        ser = fx_ret[k]
        vals, prev = [], None
        for d in Dm:
            lo = ser.index[0] if prev is None else prev + pd.Timedelta(days=1)
            seg = ser[(ser.index >= lo) & (ser.index <= d)]
            vals.append(float((1.0 + seg).prod() - 1.0))
            prev = d
        fx_m[k] = vals
    # 신호: 12개월 로그 수익, 12개월 월수익 표준편차
    sig12 = fx_m.rolling(12, min_periods=12).std() * np.sqrt(12.0)
    r12 = pd.DataFrame(index=Dm)
    for k in FX:
        lvl = fx_lvl[k].reindex(Dm)
        lvl = lvl.ffill()
        r12[k] = np.log(lvl / lvl.shift(12))
    f_fx = (r12 / sig12).clip(-1.0, 1.0)
    invfx = 1.0 / sig12
    raw = f_fx * invfx
    W = raw.div(raw.abs().sum(axis=1), axis=0).fillna(0.0)

    # 슬리브 월 수익: 직전 결정일 가중을 그 달에 적용(당일 가중 적용 금지)
    sleeve_m = (W.shift(1) * fx_m).sum(axis=1)
    sig36 = sleeve_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kfx = (VOL_TGT / sig36).clip(upper=VOL_CAP).shift(1).fillna(1.0)
    sleeve_mk = kfx * sleeve_m

    # 일별 적용: 결정일 다음 거래일부터 그 달 가중
    fx_daily = pd.Series(0.0, index=cal)
    pos_dm = {d: i for i, d in enumerate(Dm)}
    start_idx = {}
    for i, d in enumerate(Dm):
        j = cal.searchsorted(d, side="right")
        start_idx[d] = j
    to_fx = pd.Series(0.0, index=Dm)
    prev_w = None
    for i, d in enumerate(Dm):
        j0 = start_idx[d]
        j1 = start_idx[Dm[i + 1]] if i + 1 < len(Dm) else len(cal)
        if j0 >= len(cal):
            continue
        w = (kfx.iloc[i] * W.iloc[i]).to_numpy(float)
        seg = fx_ret.iloc[j0:j1]
        if len(seg) == 0:
            continue
        fx_daily.iloc[j0:j1] = seg.to_numpy(float) @ w
        if prev_w is not None:
            to_fx.iloc[i] = float(np.abs(w - prev_w).sum())
        prev_w = w
    cost_fx = pd.Series(0.0, index=cal)
    for i, d in enumerate(Dm):
        j = start_idx[d]
        if j < len(cal) and to_fx.iloc[i] > 0:
            cost_fx.iloc[j] = to_fx.iloc[i] * BPS / 1e4
    fx_excess = fx_daily - cost_fx

    def mets(x: pd.Series) -> dict:
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date())}

    # ---------------- LB1 기준 판 ----------------
    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
    mix = 0.5 * rC + 0.5 * rT2
    r_lb1 = LEV * mix - (LEV - 1.0) * (tb + SPREAD / 252.0)

    U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
    U = U[(U >= cal[0]) & (U <= cal[-1])]
    tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                        "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                        "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                        "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                        "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
    to = tgt.diff().abs().sum(axis=1).fillna(0.0)
    cost = pd.Series(0.0, index=cal)
    cost.loc[U[U >= Dm[0]]] = (to[U >= Dm[0]].to_numpy(float) * LEV * BPS / 1e4)
    r_lb1 = r_lb1 - cost

    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    basis = {"c0": mets(rC),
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

    out = {"prereg_sha": os.environ.get("PREREG_SHA", ""), "window": [LO, HI], "half_split": HALF,
           "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                    "bps": BPS, "exe": "MOC", "k_fixed_mean": round(k_fixed, 3),
                    "fx": {k: v[1] for k, v in FX.items()}, "fx_carry": "none"},
           "cells": {}, "basis": basis,
           "base": {"book": mets(r_lb1), "T": mets(rT_m), "T2": mets(rT2),
                    "fx_sleeve": mets(fx_excess), "fx_sleeve_unscaled": mets(sleeve_m),
                    "k_fx_mean": round(float(kfx.mean()), 3),
                    "gross_fx": round(float((kfx * W.abs().sum(axis=1)).mean()), 3),
                    "turnover_yr": round(float(to_fx.mean()) * 12.0, 2),
                    "corr_fx_lb1": round(float(pd.concat([fx_excess, r_lb1], axis=1).loc[LO:HI].corr().iloc[0, 1]), 3),
                    "corr_fx_c0": round(float(pd.concat([fx_excess, rC], axis=1).loc[LO:HI].corr().iloc[0, 1]), 3),
                    "fx_vol": round(float(fx_excess.loc[LO:HI].std() * np.sqrt(252) * 100), 2),
                    "k_fx_max": round(float(kfx.max()), 3),
                    "k_cap_share": round(float((kfx.reindex(Dm[Dm >= LO]) >= VOL_CAP - 1e-9).mean()), 3)}}

    RET = {"base": r_lb1}
    rng = np.random.default_rng(SEED)
    for lab, c in CELLS.items():
        r = (1.0 - c) * r_lb1 + c * (tb + fx_excess)
        RET[lab] = r
        b, cand = r_lb1, r
        common = cand.index.intersection(b.index)
        x, y = cand.reindex(common).to_numpy(float), b.reindex(common).to_numpy(float)
        n = len(common)
        nb = n // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cm(x[sel]) - cm(y[sel])
        cell = {"c": c, "book": mets(r),
                "p_dcalmar": round(float((diffs <= 0).mean()), 3),
                "half": {"h1": round(half(r, LO, HALF) - half(b, LO, HALF), 3),
                         "h2": round(half(r, HALF, HI) - half(b, HALF, HI), 3)},
                "d": {"dcagr": round(mets(r)["cagr"] - mets(b)["cagr"], 2),
                      "dmdd": round(mets(r)["mdd"] - mets(b)["mdd"], 2),
                      "dcalmar": round(mets(r)["calmar"] - mets(b)["calmar"], 3)}}
        cell["pass"] = bool(cell["d"]["dcalmar"] >= 0.030 and cell["d"]["dmdd"] >= 0.0
                            and cell["d"]["dcagr"] >= -0.5 and cell["p_dcalmar"] <= 0.10
                            and cell["half"]["h1"] > 0 and cell["half"]["h2"] > 0)
        out["cells"][lab] = cell
        print(lab, cell["book"], cell["d"], cell["p_dcalmar"], cell["half"], "PASS" if cell["pass"] else "fail", flush=True)

    # 연도별
    yr = {}
    for lab, r in RET.items():
        yr[lab] = (1.0 + r[(r.index >= LO) & (r.index <= HI)]).groupby(r[(r.index >= LO) & (r.index <= HI)].index.year).prod() - 1.0
    out["yearly"] = {k: {str(i): round(float(v) * 100, 2) for i, v in s.items()} for k, s in yr.items()}

    # 노출 상관·연도 요약 외
    sm = sleeve_mk.reindex(Dm).dropna()
    out["fx_yearly"] = {str(y): round(float((1.0 + g).prod() - 1.0) * 100, 2) for y, g in sm.groupby([d.year for d in sm.index])}
    pre = sm[sm.index < pd.Timestamp(LO)]
    out["fx_pre_window"] = {"cagr": round(float((1.0 + pre).prod() ** (12.0 / len(pre)) - 1.0) * 100, 2), "n_months": int(len(pre))}
    out["judge"] = {"primary": PRIMARY, "pass": out["cells"][PRIMARY]["pass"],
                    "any": any(v["pass"] for v in out["cells"].values())}
    print("BASE", out["base"]["book"], "fx", out["base"]["fx_sleeve"], "k_fx", out["base"]["k_fx_mean"],
          "corr", out["base"]["corr_fx_lb1"], flush=True)
    print("BASIS", basis, flush=True)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
