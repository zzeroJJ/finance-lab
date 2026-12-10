#!/usr/bin/env python3
"""q155 — C0 의 위험회피 목적지를 국채 단독에서 국채·금·원자재·달러 바스켓으로 바꾸면 Calmar 가 오르는가.

사전등록: projects/quant/prereg.md §q155_defensive_basket (커밋 e63d862).
  목표 = SPX S_t, BOND B_t(1-g), GOLD=COM=USD = B_t*g/3,  g in {0, 0.5, 1.0}
  S_t·B_t 는 c0_targets 그대로(추세·인플레·EY·F1·B1 재진입·F2 평활 동결).
창: 판정 LB1 1.64배 2004-01-02~2026-11-30, 보조 C0 1배 1988-01-04~2026-11-30.
MOC, 5bp, 조달 T-bill+2.0%(LB1)/+0.4%(C0 1배), N=2(θ 0.5·1.0).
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
THETA = (0.5, 1.0)
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 155
BASE_H = (1, 3, 12)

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
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    n = len(cal)

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxp_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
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
        """tgt 행 날짜의 종가에 목표로 체결, 그 사이는 보유 드리프트."""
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

    # ---------------- C0 월간 목표 ----------------
    Dm = pd.DatetimeIndex(A.ME)
    Dm = Dm[Dm <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    DD = pd.DatetimeIndex(c0t["D"])
    S_w = pd.Series(c0t["S"].to_numpy(float), index=DD)
    B_w = pd.Series(c0t["B"].to_numpy(float), index=DD)
    keep = ~DD.duplicated(keep="last")
    S_w, B_w = S_w[keep], B_w[keep]

    # ---------------- T 다리 ----------------
    tb_px = (1.0 + tb).cumprod()
    from c0_lib import align  # noqa: F401  (경로 확인용)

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
                fin_ = np.isfinite(r_h)
                ff[a] += np.where(r_h > 0, 1.0, 0.0) * fin_
                cc[a] += fin_.astype(int)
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

    # ---------------- C0 목표: θ 격자 ----------------
    def c0_frame(theta: float, comp: dict | None = None) -> pd.DataFrame:
        """theta=0 이면 국채 단독. comp 로 성분 진단(예: {'GOLD':1.0})."""
        df = pd.DataFrame(0.0, index=S_w.index, columns=list(ASSETS_T))
        df["SPX"] = S_w.to_numpy(float)
        df["BOND"] = B_w.to_numpy(float) * (1.0 - theta)
        if theta > 0:
            w = comp if comp else {a: 1.0 / 3.0 for a in ("GOLD", "COM", "USD")}
            for a, sh in w.items():
                df[a] = B_w.to_numpy(float) * theta * sh
        return df

    c0w = {t: c0_frame(t) for t in (0.0,) + THETA}
    rC = {t: sim(rmat, c0w[t], 0.004) for t in c0w}

    # ---------------- LB1 조립 ----------------
    def lb1(rC_: pd.Series, c0df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        c0as = pd.DataFrame({a: at(c0df[a], cal) for a in ASSETS_T}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * c0as[a].to_numpy() + 0.5 * kk * at(wT_m[a], cal) for a in ASSETS_T}, index=cal)
        d = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC_.reindex(cal).fillna(0.0) + 0.5 * rT2
        rs = (LEV * mix.to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), d

    lb = {}
    to = {}
    for t in (0.0,) + THETA:
        lb[t], to[t] = lb1(rC[t], c0w[t])

    res: dict = {"tables": {}, "grid": {}}
    for t in (0.0,) + THETA:
        res["tables"][f"LB1_g{t:.1f}"] = mets(lb[t])
        res["tables"][f"C0_g{t:.1f}"] = mets(rC[t], C0LO)

    base = res["tables"]["LB1_g0.0"]
    for t in THETA:
        o = res["tables"][f"LB1_g{t:.1f}"]
        x = lb[t][(lb[t].index >= LO) & (lb[t].index <= HI)].to_numpy(float)
        y = lb[0.0][(lb[0.0].index >= LO) & (lb[0.0].index <= HI)].to_numpy(float)
        rng = np.random.default_rng(SEED)
        nb = len(x) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(x[sel]) - calmar_of(y[sel])
        pv = float((diffs <= 0).mean())
        h1 = round(mets(lb[t], *H1)["calmar"] - mets(lb[0.0], *H1)["calmar"], 3)
        h2 = round(mets(lb[t], *H2)["calmar"] - mets(lb[0.0], *H2)["calmar"], 3)
        cb, co = res["tables"]["C0_g0.0"], res["tables"][f"C0_g{t:.1f}"]
        cond = {"dCalmar": round(o["calmar"] - base["calmar"], 3) >= 0.030,
                "dMDD": round(o["mdd"] - base["mdd"], 2) >= 2.0,
                "dCAGR": round(o["cagr"] - base["cagr"], 2) >= -0.50,
                "p": pv <= 0.10,
                "halves": (h1 > 0) and (h2 > 0)}
        res["grid"][f"g{t:.1f}"] = {
            "dCalmar": round(o["calmar"] - base["calmar"], 3),
            "dMDD": round(o["mdd"] - base["mdd"], 2),
            "dCAGR": round(o["cagr"] - base["cagr"], 2),
            "p": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
            "q50": round(float(np.percentile(diffs, 50)), 3),
            "q95": round(float(np.percentile(diffs, 95)), 3),
            "h1": h1, "h2": h2,
            "cond": cond, "pass": all(cond.values()),
            "C0_d": {"dCalmar": round(co["calmar"] - cb["calmar"], 3),
                     "dMDD": round(co["mdd"] - cb["mdd"], 2),
                     "dCAGR": round(co["cagr"] - cb["cagr"], 2)}}

    # 성분 진단(사후, 판정 아님 — 사전등록 §6)
    comp_diag = {}
    for a in ("GOLD", "COM", "USD"):
        cw = c0_frame(1.0, {a: 1.0})
        rc = sim(rmat, cw, 0.004)
        lbx, _ = lb1(rc, cw)
        comp_diag[a] = {"LB1": mets(lbx), "C0": mets(rc, C0LO)}
    res["comp_diag"] = comp_diag

    # 진단: 방어 상태 일수와 바스켓 평균 비중
    Bd = pd.Series(at(B_w, cal), index=cal).fillna(0.0)
    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    bw = Bd.reindex(win)
    res["diag"] = {
        "defense_days_pct": round(float((bw > 0).mean()) * 100.0, 1),
        "mean_B": round(float(bw.mean()), 4),
        "mean_basket_w_g1": round(float(bw.mean()) * 1.0, 4),
        "mean_basket_w_g05": round(float(bw.mean()) * 0.5, 4),
        "turnover_yr": {f"g{t:.1f}": round(float(to[t][to[t].index >= pd.Timestamp(LO)].mean()) * 252.0, 2)
                        for t in (0.0,) + THETA},
        "k_mean": round(float(k_d.loc[win].mean()), 3)}

    yr = {}
    for t in (0.0,) + THETA:
        s = lb[t][lb[t].index >= LO]
        yr[f"g{t:.1f}"] = ((1.0 + s).groupby(s.index.year).prod() - 1.0) * 100.0
    ydf = pd.DataFrame(yr).round(1)
    res["diag"]["year_pct"] = {int(k): {c: float(ydf.loc[k, c]) for c in ydf.columns} for k in ydf.index}
    res["diag"]["year_diff_pp"] = {int(k): round(float(ydf.loc[k, "g1.0"] - ydf.loc[k, "g0.0"]), 1) for k in ydf.index}

    def win5(w0, w1, t):
        w = (lb[t].index >= pd.Timestamp(w0)) & (lb[t].index <= pd.Timestamp(w1))
        return round(float(((1 + lb[t][w]).prod() - 1) * 100), 2)

    res["diag"]["episodes"] = {
        k: {"g0.0": win5(*v, 0.0), "g0.5": win5(*v, 0.5), "g1.0": win5(*v, 1.0)}
        for k, v in {"2015-08": ("2015-08-17", "2015-08-25"), "2020-02": ("2020-02-19", "2020-03-23"),
                     "2022": ("2022-01-01", "2022-12-31"), "2023Q1": ("2023-02-01", "2023-03-31")}.items()}

    # 자기검정: g=0 기준선 vs q151 하네스 LB1_base
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb[0.0].index.intersection(ref.index)
    jc = rC[0.0].index.intersection(ref.index)
    res["selftest"] = {
        "n_overlap": int(len(j)),
        "maxdiff_LB1_vs_q151base": float((lb[0.0].loc[j] - ref.loc[j, "LB1_base"]).abs().max()),
        "maxdiff_C0_vs_q151base": float((rC[0.0].loc[jc] - ref.loc[jc, "C0_base"]).abs().max()),
        "q151_base_expected": "15.03/-25.61/0.587"}

    wB0 = pd.DataFrame({"SPX": 1.0}, index=S_w.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=S_w.index)
    res["bench"] = {"B0": mets(sim(rmat, wB0)), "B1": mets(sim(rmat, wB1))}

    prim = res["grid"]["g1.0"]
    res["verdict"] = {"primary_g1.0": prim["pass"], "secondary_g0.5": res["grid"]["g0.5"]["pass"],
                      "note": "θ=1.0 이 주 판정. 미달이면 축을 닫는다."}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_g0.0": lb[0.0], "LB1_g0.5": lb[0.5], "LB1_g1.0": lb[1.0],
                        "C0_g0.0": rC[0.0], "C0_g0.5": rC[0.5], "C0_g1.0": rC[1.0],
                        "rT2": rT2, "k": k_d, "B_w": Bd}, index=cal)
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps({k: res[k] for k in ("grid", "selftest", "verdict")}, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
