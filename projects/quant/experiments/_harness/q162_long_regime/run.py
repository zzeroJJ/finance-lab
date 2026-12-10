#!/usr/bin/env python3
"""q162 — 4자산 T 다리(원자재 제외) LB1 은 1973~2003 에서도 C0 1배를 Calmar 로 이기는가.

사전등록: projects/quant/prereg.md §q162_long_regime (커밋 039cafe).
패널: 일별 1970-01-02~2026-12-09 (SPX 거래일 달력).
  SPX 가격 = sp500_yahoo close, SPX TR = 가격수익 + (50/CAPE)/100/252 일할
  10년채 = DGS10 월말 수익률 → par_bond_price → 월 수익 → 거래일 균등(0bp, q155 규약)
  3개월물 = DTB3 월평균, 금 = LBMA(1968~2026-02-25) + GCF 꼬리, 달러 = DXY(1971~)
  b1 폭 재진입 = fid(1988~), 1988 이전 비활성
판정 창 1973-01-02~2003-12-31. 재현 관문: C0 1배 1988~ 13.86/−26.39, 1991~2003 15.77/−19.19.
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

RAW = REPO / "data/raw"
os.environ["C0_END"] = "2026-11-30"
os.environ["C0_LIVE_TAIL"] = "1"
import c0_lib as A  # noqa: E402  (C0 규칙·채권 근사만 재사용)

LO = "1973-01-02"
HI = "2003-12-31"
VAL_HI = "2026-11-30"
H1 = ("1973-01-02", "1987-12-31")
H2 = ("1988-01-01", "2003-12-31")
BRIDGE = ("2004-01-02", "2026-11-30")
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
B_BOOT, BLOCK, SEED = 2000, 252, 162
BASE_H = (1, 3, 12)
ASSETS4 = ("SPX", "BOND", "GOLD", "USD")
EXC = ("SPX", "BOND", "GOLD")
# 재현 관문 (사전등록 §2 잠금)
GATE = {"c0_1988": (13.86, -26.39, 0.40, 2.0), "c0_1991_2003": (15.77, -19.19, 0.40, 2.0)}


def _col(fn: str, col: str = "close") -> pd.Series:
    d = pd.read_csv(RAW / fn)
    d.columns = [c.strip().lower() for c in d.columns]
    dc = "date" if "date" in d.columns else "observation_date"
    d[dc] = pd.to_datetime(d[dc])
    if col not in d.columns:
        col = "close"
    s = pd.to_numeric(d.set_index(dc)[col], errors="coerce")
    return s[~s.index.duplicated(keep="last")].sort_index().dropna()


def mets(x: pd.Series, lo: str, hi: str) -> dict:
    y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
    if len(y) < 30:
        return {"cagr": float("nan"), "mdd": float("nan"), "calmar": float("nan"), "n": int(len(y))}
    eq = (1.0 + y).cumprod()
    days = (y.index[-1] - y.index[0]).days
    cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
    dd = eq / eq.cummax() - 1.0
    mdd = float(dd.min()) * 100.0
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def main() -> int:
    px_spx = _col("sp500_yahoo_1d.csv")
    cal = px_spx.index[(px_spx.index >= "1970-01-02") & (px_spx.index <= "2026-12-09")]
    cal = pd.DatetimeIndex(cal)
    n = len(cal)
    sh = pd.read_csv(RAW / "shiller_ie_data_monthly.csv", parse_dates=["month"]).set_index("month")
    cape = sh["cape"].astype(float)
    cape.index = pd.PeriodIndex(cape.index, freq="M")
    # 배당수익률(연, %) = 50/CAPE
    dy_a = (50.0 / cape.where(cape > 0))
    dy_m = dy_a.reindex(pd.PeriodIndex([f"{d.year}-{d.month:02d}" for d in cal], freq="M"))
    dy_d = pd.Series(dy_m.to_numpy(float), index=cal).ffill().fillna(0.0)
    r_spx_px = px_spx.reindex(cal).ffill().pct_change().fillna(0.0)
    r_spx = r_spx_px + (dy_d / 100.0) / 252.0
    spx_tr = (1.0 + r_spx).cumprod()

    # ---- 채권: DGS10 월말 → 월 수익 → 거래일 균등 (c0_lib 와 같은 근사) ----
    dgs10 = _col("fred_dgs10_20261113.csv", "dgs10")
    live = _col("DGS10.csv", "dgs10")
    if not live.empty and live.index.max() > dgs10.index.max():
        dgs10 = pd.concat([dgs10, live[live.index > dgs10.index.max()]]).sort_index()
    dtb3 = _col("dtb3_fred_20261113.csv", "dtb3")
    live3 = _col("dtb3_fred.csv", "dtb3")
    if not live3.empty and live3.index.max() > dtb3.index.max():
        dtb3 = pd.concat([dtb3, live3[live3.index > dtb3.index.max()]]).sort_index()
    dtb3 = dtb3.where(dtb3 > 0)
    y_d = dgs10.reindex(cal).ffill(limit=5)
    ym = y_d.groupby([y_d.index.year, y_d.index.month]).last()
    ym.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in ym.index]) + pd.offsets.MonthEnd(0)
    y0 = (ym / 100.0).shift(1)
    r_b_m = A.par_bond_price(ym / 100.0, y0, 10.0 - 1.0 / 12.0) - 1.0 + y0 / 12.0
    r_b_m.index = pd.DatetimeIndex(r_b_m.index)
    tbm = dtb3.reindex(cal).ffill(limit=5)
    tbm = tbm.groupby([tbm.index.year, tbm.index.month]).mean() / 100.0
    tbm.index = pd.to_datetime([f"{a}-{b:02d}-01" for a, b in tbm.index]) + pd.offsets.MonthEnd(0)

    def spread(r_m: pd.Series, calx: pd.DatetimeIndex) -> np.ndarray:
        cnt = calx.to_series().groupby([calx.year, calx.month]).transform("size").to_numpy()
        lut = {(d.year, d.month): v for d, v in r_m.items()}
        out = np.array([(1.0 + lut[(a, b)]) ** (1.0 / c) - 1.0 if np.isfinite(lut.get((a, b), np.nan)) else 0.0
                        for a, b, c in zip(calx.year, calx.month, cnt)])
        return out

    r_b = pd.Series(spread(r_b_m, cal), index=cal)
    tb = pd.Series(spread((tbm / 12.0), cal), index=cal)  # 월평균 연율 → 월 수익
    b10_px = (1.0 + r_b).cumprod()
    tb_px = (1.0 + tb).cumprod()

    # ---- 금: LBMA + GCF 꼬리 ----
    lb = pd.read_csv(RAW / "lbma_gold_pm_1d.csv")
    lb["date"] = pd.to_datetime(lb["date"])
    lbs = pd.to_numeric(lb.set_index("date")["close"], errors="coerce").dropna().sort_index()
    gc = _col("gold_gcf_yahoo_1d.csv")
    tail_start = lbs.index.max()
    fsc = float(lbs.iloc[-1]) / float(gc.asof(tail_start))
    gold = pd.concat([lbs, (gc[gc.index > tail_start] * fsc)]).sort_index()
    gold = gold[~gold.index.duplicated(keep="last")]
    gold_px = gold.reindex(cal).ffill()
    usd_px = _col("dxy_yahoo_1d.csv").reindex(cal).ffill()

    px = {"SPX": px_spx.reindex(cal).ffill(), "BOND": b10_px, "GOLD": gold_px, "USD": usd_px}
    r_spx_s = pd.Series(np.asarray(r_spx, float), index=cal)
    rd = {"SPX": r_spx_s, "BOND": r_b, "GOLD": gold_px.pct_change().fillna(0.0),
          "USD": usd_px.pct_change().fillna(0.0)}
    rmat = pd.DataFrame({a: rd[a].to_numpy(float) for a in ASSETS4}, index=cal)

    def at(p: pd.Series, dates) -> np.ndarray:
        idx = p.index.to_numpy()
        pos = np.searchsorted(idx, pd.DatetimeIndex(dates).to_numpy(), side="right") - 1
        out = np.full(len(pos), np.nan)
        ok = pos >= 0
        out[ok] = p.to_numpy(float)[pos[ok]]
        return out

    # ---- 월말 결정일 ----
    me = cal.to_series().groupby([cal.year, cal.month]).last()
    Dm = pd.DatetimeIndex(me.to_numpy())
    Dm = Dm[(Dm >= pd.Timestamp("1970-01-30")) & (Dm <= cal[-1])]
    LAB = pd.PeriodIndex(Dm, freq="M")

    # ---- b1 폭 재진입 (fid 1988~, 그 전 False) ----
    fid = pd.read_csv(RAW / "fid_select_adjclose_20261113.csv.gz", parse_dates=["date"]).set_index("date").sort_index()
    fid_c = fid.reindex(cal)
    ma = fid_c.rolling(252, min_periods=252).mean()
    above = (fid_c > ma).where(fid_c.notna() & ma.notna())
    nv = above.notna().sum(axis=1)
    p33 = above.sum(axis=1) / nv.where(nv >= 20)
    b1 = (p33.rolling(63, min_periods=63).min() <= 0.20 + 1e-12) & (p33 > p33.shift(21))
    b1 = b1.fillna(False)

    vol63 = r_spx_s.rolling(63).std() * np.sqrt(252)
    vol252 = r_spx_s.rolling(252).std() * np.sqrt(252)

    m = pd.DataFrame(index=LAB)
    m["D"] = Dm
    m["spx_price"] = px["SPX"].reindex(Dm).to_numpy()
    m["spx_tr"] = spx_tr.reindex(Dm).to_numpy()
    m["gold"] = gold_px.reindex(Dm).to_numpy()
    m["b10"] = b10_px.reindex(Dm).to_numpy()
    m["tbill_idx"] = tb_px.reindex(Dm).to_numpy()
    m["vol63"] = vol63.reindex(Dm).to_numpy()
    m["vol252"] = vol252.reindex(Dm).to_numpy()
    m["b1"] = b1.reindex(Dm).to_numpy()
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    DD = pd.DatetimeIndex(c0t["D"])
    S_w = pd.Series(c0t["S"].to_numpy(float), index=DD)
    B_w = pd.Series(c0t["B"].to_numpy(float), index=DD)
    keep = ~DD.duplicated(keep="last")
    S_w, B_w = S_w[keep], B_w[keep]

    # ---- T 다리 (4자산) ----
    tbx_m = at(tb_px, Dm)
    p1 = pd.DataFrame(index=Dm)
    for a in ASSETS4:
        x = at(px[a], Dm) / at(px[a], Dm - pd.DateOffset(months=1)) - 1.0
        if a in EXC:
            x = x - (tbx_m / at(tb_px, Dm - pd.DateOffset(months=1)) - 1.0)
        p1[a] = x
    inv_m = (1.0 / p1.rolling(12, min_periods=12).std()).replace([np.inf, -np.inf], np.nan)

    def sign_score(D: pd.DatetimeIndex, hs) -> pd.DataFrame:
        tbx = at(tb_px, D)
        ff = pd.DataFrame(0.0, index=D, columns=list(ASSETS4))
        cc = pd.DataFrame(0.0, index=D, columns=list(ASSETS4))
        for hh in hs:
            base_d = D - pd.DateOffset(months=hh)
            for a in ASSETS4:
                r_h = at(px[a], D) / at(px[a], base_d) - 1.0
                if a in EXC:
                    r_h = r_h - (tbx / at(tb_px, base_d) - 1.0)
                fin = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin
                cc[a] += fin.astype(float)
        return (ff / cc.replace(0.0, np.nan)).fillna(0.0)

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)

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

    rT_m = sim(rmat, wT_m)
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

    # ---- C0 / LB1 ----
    c0df = pd.DataFrame(0.0, index=S_w.index, columns=list(ASSETS4))
    c0df["SPX"] = S_w.to_numpy(float)
    c0df["BOND"] = B_w.to_numpy(float)
    rC0 = sim(rmat, c0df, 0.0)

    def lb1(rC_: pd.Series) -> tuple[pd.Series, pd.Series]:
        c0as = pd.DataFrame({a: at(c0df[a], cal) for a in ASSETS4}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * c0as[a].to_numpy() + 0.5 * kk * at(wT_m[a], cal) for a in ASSETS4}, index=cal)
        d = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC_.reindex(cal).fillna(0.0) + 0.5 * rT2
        rs = (LEV * mix.to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), d

    lb, to = lb1(rC0)

    res: dict = {"windows": {}}
    res["tables"] = {
        "C0": mets(rC0, LO, HI), "LB1": mets(lb, LO, HI),
        "C0_h1": mets(rC0, *H1), "LB1_h1": mets(lb, *H1),
        "C0_h2": mets(rC0, *H2), "LB1_h2": mets(lb, *H2),
        "C0_bridge": mets(rC0, *BRIDGE), "LB1_bridge": mets(lb, *BRIDGE),
        "C0_val1988": mets(rC0, "1988-01-04", VAL_HI), "LB1_val1988": mets(lb, "1988-01-04", VAL_HI),
        "C0_val1991": mets(rC0, "1991-01-02", "2003-12-31"),
    }
    wB0 = pd.DataFrame({"SPX": 1.0}, index=S_w.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=S_w.index)
    res["bench"] = {"B0": mets(sim(rmat, wB0), LO, HI), "B1": mets(sim(rmat, wB1), LO, HI)}

    # ---- 재현 관문 ----
    c88 = res["tables"]["C0_val1988"]
    c91 = res["tables"]["C0_val1991"]
    gate = {
        "c0_1988": {"got": [c88["cagr"], c88["mdd"]], "exp": [GATE["c0_1988"][0], GATE["c0_1988"][1]],
                    "dcagr": round(c88["cagr"] - GATE["c0_1988"][0], 2),
                    "dmdd": round(c88["mdd"] - GATE["c0_1988"][1], 2)},
        "c0_1991_2003": {"got": [c91["cagr"], c91["mdd"]], "exp": [GATE["c0_1991_2003"][0], GATE["c0_1991_2003"][1]],
                         "dcagr": round(c91["cagr"] - GATE["c0_1991_2003"][0], 2),
                         "dmdd": round(c91["mdd"] - GATE["c0_1991_2003"][1], 2)},
    }
    ok1988 = abs(gate["c0_1988"]["dcagr"]) <= GATE["c0_1988"][2] and abs(gate["c0_1988"]["dmdd"]) <= GATE["c0_1988"][3]
    ok1991 = abs(gate["c0_1991_2003"]["dcagr"]) <= GATE["c0_1991_2003"][2] and abs(gate["c0_1991_2003"]["dmdd"]) <= GATE["c0_1991_2003"][3]
    gate["pass"] = bool(ok1988 and ok1991)
    res["gate"] = gate

    # ---- 판정 통계 ----
    x = lb[(lb.index >= LO) & (lb.index <= HI)].to_numpy(float)
    y = rC0[(rC0.index >= LO) & (rC0.index <= HI)].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    diffs = np.empty(B_BOOT)
    days = pd.date_range(end="2003-12-31", periods=len(x), freq="B")
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = idx[pick].ravel()
        diffs[i] = calmar_of_pct(x[sel]) - calmar_of_pct(y[sel])
    pv = float((diffs <= 0).mean())
    T = res["tables"]
    dk = round(T["LB1"]["calmar"] - T["C0"]["calmar"], 3)
    dm = round(T["LB1"]["mdd"] - T["C0"]["mdd"], 2)
    dc = round(T["LB1"]["cagr"] - T["C0"]["cagr"], 2)
    h1 = round(T["LB1_h1"]["calmar"] - T["C0_h1"]["calmar"], 3)
    h2 = round(T["LB1_h2"]["calmar"] - T["C0_h2"]["calmar"], 3)
    cond = {"dCalmar": dk >= 0.030, "dMDD": dm >= 2.0, "dCAGR": dc >= -0.50, "p": pv <= 0.10,
            "halves": (h1 > 0) and (h2 > 0)}
    res["judge"] = {"dCalmar": dk, "dMDD": dm, "dCAGR": dc, "p": pv,
                    "q05": round(float(np.percentile(diffs, 5)), 3),
                    "q50": round(float(np.percentile(diffs, 50)), 3),
                    "q95": round(float(np.percentile(diffs, 95)), 3),
                    "h1": h1, "h2": h2, "cond": cond,
                    "verdict": ("판정 불가" if not gate["pass"] else ("통과" if all(cond.values()) else "미달"))}

    # ---- 진단 ----
    ep = {"1973-74": ("1973-01-01", "1974-12-31"), "1980-82": ("1980-11-01", "1982-08-31"),
          "1987": ("1987-08-01", "1987-12-31"), "1990": ("1990-07-01", "1990-10-31"),
          "1994": ("1994-01-01", "1994-12-31"), "2000-02": ("2000-03-01", "2002-10-31")}
    res["diag"] = {"episodes": {}}
    for k_, (a_, b_) in ep.items():
        w = (lb.index >= a_) & (lb.index <= b_)
        w2 = (rC0.index >= a_) & (rC0.index <= b_)
        res["diag"]["episodes"][k_] = {"LB1": round(float(((1 + lb[w]).prod() - 1) * 100), 2),
                                       "C0": round(float(((1 + rC0[w2]).prod() - 1) * 100), 2),
                                       "B0": round(float(((1 + rmat["SPX"][w2]).prod() - 1) * 100), 2)}
    yr = pd.DataFrame({"LB1": lb, "C0": rC0})
    yr = yr[(yr.index >= LO) & (yr.index <= HI)]
    g = (1 + yr).groupby(yr.index.year).prod() - 1
    res["diag"]["year_pct"] = {int(k): [round(v.LB1 * 100, 1), round(v.C0 * 100, 1)] for k, v in g.iterrows()}
    res["diag"]["turnover_yr"] = round(float(to[to.index >= LO].mean()) * 252.0, 2)
    res["diag"]["k_mean"] = round(float(k_d[(k_d.index >= LO) & (k_d.index <= HI)].mean()), 3)
    res["diag"]["tleg_gross_mean"] = round(float(wT_m.abs().abs().sum(axis=1)[
        (wT_m.index >= LO) & (wT_m.index <= HI)].mean()), 3)
    res["diag"]["b1_active_months"] = int(b1.reindex(DD).fillna(False).astype(bool).sum())
    res["diag"]["notes"] = ("C0 1배는 비용 0(q155 규약), LB1 은 5bp·조달 2.0%. b1 폭 재진입은 fid 1988~ 이라 "
                            "1973~1987 비활성. 원자재 다리 없음(GSCI 1984~).")

    out = pd.DataFrame({"LB1": lb, "C0": rC0, "SPX": rmat["SPX"], "BOND": rmat["BOND"],
                        "GOLD": rmat["GOLD"], "USD": rmat["USD"], "rT2": rT2, "k": k_d}, index=cal)
    out = out[out.index >= pd.Timestamp(LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("gate", "judge", "tables", "bench")}, ensure_ascii=False, indent=1))
    return 0


def calmar_of_pct(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (365.25 / (len(z) / 252.0 * 365.25)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd) if dd < 0 else float("nan")


if __name__ == "__main__":
    raise SystemExit(main())
