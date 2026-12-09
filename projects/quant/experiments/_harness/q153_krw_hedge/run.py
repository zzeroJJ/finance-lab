#!/usr/bin/env python3
"""q153 — 원화 투자자의 환헤지 비율은 원화 표시 Calmar를 올리는가.

사전등록: projects/quant/prereg.md §q153_krw_hedge (커밋 d2f5b40).
  R_un,t = (1+r_US,t)(1+s_t) - 1
  R_h,t  = r_US,t + (i_KR,t - i_US,t)/252
  R_t(h) = (1-h) R_un,t + h R_h,t,  h in {0.5, 1.0}, 기준 h=0
USD 책(LB1 = 1.64 x (0.5 C0 + 0.5 T'), MOC, 5bp, 조달 T-bill+2.0%)은 동결.
창: 판정 2004-01-02~2026-11-30, 보고 C0/B0/B1 1990-01-02~2026-11-30(환율 시작).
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
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-12-31")
H2 = ("2016-01-01", "2026-11-30")
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 153
BASE_H = (1, 3, 12)
HS = (0.5, 1.0)
SENS = (0.25, 0.75)

os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI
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
    mdd_trough = dd.idxmin()
    mdd_peak = eq.loc[:mdd_trough].idxmax()
    vol = float(y.std() * np.sqrt(252.0)) * 100.0
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "vol": round(vol, 2),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(mdd_peak.date()), "mdd_trough": str(mdd_trough.date())}


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd)


def load_fx(cal: pd.DatetimeIndex) -> pd.Series:
    fx = pd.read_csv(REPO / "data/raw/dexkous_fred_1d.csv")
    fx["observation_date"] = pd.to_datetime(fx["observation_date"])
    v = pd.to_numeric(fx.set_index("observation_date")["DEXKOUS"], errors="coerce").dropna()
    return v.reindex(cal.union(v.index)).ffill().reindex(cal)


def load_rates(cal: pd.DatetimeIndex) -> tuple[pd.Series, pd.Series]:
    us = pd.read_csv(REPO / "data/raw/DTB3.csv")
    us["observation_date"] = pd.to_datetime(us["observation_date"])
    us = pd.to_numeric(us.set_index("observation_date")["DTB3"], errors="coerce").dropna()
    us = us.reindex(cal.union(us.index)).ffill().reindex(cal) / 100.0
    kr = pd.read_csv(REPO / "data/raw/ir3tib01krm156n_fred_m.csv")
    kr["observation_date"] = pd.to_datetime(kr["observation_date"])
    kr = pd.to_numeric(kr.set_index("observation_date")["IR3TIB01KRM156N"], errors="coerce").dropna() / 100.0
    # 관측월이 발표보다 앞서므로 t-1개월 말 값을 쓴다.
    lagged = pd.Series(kr.to_numpy(float), index=kr.index + pd.DateOffset(months=1))
    out = lagged.reindex(cal.union(lagged.index)).ffill().reindex(cal)
    return us, out


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    n = len(cal)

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
    pre = lb[lb.index < J] * fsc
    g_all = pd.concat([pre, A.gold]).sort_index()
    g_all = g_all[~g_all.index.duplicated(keep="last")]
    gold_px = g_all.reindex(cal).ffill()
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

    # ---------------- C0 ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)
    c0_base = pd.DataFrame({"SPX": base_S.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    tgt_base = c0_base.reindex(wC.index)
    rC_base = sim(rmat[["SPX", "BOND"]], tgt_base.rename(columns={"B10": "BOND"}), 0.004)

    # ---------------- T 다리 ----------------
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

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)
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

    # ---------------- LB1 ----------------
    COLS = ("SPX", "BOND", "GOLD", "COM", "USD")
    c0as = pd.DataFrame({c: at(c0_base[c], cal) for c in ("SPX", "B10")}, index=cal).fillna(0.0)
    kk = k_d.to_numpy()
    src = {"SPX": "SPX", "BOND": "B10", "GOLD": None, "COM": None, "USD": None}
    W = pd.DataFrame({c: 0.5 * (c0as[src[c]].to_numpy() if src[c] else 0.0)
                      + 0.5 * kk * (at(wT_m[c], cal) if c in wT_m.columns else 0.0) for c in COLS}, index=cal)
    d = W.diff().abs().sum(axis=1).fillna(0.0)
    mix = 0.5 * rC_base + 0.5 * rT2
    rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
          - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
          - LEV * d.to_numpy(float) * BPS / 1e4)
    lb1 = pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    b0 = sim(rmat[["SPX", "BOND"]], wB0)
    b1 = sim(rmat[["SPX", "BOND"]], wB1)

    # ---------------- 원화 환산 ----------------
    fx = load_fx(cal)
    i_us, i_kr = load_rates(cal)
    s = fx.pct_change()
    carry = (i_kr - i_us) / 252.0
    KR_START = fx.dropna().index[0]

    def krw(r_us: pd.Series, h: float, carry_override: float | None = None) -> pd.Series:
        c = carry if carry_override is None else pd.Series(carry_override / 252.0, index=cal)
        un = (1.0 + r_us) * (1.0 + s.fillna(0.0)) - 1.0
        hd = r_us + c
        return (1.0 - h) * un + h * hd

    res: dict = {"tables": {}, "d": {}, "halves": {}, "diagnostics": {}}
    tab: dict = {}
    tab["LB1_usd"] = mets(lb1)
    tab["C0_usd"] = mets(rC_base, C0LO)
    tab["B0_usd"] = mets(b0, C0LO)
    tab["B1_usd"] = mets(b1, C0LO)
    KR_LO = str(KR_START.date())
    for nm, ser, lo_ in (("LB1", lb1, LO), ("C0", rC_base, KR_LO), ("B0", b0, KR_LO), ("B1", b1, KR_LO)):
        tab[f"{nm}_krw_h0"] = mets(krw(ser, 0.0), lo_, HI)
    for h in HS:
        tab[f"LB1_krw_h{h:.2f}"] = mets(krw(lb1, h), LO, HI)
    res["tables"] = tab
    res["kr_window_start"] = KR_LO

    b = tab["LB1_krw_h0"]
    xb_full = krw(lb1, 0.0)
    winm = (xb_full.index >= pd.Timestamp(LO)) & (xb_full.index <= pd.Timestamp(HI))
    xb = xb_full[winm].to_numpy(float)
    boots = {}
    for h in HS:
        o = tab[f"LB1_krw_h{h:.2f}"]
        xa_full = krw(lb1, h)
        xa = xa_full[winm].to_numpy(float)
        rng = np.random.default_rng(SEED)
        nb = len(xa) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(xa[sel]) - calmar_of(xb[sel])
        pv = float((diffs <= 0).mean())
        boots[f"h{h:.2f}"] = {"p_dcalmar_le0": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
                              "q50": round(float(np.percentile(diffs, 50)), 3),
                              "q95": round(float(np.percentile(diffs, 95)), 3), "block": BLOCK, "B": B_BOOT,
                              "seed": SEED}
        res["d"][f"h{h:.2f}"] = {"dCalmar": round(o["calmar"] - b["calmar"], 3),
                                 "dMDD": round(o["mdd"] - b["mdd"], 2),
                                 "dCAGR": round(o["cagr"] - b["cagr"], 2),
                                 "dVol": round(o["vol"] - b["vol"], 2),
                                 "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"]}
        res["halves"][f"h{h:.2f}"] = {
            "h1": round(mets(krw(lb1, h), *H1)["calmar"] - mets(krw(lb1, 0.0), *H1)["calmar"], 3),
            "h2": round(mets(krw(lb1, h), *H2)["calmar"] - mets(krw(lb1, 0.0), *H2)["calmar"], 3)}
    res["bootstrap"] = boots

    # 민감도 (판정 아님)
    sens = {}
    for h in SENS:
        mm = mets(krw(lb1, h), LO, HI)
        sens[f"h{h:.2f}"] = {"LB1": mm, "dCalmar": round(mm["calmar"] - b["calmar"], 3),
                             "dMDD": round(mm["mdd"] - b["mdd"], 2), "dCAGR": round(mm["cagr"] - b["cagr"], 2)}
    for lbl, kw in (("carry0_h1.00", 0.0), ("carry2x_h1.00", None)):
        if lbl == "carry2x_h1.00":
            c2 = ((i_kr - i_us) * 2.0)
            un = (1.0 + lb1) * (1.0 + s.fillna(0.0)) - 1.0
            hd = lb1 + c2 / 252.0
            ser = 0.0 * un + 1.0 * hd
        else:
            ser = krw(lb1, 1.0, carry_override=kw)
        mm = mets(ser, LO, HI)
        sens[lbl] = {"LB1": mm, "dCalmar": round(mm["calmar"] - b["calmar"], 3),
                     "dMDD": round(mm["mdd"] - b["mdd"], 2), "dCAGR": round(mm["cagr"] - b["cagr"], 2)}
    # 금리 지연 2개월
    kr2 = pd.read_csv(REPO / "data/raw/ir3tib01krm156n_fred_m.csv")
    kr2["observation_date"] = pd.to_datetime(kr2["observation_date"])
    kr2 = pd.to_numeric(kr2.set_index("observation_date")["IR3TIB01KRM156N"], errors="coerce").dropna() / 100.0
    lag2 = pd.Series(kr2.to_numpy(float), index=kr2.index + pd.DateOffset(months=2))
    kr2d = lag2.reindex(cal.union(lag2.index)).ffill().reindex(cal)
    un = (1.0 + lb1) * (1.0 + s.fillna(0.0)) - 1.0
    ser = (lb1 + (kr2d - i_us) / 252.0)
    mm = mets(ser, LO, HI)
    sens["kr_lag2_h1.00"] = {"LB1": mm, "dCalmar": round(mm["calmar"] - b["calmar"], 3),
                             "dMDD": round(mm["mdd"] - b["mdd"], 2), "dCAGR": round(mm["cagr"] - b["cagr"], 2)}
    res["sensitivity"] = sens

    # 진단
    diag = {}
    diag["fx_first"] = {"date": str(fx.dropna().index[0].date()), "krw_per_usd": round(float(fx.dropna().iloc[0]), 2)}
    diag["fx_last"] = {"date": str(fx.dropna().index[-1].date()), "krw_per_usd": round(float(fx.dropna().iloc[-1]), 2)}
    diag["fx_cagr_pp"] = round(float((fx.dropna().iloc[-1] / fx.dropna().iloc[0]) ** (365.25 / (fx.dropna().index[-1] - fx.dropna().index[0]).days) - 1.0) * 100, 2)
    diag["carry_avg_pct_yr"] = round(float((i_kr - i_us)[winm].mean() * 100.0), 2)
    diag["corr_fx_rus"] = round(float(np.corrcoef(s[winm].fillna(0.0), lb1[winm])[0, 1]), 3)
    # 연도별 원화-달러 차
    yr_usd = (1.0 + lb1[winm]).groupby(lb1[winm].index.year).prod() - 1.0
    yr_krw = (1.0 + xb_full[winm]).groupby(xb_full[winm].index.year).prod() - 1.0
    yr_h1 = (1.0 + krw(lb1, 1.0)[winm]).groupby(lb1[winm].index.year).prod() - 1.0
    diag["year_krw_minus_usd_pp"] = {int(a): round(float(v) * 100, 1) for a, v in (yr_krw - yr_usd).items()}
    diag["year_h1_minus_h0_pp"] = {int(a): round(float(v) * 100, 1) for a, v in (yr_h1 - yr_krw).items()}
    # 위기 구간
    for lbl, (a, bnd) in {"gfc": ("2008-09-01", "2009-03-31"), "covid": ("2020-02-19", "2020-03-23"),
                          "y2022": ("2022-01-01", "2022-12-31")}.items():
        w = (lb1.index >= pd.Timestamp(a)) & (lb1.index <= pd.Timestamp(bnd))
        diag[f"window_{lbl}"] = {"usd_pct": round(float(((1 + lb1[w]).prod() - 1) * 100), 2),
                                 "krw_h0_pct": round(float(((1 + xb_full[w]).prod() - 1) * 100), 2),
                                 "krw_h1_pct": round(float(((1 + krw(lb1, 1.0)[w]).prod() - 1) * 100), 2)}
    diag["krw_level_by_year"] = {int(y): round(float(fx[fx.index.year == y].dropna().mean()), 1) for y in range(2004, 2027)}
    diag["turnover_yr"] = round(float(d[winm].mean()) * 252.0, 2)
    # 반쪽 낙폭
    for lbl, hh in (("h0", 0.0), ("h1", 1.0)):
        for nm, rng_ in (("h1", H1), ("h2", H2)):
            diag[f"mdd_{lbl}_{nm}"] = mets(krw(lb1, hh), *rng_)["mdd"]
    res["diagnostics"] = diag

    # 자기검정
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb1.index.intersection(ref.index)
    st = {"n_overlap": int(len(j)),
          "maxdiff_LB1_usd_vs_q151base": round(float((lb1.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
          "maxdiff_C0_vs_q151base": round(float((rC_base.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 12)}
    ident = (1.0 + lb1) * (1.0 + 0.0) - 1.0
    st["identity_h0_fx0"] = round(float((ident - lb1).abs().max()), 12)
    res["selftest"] = st

    res["bench_krw"] = {"note": "B0·B1 원화 표시는 tables에 B0_krw_h0·B1_krw_h0"}

    out = HERE
    pd.DataFrame({"LB1_usd": lb1, "LB1_krw_h0": krw(lb1, 0.0), "LB1_krw_h0.50": krw(lb1, 0.5),
                  "LB1_krw_h1.00": krw(lb1, 1.0), "C0_krw_h0": krw(rC_base, 0.0),
                  "B0_krw_h0": krw(b0, 0.0), "B1_krw_h0": krw(b1, 0.0),
                  "fx_krw_per_usd": fx, "carry_pct_yr": carry * 252.0 * 100.0}).to_csv(out / "daily.csv")
    with open(out / "result.json", "w") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("tables", "d", "halves", "bootstrap")}, ensure_ascii=False, indent=1))
    print(json.dumps(diag, ensure_ascii=False, indent=1))
    print(json.dumps(st, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
