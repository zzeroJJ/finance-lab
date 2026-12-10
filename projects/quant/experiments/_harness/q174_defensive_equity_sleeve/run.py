#!/usr/bin/env python3
"""q174 — C0 주식 슬리브 30%를 방어 섹터(XLP·XLU)로 바꾸면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q174_defensive_equity_sleeve.
  A: 주식 = 0.70·SPX TR + 0.30·XLP TR, 결정일 리셋
  B: 주식 = 0.70·SPX TR + 0.30·XLU TR
신호(12개월 SMA·EY·INFL·VOL·F2)는 SPX 기준 그대로. T 다리·혼합 1/2·배율 1.64·
MOC(C0_EXE_LAG=0)·회전 5bp·조달 T-bill+2.0% 동결.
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

LO_WARM = "1988-01-04"
LO = "2004-01-02"
HI = "2026-11-12"          # 판정 창 끝(섹터 조정종가 종료)
HI_SELF = "2026-11-30"     # 자기검정 창 끝
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-12")
VOL_TGT, VOL_CAP, SPREAD, BPS, LEV = 0.08, 3.0, 0.02, 5.0, 1.64
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
HS_BASE = (1, 3, 12)
B_BOOT, BLOCK, SEED = 2000, 252, 174
W = 0.30
CELLS = {"A_XLP": "XLP", "B_XLU": "XLU"}

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI_SELF
os.environ["C0_LIVE_TAIL"] = "1"

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
    y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
            "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
            "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def cagr_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    return float(e[-1] ** (252.0 / len(z)) - 1.0) * 100.0


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cagr_of(z) / abs(dd)


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI_SELF))]

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxp_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    lbma = pd.read_csv(A.RAW / "lbma_gold_pm_1d.csv")
    lbma["date"] = pd.to_datetime(lbma["date"])
    lb = pd.to_numeric(lbma.set_index("date")["close"], errors="coerce").dropna().sort_index()
    J = A.gold.index.min()
    fsc = float(A.gold.loc[J]) / float(lb.asof(J))
    g_all = pd.concat([lb[lb.index < J] * fsc, A.gold]).sort_index()
    g_all = g_all[~g_all.index.duplicated(keep="last")]
    gold_px = g_all.reindex(cal).ffill()
    com_px = S.price("spgsci_yahoo_1d.csv").reindex(cal).ffill()
    usd_px = S.price("dxy_yahoo_1d.csv").reindex(cal).ffill()

    px = {"SPX": spx_px, "BOND": b10_px, "GOLD": gold_px, "COM": com_px, "USD": usd_px}
    rd = {"SPX": r_spx, "BOND": r_b10, "GOLD": gold_px.pct_change().fillna(0.0),
          "COM": com_px.pct_change().fillna(0.0), "USD": usd_px.pct_change().fillna(0.0)}
    rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in ASSETS_T}, index=cal)

    # ---- 방어 섹터 ----
    SEC_DIR = REPO / "data/raw/sector_spdr_1d_20261113"
    sec_px, sec_first = {}, {}
    for k in CELLS.values():
        df = pd.read_csv(SEC_DIR / (k + ".csv"))
        df.columns = [c.strip().lower() for c in df.columns]
        df["date"] = pd.to_datetime(df["date"])
        s = pd.to_numeric(df.set_index("date")["adjclose"], errors="coerce").dropna().sort_index()
        sec_first[k] = str(s.index[0].date())
        sec_px[k] = s.reindex(cal).ffill(limit=5)
    r_sec = {k: v.pct_change().fillna(0.0) for k, v in sec_px.items()}

    def at(p: pd.Series, dates) -> np.ndarray:
        idx = p.index.to_numpy()
        pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
        out = np.full(len(pos), np.nan)
        ok = pos >= 0
        out[ok] = p.to_numpy(float)[pos[ok]]
        return out

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, fin: float = 0.0) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
        if (pos < 0).any():
            raise ValueError("결정일이 달력에 없다")
        exe = {int(p): r for p, r in zip(pos, Tg.to_numpy(float))}
        M = assets.to_numpy(float)
        n_, m_ = M.shape
        h = np.zeros(m_)
        out = np.zeros(n_)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (fin / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    tbx_m = at(tb_px, Dm)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS_T:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv12 = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)
    rat12 = inv12.div(inv12.sum(axis=1), axis=0)

    def sign_score(D: pd.DatetimeIndex, hs) -> pd.DataFrame:
        tbx = at(tb_px, D)
        ff = pd.DataFrame(0.0, index=D, columns=list(ASSETS_T))
        cc = pd.DataFrame(0, index=D, columns=list(ASSETS_T))
        for hh in hs:
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS_T:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(int)
        return (ff / cc.replace(0, np.nan)).fillna(0.0)

    def scale(leg: pd.Series):
        segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
        keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
        sg = pd.Series(segn, index=cal).reindex(keepd)
        per_r = (1.0 + leg.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
        tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                        - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
        sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
        k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
        r2 = tb + k_d * (leg.reindex(cal).fillna(0.0) - tb)
        return r2, k_d

    ss = sign_score(Dm, HS_BASE)
    Wt = (ss * rat12).fillna(0.0)
    rawT = sim(rmat, Wt)
    rT, kd = scale(rawT)
    wT = pd.DataFrame({a: at(Wt[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)

    # ---- C0 목표 ----
    C0T = A.c0_targets(A.monthly_view(0)[0]).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": C0T["S"].to_numpy(float), "B10": C0T["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(C0T["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    Dec = pd.DatetimeIndex(wC.index)
    S_d = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    B_d = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)

    tgtC = pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec)
    rC = sim(rmat[["SPX", "BOND"]], tgtC, 0.004)

    # ---- 슬리브 혼합: 결정일 70/30 리셋, 사이는 드리프트 ----
    def sleeve(sec: str, w: float = W):
        a = np.zeros(len(cal))
        b = np.zeros(len(cal))
        ret = np.zeros(len(cal))
        turn = np.zeros(len(cal))
        wa, wb = 1.0 - w, w
        decset = set(Dec)
        rs = r_spx.to_numpy(float)
        rq = r_sec[sec].to_numpy(float)
        for t, d in enumerate(cal):
            if d in decset:
                turn[t] = abs(1.0 - w - wa) + abs(w - wb)
                wa, wb = 1.0 - w, w
            a[t], b[t] = wa, wb
            ret[t] = wa * rs[t] + wb * rq[t]
            if 1.0 + ret[t] > 0:
                wa = wa * (1.0 + rs[t]) / (1.0 + ret[t])
                wb = wb * (1.0 + rq[t]) / (1.0 + ret[t])
        return pd.Series(ret, index=cal), pd.Series(turn, index=cal)

    tbv = tb.to_numpy(float)
    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    base_w = pd.DataFrame({"SPX": S_d.to_numpy() if False else 0.5 * S_d.to_numpy(),
                           "BOND": 0.5 * B_d.to_numpy()}, index=cal)
    for a in ASSETS_T:
        if a not in base_w:
            base_w[a] = 0.0
        base_w[a] = base_w[a] + 0.5 * kd.to_numpy() * wT[a].to_numpy()
    base_w = base_w[list(ASSETS_T)]
    dd_base = base_w.diff().abs().sum(axis=1).fillna(0.0)
    mix_base = (0.5 * rC + 0.5 * rT).reindex(cal).fillna(0.0)
    r_base = LEV * mix_base.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) \
        - LEV * dd_base.to_numpy(float) * BPS / 1e4
    base = pd.Series(np.where(1.0 + r_base > 0, r_base, -0.999), index=cal)
    b = mets(base)
    b_self = mets(base, LO, HI_SELF)

    def book(rC_leg: pd.Series, sleeve_turn: pd.Series | None = None) -> pd.Series:
        if sleeve_turn is None:
            dd = dd_base.to_numpy(float)
        else:
            dd = dd_base.to_numpy(float) + 0.5 * sleeve_turn.to_numpy(float)
        mix = (0.5 * rC_leg + 0.5 * rT).reindex(cal).fillna(0.0)
        r = LEV * mix.to_numpy(float) - (LEV - 1.0) * (tbv + SPREAD / 252.0) \
            - LEV * dd * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    def boot_p(x: pd.Series, y: pd.Series):
        a_ = x[win].to_numpy(float)
        z = y[win].to_numpy(float)
        nb = len(a_) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        rng = np.random.default_rng(SEED)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(z[sel]) - calmar_of(a_[sel])
        return float((diffs <= 0).mean()), diffs

    b0 = r_spx
    tgt_b1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=Dec)
    b1 = sim(rmat[["SPX", "BOND"]], tgt_b1, 0.0)

    res: dict = {"window": [LO, HI], "n": 2, "lev": LEV, "w": W,
                 "seed": SEED, "thr_calmar": 0.03, "alpha": 0.10, "cells": {}, "diag": {}}
    res["diag"]["LB1_base"] = b
    res["diag"]["LB1_base_self_1130"] = b_self
    res["diag"]["C0_base_1988"] = mets(rC, C0LO, HI)
    res["diag"]["C0_base_window"] = mets(rC)
    res["diag"]["B0"] = mets(b0)
    res["diag"]["B1"] = mets(b1)
    res["diag"]["k_base_mean"] = round(float(kd[win].mean()), 3)
    res["diag"]["turnover_base_yr"] = round(float(dd_base[win].mean()) * 252.0, 2)
    res["diag"]["gross_base_mean"] = round(float(base_w[win].abs().sum(axis=1).mean()), 3)
    res["diag"]["sec_first_date"] = sec_first

    # 베타·변동성 진단
    mr_spx = (1.0 + r_spx).resample("ME").prod() - 1.0
    mr_tb = (1.0 + tb).resample("ME").prod() - 1.0
    beta = {}
    for k in CELLS.values():
        mr = (1.0 + r_sec[k]).resample("ME").prod() - 1.0
        s = ((mr - mr_tb).loc[LO:HI])
        m = ((mr_spx - mr_tb).loc[LO:HI])
        ok = s.notna() & m.notna()
        bt = float(np.cov(s[ok], m[ok])[0, 1] / np.var(m[ok]))
        beta[k] = {"beta": round(bt, 3),
                   "vol_ann": round(float(s.std() * np.sqrt(12.0) * 100.0), 2),
                   "cagr_excess": round(float(((1.0 + s).prod() ** (12.0 / len(s)) - 1.0) * 100.0), 2),
                   "corr_spx": round(float(np.corrcoef(s[ok], m[ok])[0, 1]), 3)}
    res["diag"]["sector"] = beta

    # w=0 항등 점검
    rE_id, _ = sleeve("XLP", 0.0)
    idw = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    id_check = float((rE_id[idw] - r_spx[idw]).abs().max())
    dd5 = {"base": round(float((1.0 + base.loc["2015-08-19":"2015-08-25"]).prod() - 1.0) * 100, 2)}

    for name, sec in CELLS.items():
        rE, sturn = sleeve(sec)
        rCv = sim(pd.DataFrame({"SPX": rE, "BOND": r_b10}, index=cal),
                  pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()}, index=cal).reindex(Dec),
                  0.004)
        ser = book(rCv, sturn)
        o = mets(ser)
        h1 = mets(ser, *H1)
        h2 = mets(ser, *H2)
        p, diffs = boot_p(base, ser)
        lo5, md50, hi95 = np.percentile(diffs, [5, 50, 95])
        mde = float(2.8 * diffs.std())
        # 같은 낙폭 맞춤 배율
        grid = {}
        best = None
        for L in np.round(np.arange(1.00, 2.001, 0.01), 2):
            rL = L * (0.5 * rCv + 0.5 * rT).reindex(cal).fillna(0.0).to_numpy(float) \
                - (L - 1.0) * (tbv + SPREAD / 252.0) \
                - L * (dd_base.to_numpy(float) + 0.5 * sturn.to_numpy(float)) * BPS / 1e4
            mm = mets(pd.Series(np.where(1.0 + rL > 0, rL, -0.999), index=cal))
            gap = abs(mm["mdd"] - b["mdd"])
            if best is None or gap < best[0]:
                best = (gap, float(L), mm)
        res["cells"][name] = {
            "sector": sec,
            "mets": o,
            "d_cagr": round(o["cagr"] - b["cagr"], 2),
            "d_mdd": round(o["mdd"] - b["mdd"], 2),
            "d_calmar": round(o["calmar"] - b["calmar"], 3),
            "halves": {"d_calmar": round(h1["calmar"] - mets(base, *H1)["calmar"], 3),
                       "d_cagr": round(h1["cagr"] - mets(base, *H1)["cagr"], 2),
                       "d_calmar2": round(h2["calmar"] - mets(base, *H2)["calmar"], 3),
                       "d_cagr2": round(h2["cagr"] - mets(base, *H2)["cagr"], 2)},
            "p": round(p, 4), "mde_calmar": round(mde, 3),
            "boot_ci_calmar": [round(lo5, 3), round(md50, 3), round(hi95, 3)],
            "sleeve_turn_yr": round(float(sturn[win].sum()) / ((cal[win][-1] - cal[win][0]).days / 365.25), 2),
            "match": {"L": best[1], "gap_mdd": round(best[0], 3), "mets": best[2],
                      "d_cagr_at_L": round(best[2]["cagr"] - b["cagr"], 2),
                      "d_calmar_at_L": round(best[2]["calmar"] - b["calmar"], 3)},
            "yearly": {},
        }
        # 연도별 차이
        yy = ser[(ser.index >= LO) & (ser.index <= HI)]
        bb = base[(base.index >= LO) & (base.index <= HI)]
        g1 = (1.0 + yy).groupby(yy.index.year).prod() - 1.0
        g0 = (1.0 + bb).groupby(bb.index.year).prod() - 1.0
        res["cells"][name]["yearly"] = {int(y): round(float(g1[y] - g0[y]) * 100, 2)
                                        for y in g1.index}
        seg5 = float((1.0 + ser.loc["2015-08-19":"2015-08-25"]).prod() - 1.0) * 100
        def ddseg(s, a, b):
            e = (1.0 + s[(s.index >= LO) & (s.index <= HI)]).cumprod()
            e = e.loc[a:b]
            return float((e / e.cummax() - 1.0).min()) * 100
        d15 = lambda s: ddseg(s, "2015-01-01", "2015-12-31")
        d2223 = lambda s: ddseg(s, "2021-11-01", "2023-12-31")
        res["cells"][name]["dd_path"] = {
            "d5_201508": round(seg5, 2),
            "dd2015": round(d15(ser) - d15(base), 2),
            "dd2223": round(d2223(ser) - d2223(base), 2),
            "base": {"d5_201508": dd5["base"], "dd2015": round(d15(base), 2),
                     "dd2223": round(d2223(base), 2)}}
        c = res["cells"][name]
        c["pass"] = bool(c["d_calmar"] >= 0.030 and c["d_mdd"] >= 2.0
                         and c["d_cagr"] >= -0.50 and p <= 0.05
                         and c["halves"]["d_calmar"] > 0 and c["halves"]["d_calmar2"] > 0)
    res["diag"]["identity_maxdiff"] = id_check
    lad = {}
    for L in np.round(np.arange(1.50, 1.801, 0.01), 2):
        rL = L * mix_base.to_numpy(float) - (L - 1.0) * (tbv + SPREAD / 252.0) \
            - L * dd_base.to_numpy(float) * BPS / 1e4
        mm = mets(pd.Series(np.where(1.0 + rL > 0, rL, -0.999), index=cal))
        lad[float(L)] = {"cagr": mm["cagr"], "mdd": mm["mdd"], "calmar": mm["calmar"]}
    res["diag"]["base_leverage_ladder"] = lad

    out = HERE / "result.json"
    out.write_text(json.dumps(res, ensure_ascii=False, indent=1))
    ser_base = base[(base.index >= LO) & (base.index <= HI)]
    pd.DataFrame({"base": ser_base,
                  **{n: book(sim(pd.DataFrame({"SPX": sleeve(CELLS[n])[0], "BOND": r_b10}, index=cal),
                                 pd.DataFrame({"SPX": S_d.to_numpy(), "BOND": B_d.to_numpy()},
                                              index=cal).reindex(Dec), 0.004),
                             sleeve(CELLS[n])[1])[(base.index >= LO) & (base.index <= HI)]
                     for n in CELLS}}).to_csv(HERE / "daily.csv")
    print(json.dumps({k: res[k] for k in ("window", "diag", "cells")}, ensure_ascii=False, indent=1)[:4000])
    print("BASE", b, "SELF", b_self)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
