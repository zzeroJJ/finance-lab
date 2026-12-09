#!/usr/bin/env python3
"""q138 — 신용 스프레드(Baa−10년) z로 LB1 배율을 조절하면 MDD가 얕아져 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q138_credit_state.

LB1은 보드 사양 그대로: 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, 회전 5bp, MOC.
바꾸는 것은 배율 하나. 결정일 t의 z로 게이트 g = clip(1 − c·z, 0.55, 1.45), L = 1.64·g.
z = (s_t − mean120(s))/sd120(s), s_t = 결정일 전일 이하 마지막 BAA10Y 관측값(최소 60개월).
창 1991-01-02~2026-11-30 (BAA10Y 60개월 워밍업이 1991-01에 끝난다).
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

LO, HI = "1991-01-02", "2026-11-30"
HALF = "2008-12-31"
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 21, 138
BASE_H = (1, 3, 12)
CELLS = {"c_0.15": 0.15, "c_0.30": 0.30}
PRIMARY = "c_0.15"
GLO, GHI = 0.55, 1.45


def load_baa() -> pd.Series:
    d = pd.read_csv(A.RAW / "baa10y_fred.csv")
    d["BAA10Y"] = pd.to_numeric(d["BAA10Y"], errors="coerce")
    s = pd.Series(d["BAA10Y"].to_numpy(float), index=pd.to_datetime(d["observation_date"]))
    s = s.dropna()
    return s[~s.index.duplicated(keep="last")].sort_index()


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= LO) | (cal >= cal[0])]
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
    k_fixed = float(k_d[(k_d.index >= LO)].mean())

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

    # ---------------- 신용 스프레드 게이트 ----------------
    baa = load_baa()
    bidx = baa.index
    lag = 1  # 결정일 전일 이하 마지막 관측값
    s_dec = []
    for d in Dm:
        cut = baa.index.searchsorted(d - pd.Timedelta(days=lag), side="right") - 1
        s_dec.append(baa.iloc[cut] if cut >= 0 else np.nan)
    s_dec = pd.Series(s_dec, index=Dm, dtype=float)
    mu = s_dec.rolling(120, min_periods=60).mean()
    sd = s_dec.rolling(120, min_periods=60).std()
    z_dec = (s_dec - mu) / sd
    z_d = pd.Series(at(z_dec.dropna(), cal), index=cal).ffill()

    def gate(c: float) -> pd.Series:
        g = (1.0 - c * z_d).clip(lower=GLO, upper=GHI)
        return g.fillna(1.0)

    def mets(x: pd.Series) -> dict:
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date())}

    def book(g: pd.Series) -> pd.Series:
        L = LEV * g
        r = L * mix - (L - 1.0) * (tb + SPREAD / 252.0)
        return r - L * to * BPS / 1e4

    base = book(pd.Series(1.0, index=cal))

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

    # 진단
    zg = z_d[(z_d.index >= LO)].dropna()
    g015, g030 = gate(0.15), gate(0.30)
    def g_at(g: pd.Series, ds) -> dict:
        out = {}
        for d in ds:
            v = g.reindex([pd.Timestamp(d)])
            out[d] = round(float(v.iloc[0]), 3) if len(v) and np.isfinite(v.iloc[0]) else None
        return out
    diag = {"z_mean": round(float(zg.mean()), 3), "z_sd": round(float(zg.std()), 3),
            "z_min": round(float(zg.min()), 3), "z_max": round(float(zg.max()), 3),
            "s_mean": round(float(s_dec[s_dec.index >= LO].mean()), 3),
            "g015_mean": round(float(g015[(g015.index >= LO)].mean()), 3),
            "g030_mean": round(float(g030[(g030.index >= LO)].mean()), 3),
            "g015_gt1_share": round(float((g015[(g015.index >= LO)] > 1.0).mean()), 3),
            "g030_gt1_share": round(float((g030[(g030.index >= LO)] > 1.0).mean()), 3),
            "g015_floor_share": round(float((g015[(g015.index >= LO)] <= GLO + 1e-9).mean()), 3),
            "g015_cap_share": round(float((g015[(g015.index >= LO)] >= GHI - 1e-9).mean()), 3),
            "g015_key": g_at(g015, ["2008-09-30", "2009-03-31", "2020-03-31", "2022-06-30"]),
            "g030_key": g_at(g030, ["2008-09-30", "2009-03-31", "2020-03-31", "2022-06-30"])}

    out = {"prereg_sha": os.environ.get("PREREG_SHA", ""), "window": [LO, HI], "half_split": HALF,
           "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                    "bps": BPS, "exe": "MOC", "k_fixed_mean": round(k_fixed, 3),
                    "signal": "BAA10Y", "lag_days": lag, "z_window": 120, "z_min": 60,
                    "gate": [GLO, GHI]},
           "diag": diag, "basis": basis,
           "base": {"book": mets(base), "T": mets(rT_m), "T2": mets(rT2),
                    "grossT": round(float((k_d * wT_m.abs().sum(axis=1)).reindex(cal).ffill().mean()), 3),
                    "turnover_yr": round(float(to.mean()) * 252.0, 2)},
           "cells": {}}

    RET = {"base": base}
    rng = np.random.default_rng(SEED)
    for lab, c in CELLS.items():
        r = book(gate(c))
        RET[lab] = r
        b, cand = base, r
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
        m_r, m_b = mets(r), mets(base)
        cell = {"c": c, "book": m_r,
                "p_dcalmar": round(float((diffs <= 0).mean()), 3),
                "se": round(float(diffs.std()), 4),
                "mde": round(float(2.802 * diffs.std()), 3),
                "half": {"h1": round(half(r, LO, HALF) - half(b, LO, HALF), 3),
                         "h2": round(half(r, HALF, HI) - half(b, HALF, HI), 3)},
                "d": {"dcagr": round(m_r["cagr"] - m_b["cagr"], 2),
                      "dmdd": round(m_r["mdd"] - m_b["mdd"], 2),
                      "dcalmar": round(m_r["calmar"] - m_b["calmar"], 3)}}
        cell["pass"] = bool(cell["d"]["dcalmar"] >= 0.030 and cell["d"]["dmdd"] >= 2.0
                            and cell["d"]["dcagr"] >= -0.5 and cell["p_dcalmar"] <= 0.10
                            and cell["half"]["h1"] > 0 and cell["half"]["h2"] > 0)
        out["cells"][lab] = cell
        print(lab, m_r, cell["d"], cell["p_dcalmar"], cell["half"], "PASS" if cell["pass"] else "fail", flush=True)

    # 연도별 (주 칸)
    yr = {}
    yb = (1.0 + base).groupby(base.index.year).prod() - 1.0
    yp = (1.0 + RET[PRIMARY]).groupby(RET[PRIMARY].index.year).prod() - 1.0
    for k in yb.index:
        yr[str(int(k))] = [round(float(yb[k]) * 100, 2), round(float(yp[k]) * 100, 2)]
    out["yearly_base_vs_primary"] = yr

    # MDE: ΔCalmar 표본 표준편차로 근사
    d_ = out["cells"][PRIMARY]["d"]["dcalmar"]
    out["primary_pass"] = out["cells"][PRIMARY]["pass"]

    pd.DataFrame({"base": base, "c_0.15": RET["c_0.15"], "c_0.30": RET["c_0.30"],
                  "g015": g015, "g030": g030, "z": z_d}).to_csv(HERE / "daily.csv")

    out["judge"] = {"pass": bool(out["primary_pass"]),
                    "verdict": "채택" if out["primary_pass"] else "미달",
                    "note": "신용 스프레드(Baa−10년) 배율 게이트 축을 닫는다" if not out["primary_pass"] else ""}

    with open(HERE / "result.json", "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: out[k] for k in ("diag", "basis", "base", "primary_pass")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
