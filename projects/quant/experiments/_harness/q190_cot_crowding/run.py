"""q190 — CFTC 투기 포지션 과열도(3년 z)로 T 다리 4자산 가중을 깎으면 LB1 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q190_cot_crowding
  net_a(t) = (비상업 롱 − 비상업 숏) / 미결제약정   [레거시 COT, 화요일 기준]
  z_a(t) = (net_a(t) − mean_156) / sd_156, 최소 104주
  f_a = max(z_a − 1.0, 0), m_a = clip(1 − κ·f_a, 0.40, 1.0), COM은 m=1
  w'_a = m_a · w_a  (그 뒤 k·혼합·배율 1.64·MOC·5bp·조달 2.0%는 동결)
  공표 지연: 보고일 + 4일 ≤ 결정일 D 인 최신 보고만 쓴다.
창: LB1 판정 2004-01-02~2026-11-30, C0 1배 보고 1988-01-04~2026-11-30. N=2(κ 0.50·1.00).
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

LO = "2004-01-02"
HI = "2026-11-30"
C0LO = "1988-01-04"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV = 1.64
VOL_TGT, VOL_CAP, SPREAD, BPS = 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
POS = ("SPX", "BOND", "GOLD", "USD")   # 포지셔닝 자산(COM 제외, 사전등록 §7)
B_BOOT, BLOCK, SEED = 2000, 252, 190
BASE_H = (1, 3, 12)
CELLS = (("A", 0.50), ("B", 1.00))
MAIN = "A"
Z0 = 1.0
M_FLOOR = 0.40
Z_MIN = 104
Z_WIN = 156
LAG_DAYS = 4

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
    trough = dd.idxmin()
    peak = eq.loc[:trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(peak.date()), "mdd_trough": str(trough.date())}


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd) if dd < 0 else float("nan")


def main() -> int:
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(C0LO)) & (cal <= pd.Timestamp(HI))]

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

    # ---------------- T 다리 (가중에 포지셔닝 배율만 곱한다) ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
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

    wT_base = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)

    # ---------------- 포지셔닝 신호 ----------------
    P = pd.read_csv(HERE / "positioning_weekly.csv", index_col=0, parse_dates=True).sort_index()
    P = P[[a for a in POS]]
    zP = (P - P.rolling(Z_WIN, min_periods=Z_MIN).mean()) / P.rolling(Z_WIN, min_periods=Z_MIN).std()
    fP = (zP - Z0).clip(lower=0.0)

    def mult(kappa: float) -> pd.DataFrame:
        mg = (1.0 - kappa * fP).clip(lower=M_FLOOR, upper=1.0).fillna(1.0)
        return mg

    def tilt_at(mg: pd.DataFrame, dates: pd.DatetimeIndex) -> pd.DataFrame:
        """결정일별 자산 배율 (보고일 + 4일 ≤ D)."""
        idx = pd.DatetimeIndex(mg.index) + pd.Timedelta(days=LAG_DAYS)
        pub = mg.copy()
        pub.index = idx
        pub = pub.sort_index()
        out = pd.DataFrame(1.0, index=dates, columns=list(POS))
        for a in POS:
            s = pub[a].dropna()
            if len(s):
                out[a] = at(s, dates)
        return out.fillna(1.0)

    def tilted_weights(kappa: float) -> tuple[pd.DataFrame, pd.DataFrame]:
        mg = mult(kappa)
        td = tilt_at(mg, Dm)
        w = wT_base.copy()
        for a in POS:
            w[a] = w[a] * td[a].to_numpy(float)
        return w, td

    def tleg(kappa: float, td_override: pd.DataFrame | None = None):
        wm, td = tilted_weights(kappa)
        if td_override is not None:
            td = td_override
            wm = wT_base.copy()
            for a in POS:
                wm[a] = wm[a] * td[a].to_numpy(float)
        rT_m = sim(rmat, wm)
        segn = np.searchsorted(Dm.to_numpy(), cal.to_numpy(), side="right") - 1
        keepd = cal[(segn >= 0) & (cal <= Dm[-1])]
        sg = pd.Series(segn, index=cal).reindex(keepd)
        per_r = (1.0 + rT_m.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        per_tb = (1.0 + tb.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
        idxs = Dm[[i for i in per_r.index if i < len(Dm)]]
        tex = pd.Series(per_r.reindex(range(len(idxs))).to_numpy(float)
                        - per_tb.reindex(range(len(idxs))).to_numpy(float), index=idxs)
        sig = tex.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        Kv = (VOL_TGT / sig).clip(upper=VOL_CAP).shift(1).fillna(1.0)
        k_d = pd.Series(at(Kv, cal), index=cal).ffill().fillna(1.0)
        rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
        return wm, td, rT_m, rT2, k_d

    # ---------------- 기준선 ----------------
    mview, _ = A.monthly_view(0)
    c0_base = A.c0_targets(mview).dropna(subset=["S", "B"])
    wC_base = pd.DataFrame({"SPX": c0_base["S"].to_numpy(float), "B10": c0_base["B"].to_numpy(float)},
                           index=pd.DatetimeIndex(c0_base["D"]))
    wC_base = wC_base[~wC_base.index.duplicated(keep="last")]

    rC_base = sim(rmat[["SPX", "BOND"]],
                  pd.DataFrame({"SPX": at(wC_base["SPX"], cal), "BOND": at(wC_base["B10"], cal)},
                               index=cal).reindex(wC_base.index),
                  0.004)

    def assemble(wC_src: pd.DataFrame, wT_m: pd.DataFrame, rT2: pd.Series, k_d: pd.Series):
        wS = pd.Series(at(wC_src["SPX"], cal), index=cal).fillna(0.0)
        wB = pd.Series(at(wC_src["B10"], cal), index=cal).fillna(0.0)
        wT_cal = pd.DataFrame({a: at(wT_m[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * (wS.to_numpy() if a == "SPX" else 0.0)
                          + 0.5 * (wB.to_numpy() if a == "BOND" else 0.0)
                          + 0.5 * kk * wT_cal[a].to_numpy() for a in ASSETS_T}, index=cal)
        dd = W.diff().abs().sum(axis=1).fillna(0.0)
        gross = W.abs().sum(axis=1)
        mix = (0.5 * rC_base + 0.5 * rT2).reindex(cal).fillna(0.0)
        return mix, dd, gross

    def book(mix: pd.Series, dd: pd.Series) -> pd.Series:
        mv, ddv, tbv = mix.to_numpy(float), dd.to_numpy(float), tb.to_numpy(float)
        r = LEV * mv - (LEV - 1.0) * (tbv + SPREAD / 252.0) - LEV * ddv * BPS / 1e4
        return pd.Series(np.where(1.0 + r > 0, r, -0.999), index=cal)

    wT0, td0, rT0, rT2_0, k0 = tleg(0.0)
    mix0, dd0, gr0 = assemble(wC_base, wT0, rT2_0, k0)
    base = book(mix0, dd0)

    res: dict = {"window": [LO, HI], "tables": {}, "cells": {}, "diag": {}}
    b = mets(base)
    res["tables"]["LB1_base"] = b
    res["tables"]["C0_base"] = mets(rC_base, C0LO)

    win = (cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))
    win_dm = (Dm >= pd.Timestamp(LO)) & (Dm <= pd.Timestamp(HI))
    x = base[win].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)

    def period_ret(ser: pd.Series, a: str, z: str) -> float:
        m = (ser.index >= pd.Timestamp(a)) & (ser.index <= pd.Timestamp(z))
        return round(float(((1.0 + ser[m]).prod() - 1.0) * 100.0), 2)

    yr_b = (1.0 + base[win]).groupby(cal[win].year).prod() - 1.0

    # 자기검정 1: κ=0 항등
    ident = float((book(mix0, dd0) - base).abs().max())

    for nm, kap in CELLS:
        wm, td, rT_m, rT2, k_d = tleg(kap)
        mix, dd, gross = assemble(wC_base, wm, rT2, k_d)
        ser = book(mix, dd)
        res["tables"][f"LB1_{nm}"] = mets(ser)
        o = res["tables"][f"LB1_{nm}"]
        y = ser[win].to_numpy(float)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(y[sel]) - calmar_of(x[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(ser, *H1)["calmar"] - mets(base, *H1)["calmar"], 3)
        h2 = round(mets(ser, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)
        dC, dM, dG = (round(o["calmar"] - b["calmar"], 3), round(o["mdd"] - b["mdd"], 2),
                      round(o["cagr"] - b["cagr"], 2))
        cond = {"dCalmar": dC >= 0.030, "dCAGR": dG >= -0.30, "dMDD": dM >= -1.00,
                "p": pv <= 0.10, "halves": (h1 > 0) and (h2 > 0)}
        yr_o = (1.0 + ser[win]).groupby(cal[win].year).prod() - 1.0
        tdv = td.to_numpy(float)
        res["cells"][nm] = {
            "kappa": kap, "dCalmar": dC, "dMDD": dM, "dCAGR": dG, "p": pv,
            "q05": round(float(np.percentile(diffs, 5)), 3), "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3), "mde": round(float(2.8 * np.std(diffs)), 3),
            "h1": h1, "h2": h2, "cond": {k: bool(v) for k, v in cond.items()}, "pass": all(cond.values()),
            "m_mean": {a: round(float(tdv[:, i].mean()), 4) for i, a in enumerate(POS)},
            "m_lt1_pct": {a: round(float((tdv[:, i] < 1.0).mean()) * 100.0, 2) for i, a in enumerate(POS)},
            "m_min": {a: round(float(tdv[:, i].min()), 3) for i, a in enumerate(POS)},
            "turnover_yr": round(float(dd[win].mean()) * 252.0, 2),
            "gross_mean": round(float(gross[win].mean()), 3),
            "k_mean": round(float(k_d[win].mean()), 3),
            "mdd_peak": o["mdd_peak"], "mdd_trough": o["mdd_trough"],
            "w2015_08_pct": period_ret(ser, "2015-08-19", "2015-08-25"),
            "y2008_pct": period_ret(ser, "2008-01-01", "2008-12-31"),
            "y2009_pct": period_ret(ser, "2009-01-01", "2009-12-31"),
            "y2020_pct": period_ret(ser, "2020-01-01", "2020-12-31"),
            "y2022_pct": period_ret(ser, "2022-01-01", "2022-12-31"),
            "y2023_pct": period_ret(ser, "2023-01-01", "2023-12-31"),
            "year_diff_pp": {int(k): float(v) for k, v in ((yr_o - yr_b) * 100.0).round(1).items()},
        }

    # 판정 밖 진단: 같은 평균 배율을 상수로 걸면(위약) 어떻게 되는가 → 타이밍 정보 유무
    res["diag"]["placebo"] = {}
    for nm, kap in CELLS:
        _, td_real = tilted_weights(kap)
        td_const = pd.DataFrame({a: np.full(len(Dm), float(td_real[a][win_dm].mean())) for a in POS}, index=Dm)
        wm_p, _, _, rT2_p, k_p = tleg(kap, td_override=td_const)
        mix_p, dd_p, gr_p = assemble(wC_base, wm_p, rT2_p, k_p)
        ser_p = book(mix_p, dd_p)
        op = mets(ser_p)
        res["diag"]["placebo"][nm] = {
            "dCalmar": round(op["calmar"] - b["calmar"], 3), "dCAGR": round(op["cagr"] - b["cagr"], 2),
            "dMDD": round(op["mdd"] - b["mdd"], 2), "cagr": op["cagr"], "mdd": op["mdd"],
            "k_mean": round(float(k_p[win].mean()), 3), "gross_mean": round(float(gr_p[win].mean()), 3),
            "calmar": op["calmar"]}

    # 자기검정 2: κ=0 배율이 전부 1인지, 3: q151 대조
    res["diag"]["ident_kappa0"] = ident
    res["diag"]["m_min_kappa0"] = {a: round(float(td0[a].min()), 4) for a in POS}
    res["diag"]["z_stats"] = {a: {"mean": round(float(zP[a].mean()), 3), "sd": round(float(zP[a].std()), 3),
                                  "max": round(float(zP[a].max()), 3), "n": int(zP[a].notna().sum()),
                                  "first": str(zP[a].first_valid_index().date())} for a in POS}
    res["diag"]["f_pos_pct"] = {a: round(float((fP[a] > 0).mean()) * 100.0, 2) for a in POS}
    res["diag"]["base"] = {
        "k_mean": round(float(k0[win].mean()), 3),
        "turnover_yr": round(float(dd0[win].mean()) * 252.0, 2),
        "gross_mean": round(float(gr0[win].mean()), 3),
        "w2015_08_pct": period_ret(base, "2015-08-19", "2015-08-25"),
        "y2008_pct": period_ret(base, "2008-01-01", "2008-12-31"),
        "y2009_pct": period_ret(base, "2009-01-01", "2009-12-31"),
        "y2020_pct": period_ret(base, "2020-01-01", "2020-12-31"),
        "y2022_pct": period_ret(base, "2022-01-01", "2022-12-31"),
        "y2023_pct": period_ret(base, "2023-01-01", "2023-12-31"),
    }
    res["usage"] = {"raw": "CFTC deacot1986_2016.zip + deacot2017~2026.zip (원자료 커밋 안 함)",
                    "derived": "positioning_weekly.csv (1947행, 1986-01-15~2026-12-01)"}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
    cols = {"base": base}
    for nm, kap in CELLS:
        wm, td, rT_m, rT2, k_d = tleg(kap)
        mix, dd, _ = assemble(wC_base, wm, rT2, k_d)
        cols[nm] = book(mix, dd)
    pd.DataFrame(cols).to_csv(HERE / "daily.csv")

    print(json.dumps({"base": b, "diag": res["diag"].get("base")} | {
        k: {kk: v[kk] for kk in ("kappa", "dCalmar", "dMDD", "dCAGR", "p", "mde", "h1", "h2", "pass",
                                 "turnover_yr", "gross_mean", "k_mean", "mdd_trough")}
        for k, v in res["cells"].items()}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
