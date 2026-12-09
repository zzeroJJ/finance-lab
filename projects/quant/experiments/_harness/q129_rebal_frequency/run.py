#!/usr/bin/env python3
"""q129 — T 다리 결정 주기를 주간·격주로 줄이면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q129_rebal_frequency.
규칙은 보드 사양 그대로: LB1 = 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k_T (T − T-bill),
k_T = clip(0.08/σ36, 0, 3), 조달 T-bill + 2.0%/yr, 회전 5bp, MOC.
바꾸는 것은 T 다리 결정 주기 하나다: 월간(기준) · 주간 · 격주.
C0 다리는 모든 판에서 월 1회 그대로 둔다.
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
B_BOOT, BLOCK, SEED = 2000, 21, 129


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
        """dates 시점에 마지막으로 알려진 값(asof)."""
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

    # ---------------- 월간 신호·k (모든 판의 공통 기준) ----------------
    tbx_m = at(tb_px, Dm)
    f_m = pd.DataFrame(0.0, index=Dm, columns=list(ASSETS_T))
    cnt = pd.DataFrame(0, index=Dm, columns=list(ASSETS_T))
    for hh in (1, 3, 12):
        base_d = Dm - pd.DateOffset(months=hh)
        for a in ASSETS_T:
            r_h = at(px[a], Dm) / at(px[a], base_d) - 1.0
            if a in EXC:
                r_h = r_h - (tbx_m / at(tb_px, base_d) - 1.0)
            r_h = np.where(np.isfinite(r_h), r_h, np.nan)
            f_m[a] += np.where(r_h > 0, 1.0, 0.0) * np.isfinite(r_h)
            cnt[a] += np.isfinite(r_h).astype(int)
    f_m = f_m / cnt.replace(0, np.nan)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS_T:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
    wT_m = (f_m * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)

    rT_m = sim(rmat, wT_m, 0.0)
    tb_d = tb.reindex(cal).fillna(0.0)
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

    # ---------------- 결정일 격자 ----------------
    iso = cal.isocalendar()
    wk = pd.Series(list(zip(iso.year.to_numpy(), iso.week.to_numpy())), index=cal)
    week_last = pd.DatetimeIndex([g.index[-1] for _, g in wk.groupby(wk.to_numpy(), sort=True)])
    week_last = week_last[week_last >= "1991-01-31"]
    DW = week_last
    DB = pd.DatetimeIndex(list(DW)[::2])

    def targets_T(D: pd.DatetimeIndex) -> pd.DataFrame:
        tbx = at(tb_px, D)
        f = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for hh in (1, 3, 12):
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS_T:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                f[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        f = f / cc.replace(0, np.nan)
        inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
        w = (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)
        return w

    def mets(x: pd.Series) -> dict:
        y = x[(x.index >= LO) & (x.index <= HI)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date())}

    def book(D: pd.DatetimeIndex, label: str) -> dict:
        wT = targets_T(D)
        rT = sim(rmat, wT, 0.0)
        kd = k_d.reindex(cal).ffill()
        rT2 = tb_d + kd * (rT - tb_d)
        mix = 0.5 * rC + 0.5 * rT2.reindex(cal).fillna(0.0)
        r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)

        # 회전 비용: 혼합 목표 비중 변화 (T 결정일 ∪ 월말 결정일)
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
        return {"label": label, "book": mets(r), "T": mets(rT), "T2": mets(rT2), "mix": mets(mix),
                "k_mean": round(float(kd[(kd.index >= LO)].mean()), 3), "grossT": round(float(wT.where(wT > 0).sum(axis=1).mean()), 3), "to_yr": round(float(to[U >= D[0]].mean() * (252.0 / 5.0 if label == "weekly" else (126.0 / 5.0 if label == "biweekly" else 12.0))), 2),
                "ret": win, "cost_drag_pct": round(float(cost[(cost.index >= LO) & (cost.index <= HI)].sum() * 100), 2)}

    out = {"prereg_sha": None, "window": [LO, HI],
           "spec": {"lev": LEV, "vol_k_tgt": VOL_K_TGT, "vol_k_cap": VOL_K_CAP, "spread": SPREAD,
                    "bps": BPS, "vol_def": "12 monthly decision-interval std, asof", "exe": "MOC"},
           "cells": {}, "basis": {}}

    base = book(Dm, "monthly")
    out["cells"]["monthly"] = {k: v for k, v in base.items() if k not in ("ret",)}

    # 기준선 B0·B1 (같은 창)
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

    rng = np.random.default_rng(SEED)
    for lab, D in (("weekly", DW), ("biweekly", DB)):
        c = book(D, lab)
        ret = c.pop("ret")
        b = base["ret"]
        common = ret.index.intersection(b.index)
        x, y = ret.reindex(common).to_numpy(float), b.reindex(common).to_numpy(float)
        n = len(common)
        nb = n // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            def cm(z):
                e = np.cumprod(1.0 + z)
                cg = e[-1] ** (252.0 / len(z)) - 1.0
                dd = float((e / np.maximum.accumulate(e) - 1.0).min())
                return cg / abs(dd)
            diffs[i] = cm(x[sel]) - cm(y[sel])
        c["p_dcalmar"] = round(float((diffs <= 0).mean()), 3)
        c["half"] = {"h1": round(half(ret, LO, HALF) - half(b, LO, HALF), 3),
                     "h2": round(half(ret, HALF, HI) - half(b, HALF, HI), 3)}
        c["d"] = {"dcagr": round(c["book"]["cagr"] - base["book"]["cagr"], 2),
                  "dmdd": round(c["book"]["mdd"] - base["book"]["mdd"], 2),
                  "dcalmar": round(c["book"]["calmar"] - base["book"]["calmar"], 3)}
        out["cells"][lab] = c
        print(lab, c["book"], c["d"], c["p_dcalmar"], c["half"], "TO", c["to_yr"], "drag", c["cost_drag_pct"], flush=True)

    # ---------------- 판정 ----------------
    passed = []
    for lab in ("weekly", "biweekly"):
        c = out["cells"][lab]
        ok = (c["d"]["dcalmar"] >= 0.030 and c["d"]["dmdd"] >= 0.0 and c["d"]["dcagr"] >= -0.5
              and c["p_dcalmar"] <= 0.10 and c["half"]["h1"] > 0 and c["half"]["h2"] > 0)
        c["pass"] = bool(ok)
        if ok:
            passed.append(lab)
    mdds = [out["cells"][k]["book"]["mdd"] for k in ("weekly", "biweekly")]
    good = [out["cells"][k]["book"]["mdd"] for k in out["cells"] if k != "monthly"]
    out["judge"] = {"passed": passed,
                    "verdict": ("채택" if passed else "미달"),
                    "note": ("둘 다 미달이면 결정 주기 축을 닫는다" if not passed else "조건 충족 칸 채택")}
    (HERE / os.environ.get("Q129_OUT", "result.json")).write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str),
                                                                  encoding="utf-8")
    print("JUDGE", out["judge"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
