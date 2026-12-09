#!/usr/bin/env python3
"""q130 — T 다리를 부호 있는 TSMOM(장단 양방향)으로 바꾸면 LB1의 Calmar·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q130_signed_tsmom.
기준(하한 0): f_i = (1[r1>0]+1[r3>0]+1[r12>0])/3, W_i = f_i (1/σ12_i) / Σ(1/σ12_j).
부호 판    : f_i = (sgn r1 + sgn r3 + sgn r12)/3 ∈ [−1,1], W_i = f_i (1/σ12_i) / Σ|f_j (1/σ12_j)|.
LB1 = 1.64 × (0.5 C0 + 0.5 T′), T′ = T-bill + k (T − T-bill), k = clip(0.08/σ36, 0, 3),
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
B_BOOT, BLOCK, SEED = 2000, 21, 130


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

    # ---------------- 월간 신호 (기준·부호 두 판) ----------------
    tbx_m = at(tb_px, Dm)
    vote = pd.DataFrame(0.0, index=Dm, columns=list(ASSETS_T))
    sgn = pd.DataFrame(0.0, index=Dm, columns=list(ASSETS_T))
    cnt = pd.DataFrame(0, index=Dm, columns=list(ASSETS_T))
    for hh in (1, 3, 12):
        base_d = Dm - pd.DateOffset(months=hh)
        for a in ASSETS_T:
            r_h = at(px[a], Dm) / at(px[a], base_d) - 1.0
            if a in EXC:
                r_h = r_h - (tbx_m / at(tb_px, base_d) - 1.0)
            fin = np.isfinite(r_h)
            vote[a] += np.where(r_h > 0, 1.0, 0.0) * fin
            sgn[a] += np.where(r_h > 0, 1.0, np.where(np.isfinite(r_h), -1.0, 0.0)) * fin
            cnt[a] += fin.astype(int)
    vote = vote / cnt.replace(0, np.nan)
    sgn = sgn / cnt.replace(0, np.nan)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS_T:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)

    wT_long = (vote * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)
    raw = sgn * inv_m
    wT_signed = (raw.div(raw.abs().sum(axis=1), axis=0)).fillna(0.0)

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

    def book(wT: pd.DataFrame) -> dict:
        rT = sim(rmat, wT, 0.0)
        kd = k_series(rT)
        rT2 = tb_d + kd * (rT - tb_d)
        mix = 0.5 * rC + 0.5 * rT2.reindex(cal).fillna(0.0)
        r = LEV * mix - (LEV - 1.0) * (tb_d + SPREAD / 252.0)
        U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
        U = U[(U >= cal[0]) & (U <= cal[-1])]
        kU = pd.Series(at(kd, U), index=U)
        cols = {}
        for a in ASSETS_T:
            c0w = wC_asof["SPX"].reindex(U).fillna(0.0) if a == "SPX" else (
                wC_asof["BOND"].reindex(U).fillna(0.0) if a == "BOND" else 0.0)
            cols[a] = 0.5 * c0w + 0.5 * kU * pd.Series(at(wT[a], U), index=U)
        tgt = pd.DataFrame(cols, index=U)
        to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        cost = pd.Series(0.0, index=cal)
        cost.loc[U] = to.to_numpy(float) * LEV * BPS / 1e4
        r = r - cost
        win = r[(r.index >= LO) & (r.index <= HI)]
        return {"ret": win, "book": metrics(r), "T": metrics(rT), "T2": metrics(rT2), "mix": metrics(mix),
                "k_mean": round(float(kd[(kd.index >= LO)].mean()), 3),
                "gross": round(float(tgt.abs().sum(axis=1).mean()), 3),
                "net": round(float(tgt.sum(axis=1).mean()), 3),
                "grossT": round(float(wT.abs().sum(axis=1).mean()), 3),
                "netT": round(float(wT.sum(axis=1).mean()), 3),
                "cost_drag_pct": round(float(cost[(cost.index >= LO) & (cost.index <= HI)].sum() * 100), 2)}

    base = book(wT_long)
    alt = book(wT_signed)

    # 기준선
    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    basis = {"c0": metrics(rC),
             "B0": metrics(sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)),
             "B1": metrics(sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0))}
    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").loc[LO:HI]
    board = {c: metrics(bd[c].pct_change().fillna(0.0)) for c in ("B0", "B1", "C0", "EQ3T", "LB1")}

    # 부트스트랩 (블록 21일)
    def half(z: pd.Series, lo, hi) -> float:
        y = z[(z.index >= lo) & (z.index <= hi)].fillna(0.0)
        e = (1.0 + y).cumprod()
        d = (y.index[-1] - y.index[0]).days
        c = float(e.iloc[-1] ** (365.25 / d) - 1.0) * 100.0
        mdd = float((e / e.cummax() - 1.0).min()) * 100.0
        return c / abs(mdd)

    common = alt["ret"].index.intersection(base["ret"].index)
    x = alt["ret"].reindex(common).to_numpy(float)
    y = base["ret"].reindex(common).to_numpy(float)
    n = len(common)
    nb = n // BLOCK
    blocks = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)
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

    # 서술용: 연도별 (판정에 쓰지 않는다)
    ya = pd.DataFrame({"base": base["ret"], "signed": alt["ret"]}).dropna()
    yr = ((1.0 + ya).groupby(ya.index.year).prod() - 1.0) * 100.0

    ok = (d["dcalmar"] >= 0.030 and d["dmdd"] >= 0.0 and d["dcagr"] >= -0.5
          and p <= 0.10 and h1 > 0 and h2 > 0)
    out = {"window": [LO, HI], "n": 1, "lev": LEV, "bps": BPS, "spread": SPREAD,
           "spec": "signed TSMOM, Σ|W|=1, k per own σ36, MOC",
           "base": {k: v for k, v in base.items() if k != "ret"},
           "signed": {k: v for k, v in alt.items() if k != "ret"},
           "delta": d, "p_dcalmar": round(p, 3), "half": {"h1": round(h1, 3), "h2": round(h2, 3)},
           "thresholds": {"dcalmar": 0.030, "p": 0.10, "dmdd": 0.0, "dcagr": -0.5},
           "pass": bool(ok), "verdict": "채택" if ok else "미달",
           "basis": basis, "board": board,
           "yearly_pct": {str(i): [round(float(v["base"]), 1), round(float(v["signed"]), 1)] for i, v in yr.iterrows()}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")

    print("창 %s ~ %s (%d행, 배율 %.2f, 5bp, MOC)" % (LO, HI, len(common), LEV))
    for lab, c in (("기준(하한0)", base), ("부호", alt)):
        print("%-10s CAGR %.2f MDD %.2f Calmar %.3f | T %.2f/%.2f k %.3f grossT %.3f netT %.3f gross %.2f net %.2f 비용 %.2f%%"
              % (lab, c["book"]["cagr"], c["book"]["mdd"], c["book"]["calmar"],
                 c["T"]["cagr"], c["T"]["mdd"], c["k_mean"], c["grossT"], c["netT"],
                 c["gross"], c["net"], c["cost_drag_pct"]))
    print("Δ", d, "p", round(p, 3), "half", round(h1, 3), round(h2, 3), "판정", out["verdict"])
    print("기준선", basis)
    print("보드", board)
    print(yr.round(1).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
