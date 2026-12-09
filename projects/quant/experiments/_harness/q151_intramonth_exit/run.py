#!/usr/bin/env python3
"""q151 — 월중에 주가가 12개월 SMA를 이탈하면 그날 주식 노출을 줄이는가.

사전등록: projects/quant/prereg.md §q151_intramonth_exit.
  f_t = ln(P_t / S_t), S_t = (직전 11개 월말 종가 + 오늘 종가 P_t)/12
  g_t = clip(1 + f_t/0.04, 0, 1); 주식 목표 = 월간 S × g_t, 줄어든 몫은 현금(T-bill)
  월말 결정일에는 g_t = 1 (월간 목표로 스냅)
그 밖의 규칙(인플레·EY·F1·B1 재진입·F2 평활·T 다리·k·배율 1.64·MOC·5bp·조달 T-bill+2.0%) 동결.
창: LB1 판정 2004-01-02~2026-11-30, C0 1배 보고 1988-01-04~2026-11-30. N=1(램프 0.04).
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
RAMP = 0.04
RAMP_SENS = 0.02
LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 151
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
    mdd_trough = dd.idxmin()
    mdd_peak = eq.loc[:mdd_trough].idxmax()
    return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
            "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
            "mdd_peak": str(mdd_peak.date()), "mdd_trough": str(mdd_trough.date())}


def calmar_of(z: np.ndarray) -> float:
    e = np.cumprod(1.0 + z)
    cg = e[-1] ** (252.0 / len(z)) - 1.0
    dd = float((e / np.maximum.accumulate(e) - 1.0).min())
    return cg / abs(dd)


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
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    base_S = pd.Series(at(wC["SPX"], cal), index=cal).fillna(0.0)
    base_B = pd.Series(at(wC["B10"], cal), index=cal).fillna(0.0)

    # ---------------- 일별 12개월 SMA 통계 ----------------
    me_px = spx_px.reindex(Dm).to_numpy(float)
    per = pd.PeriodIndex(cal, freq="M")
    me_per = pd.PeriodIndex(Dm, freq="M")
    pos_of_per = pd.Series(np.arange(len(me_per)), index=me_per)
    j_of_day = pos_of_per.reindex(per).to_numpy()
    cum = np.concatenate([[0.0], np.cumsum(me_px)])
    P = spx_px.to_numpy(float)
    is_me = np.isin(cal.to_numpy(), Dm.to_numpy())
    SMA = np.full(n, np.nan)
    for i in range(n):
        j = j_of_day[i]
        if not np.isfinite(j) or j < 11:
            continue
        j = int(j)
        SMA[i] = (cum[j] - cum[j - 11] + P[i]) / 12.0
    with np.errstate(invalid="ignore", divide="ignore"):
        f = np.log(P / SMA)
    g = np.clip(1.0 + f / RAMP, 0.0, 1.0)
    g[~np.isfinite(g)] = 1.0
    g[is_me] = 1.0                      # 월말 결정일은 월간 목표로 스냅
    with np.errstate(invalid="ignore", divide="ignore"):
        f2 = np.log(P / SMA)
    g2 = np.clip(1.0 + f2 / RAMP_SENS, 0.0, 1.0)
    g2[~np.isfinite(g2)] = 1.0
    g2[is_me] = 1.0

    c0_base = pd.DataFrame({"SPX": base_S.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    c0_over = pd.DataFrame({"SPX": base_S.to_numpy() * g, "B10": base_B.to_numpy()}, index=cal)
    c0_sens = pd.DataFrame({"SPX": base_S.to_numpy() * g2, "B10": base_B.to_numpy()}, index=cal)

    # 월말 결정일은 목표가 같아도 재조정한다(원 엔진과 같은 규약). 오버레이는 노출이 바뀌는 날만 더한다.
    def dated(df: pd.DataFrame) -> pd.DataFrame:
        chg = df.diff().abs().sum(axis=1).fillna(0.0) > 1e-12
        take = chg | df.index.isin(wC.index)
        return df[take]

    tgt_base = c0_base.reindex(wC.index)
    tgt_over = dated(c0_over)
    tgt_sens = dated(c0_sens)
    rC_base = sim(rmat[["SPX", "BOND"]], tgt_base.rename(columns={"B10": "BOND"}), 0.004)
    rC_over = sim(rmat[["SPX", "BOND"]], tgt_over.rename(columns={"B10": "BOND"}), 0.004)
    rC_sens = sim(rmat[["SPX", "BOND"]], tgt_sens.rename(columns={"B10": "BOND"}), 0.004)

    # ---------------- T 다리 (q147/q130 판) ----------------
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

    # ---------------- LB1 조립 ----------------
    def lb1(rC: pd.Series, c0df: pd.DataFrame) -> tuple[pd.Series, pd.Series, pd.DataFrame]:
        c0as = pd.DataFrame({"SPX": at(c0df["SPX"], cal), "BOND": at(c0df["B10"], cal)}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        W = pd.DataFrame({a: 0.5 * (c0as[a].to_numpy() if a in ("SPX", "BOND") else 0.0)
                          + 0.5 * kk * at(wT_m[a], cal) for a in ASSETS_T}, index=cal)
        d = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC + 0.5 * rT2
        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), d, W

    lb1_base, to_base, Wb = lb1(rC_base, c0_base)
    lb1_over, to_over, Wo = lb1(rC_over, c0_over)
    lb1_sens, to_sens, _ = lb1(rC_sens, c0_sens)

    res: dict = {"tables": {}, "diag": {}}
    tab = {"LB1_base": mets(lb1_base), "LB1_over": mets(lb1_over),
           "C0_base": mets(rC_base, C0LO), "C0_over": mets(rC_over, C0LO)}
    res["tables"] = tab
    b, o = tab["LB1_base"], tab["LB1_over"]
    res["d"] = {"dCalmar": round(o["calmar"] - b["calmar"], 3),
                "dMDD": round(o["mdd"] - b["mdd"], 2),
                "dCAGR": round(o["cagr"] - b["cagr"], 2)}
    res["halves"] = {"h1": round(mets(lb1_over, *H1)["calmar"] - mets(lb1_base, *H1)["calmar"], 3),
                     "h2": round(mets(lb1_over, *H2)["calmar"] - mets(lb1_base, *H2)["calmar"], 3)}
    cb, co = mets(rC_base, C0LO), mets(rC_over, C0LO)
    res["c0"] = {"base": cb, "over": co,
                 "d": {"dCalmar": round(co["calmar"] - cb["calmar"], 3),
                       "dMDD": round(co["mdd"] - cb["mdd"], 2),
                       "dCAGR": round(co["cagr"] - cb["cagr"], 2)}}
    sb, so = mets(lb1_sens), mets(lb1_over)
    res["sens_ramp002"] = {"LB1": so, "dCalmar_vs_base": round(so["calmar"] - b["calmar"], 3),
                           "dMDD_vs_base": round(so["mdd"] - b["mdd"], 2),
                           "dCAGR_vs_base": round(so["cagr"] - b["cagr"], 2)}

    # 부트스트랩 p (LB1, ΔCalmar ≤ 0)
    x = lb1_over[(lb1_over.index >= LO) & (lb1_over.index <= HI)].to_numpy(float)
    y = lb1_base[(lb1_base.index >= LO) & (lb1_base.index <= HI)].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    diffs = np.empty(B_BOOT)
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = idx[pick].ravel()
        diffs[i] = calmar_of(x[sel]) - calmar_of(y[sel])
    pv = float((diffs <= 0).mean())
    res["bootstrap"] = {"p_dcalmar_le0": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
                        "q50": round(float(np.percentile(diffs, 50)), 3),
                        "q95": round(float(np.percentile(diffs, 95)), 3),
                        "block": BLOCK, "B": B_BOOT, "seed": SEED}

    # 진단
    gg = pd.Series(g, index=cal)
    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    gw = gg.reindex(win)
    act = gw < 1.0 - 1e-12
    by_year = pd.Series(act.to_numpy(), index=win).groupby(win.year).mean().round(3)
    res["diag"] = {"days_g_lt1_pct": round(float(act.mean()) * 100.0, 1),
                   "mean_g": round(float(gw.mean()), 4),
                   "mean_g_when_lt1": round(float(gw[act].mean()), 4) if act.any() else None,
                   "turnover_yr_base": round(float(to_base[to_base.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
                   "turnover_yr_over": round(float(to_over[to_over.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
                   "act_pct_by_year": {int(k): float(v) for k, v in by_year.items()},
                   "k_mean": round(float(k_d.loc[win].mean()), 3)}
    # 연도별 수익 차
    yr_o = (1.0 + lb1_over[(lb1_over.index >= LO)]).groupby(lb1_over[lb1_over.index >= LO].index.year).prod() - 1.0
    yr_b = (1.0 + lb1_base[(lb1_base.index >= LO)]).groupby(lb1_base[lb1_base.index >= LO].index.year).prod() - 1.0
    yd = ((yr_o - yr_b) * 100.0).round(1)
    res["diag"]["year_diff_pp"] = {int(k): float(v) for k, v in yd.items()}
    # 2015-08 다섯 날
    w15 = (lb1_over.index >= pd.Timestamp("2015-08-19")) & (lb1_over.index <= pd.Timestamp("2015-08-25"))
    res["diag"]["w2015_08"] = {"over_pct": round(float(((1 + lb1_over[w15]).prod() - 1) * 100), 2),
                               "base_pct": round(float(((1 + lb1_base[w15]).prod() - 1) * 100), 2)}

    # 자기검정: g≡1 판 vs q147 L=0 일별
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q147_exec_lag/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb1_base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_base_vs_q147L0": round(float((lb1_base.loc[j] - ref.loc[j, "LB1_L0"]).abs().max()), 10),
                       "maxdiff_C0_base_vs_q147L0": round(float((rC_base.loc[j] - ref.loc[j, "C0_L0"]).abs().max()), 10)}
    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    cond = {"dCalmar": res["d"]["dCalmar"] >= 0.030, "dMDD": res["d"]["dMDD"] >= 2.0,
            "dCAGR": res["d"]["dCAGR"] >= -0.50, "p": pv <= 0.10,
            "halves": (res["halves"]["h1"] > 0) and (res["halves"]["h2"] > 0)}
    res["verdict"] = {"conditions": cond, "pass": all(cond.values())}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": lb1_base, "LB1_over": lb1_over, "C0_base": rC_base, "C0_over": rC_over,
                        "rT2": rT2, "k": k_d, "wT_SPX": at(wT_m["SPX"], cal), "to_base": to_base, "to_over": to_over,
                        "g": pd.Series(g, index=cal)}, index=cal)
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
