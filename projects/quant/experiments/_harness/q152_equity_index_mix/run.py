#!/usr/bin/env python3
"""q152 — C0 주식 슬리브의 지수 구성을 바꾸면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q152_equity_index_mix.
  f = 대체 지수 가중치 w (시험값 0.30)
  r_S,t = (1-w)·r_SPXTR,t + w·(r_ALT,t + d_ALT/252), d_NASDAQ=0.0090, d_RUT=0.0130
  신호(S·B·EY·F1·F2·T 다리·k·배율 1.64·MOC·5bp·조달 T-bill+2.0%) 동결. 신호는 SPX 가격 그대로.
창: LB1 판정 2004-01-02~2026-11-30, C0 1배 보고 1988-01-04~2026-11-30. N=2(나스닥 30, 러셀 30).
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
B_BOOT, BLOCK, SEED = 2000, 252, 152
BASE_H = (1, 3, 12)

W_ALT = 0.30
ALT_SRC = {"nasdaq": ("nasdaq_comp_yahoo_1d.csv", 0.0090), "rut": ("russell2000_yahoo_1d.csv", 0.0130)}
SENS = [("nasdaq", 0.20, None), ("nasdaq", 0.50, None), ("rut", 0.20, None), ("rut", 0.50, None),
        ("nasdaq", 0.30, 0.0), ("rut", 0.30, 0.0)]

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

    # ---------------- 대체 지수 ----------------
    alt_px, alt_d = {}, {}
    for k, (fn, dv) in ALT_SRC.items():
        s = S.price(fn).reindex(cal).ffill()
        if s.isna().any():
            raise ValueError(f"{fn} 이 창 안에 빈 값이 있다")
        alt_px[k] = s
        alt_d[k] = dv
        print(f"[자료] {k}: {s.index[0].date()}~{s.index[-1].date()} 배당 가정 {dv:.4f}")

    c0_base = pd.DataFrame({"SPX": base_S.to_numpy(), "B10": base_B.to_numpy()}, index=cal)
    tgt_base = c0_base.reindex(wC.index)
    rC_base = sim(rmat[["SPX", "BOND"]], tgt_base.rename(columns={"B10": "BOND"}), 0.004)

    def c0_arm(k: str, w: float, d_override: float | None = None) -> tuple[pd.Series, pd.DataFrame, pd.Series]:
        d = alt_d[k] if d_override is None else d_override
        r_alt = alt_px[k].pct_change().fillna(0.0) + d / 252.0
        ra = pd.DataFrame({"SPX": r_spx.to_numpy(float), "ALT": r_alt.to_numpy(float),
                           "BOND": r_b10.to_numpy(float)}, index=cal)
        tgt = pd.DataFrame({"SPX": (1.0 - w) * wC["SPX"].to_numpy(float),
                            "ALT": w * wC["SPX"].to_numpy(float),
                            "B10": wC["B10"].to_numpy(float)}, index=wC.index)
        return sim(ra, tgt.rename(columns={"B10": "BOND"}), 0.004), ra, tgt

    # ---------------- T 다리 (q147/q151 판) ----------------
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
    COLS = ("SPX", "ALT", "BOND", "GOLD", "COM", "USD")

    def lb1(rC: pd.Series, c0df: pd.DataFrame) -> tuple[pd.Series, pd.Series]:
        c0as = pd.DataFrame({c: at(c0df[c], cal) for c in ("SPX", "ALT", "B10")}, index=cal).fillna(0.0)
        kk = k_d.to_numpy()
        src = {"SPX": "SPX", "ALT": "ALT", "BOND": "B10", "GOLD": None, "COM": None, "USD": None}
        W = pd.DataFrame({c: 0.5 * (c0as[src[c]].to_numpy() if src[c] else 0.0)
                          + 0.5 * kk * (at(wT_m[c], cal) if c in wT_m.columns else 0.0) for c in COLS}, index=cal)
        d = W.diff().abs().sum(axis=1).fillna(0.0)
        mix = 0.5 * rC + 0.5 * rT2
        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * d.to_numpy(float) * BPS / 1e4)
        return pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal), d

    c0df_base = pd.DataFrame({"SPX": base_S.to_numpy(), "ALT": 0.0, "B10": base_B.to_numpy()}, index=cal)
    lb1_base, to_base = lb1(rC_base, c0df_base)

    def build(k: str, w: float, d_override: float | None = None):
        rC, ra, tgt = c0_arm(k, w, d_override)
        c0df = pd.DataFrame({"SPX": at(pd.Series((1.0 - w) * tgt["SPX"].to_numpy(float), index=wC.index), cal),
                             "ALT": at(pd.Series(tgt["ALT"].to_numpy(float), index=wC.index), cal),
                             "B10": at(pd.Series(tgt["B10"].to_numpy(float), index=wC.index), cal)}, index=cal).fillna(0.0)
        r, to = lb1(rC, c0df)
        return rC, r, to

    res: dict = {"tables": {}, "diag": {}}
    arms = {}
    for k in ALT_SRC:
        rC, r, to = build(k, W_ALT)
        arms[k] = {"rC": rC, "lb1": r, "to": to}

    tab = {"LB1_base": mets(lb1_base), "C0_base": mets(rC_base, C0LO)}
    for k in ALT_SRC:
        tab[f"LB1_{k}"] = mets(arms[k]["lb1"])
        tab[f"C0_{k}"] = mets(arms[k]["rC"], C0LO)
    res["tables"] = tab

    b = tab["LB1_base"]
    boots = {}
    xb = lb1_base[(lb1_base.index >= pd.Timestamp(LO)) & (lb1_base.index <= pd.Timestamp(HI))].to_numpy(float)
    for k in ALT_SRC:
        o = tab[f"LB1_{k}"]
        xa = arms[k]["lb1"][(arms[k]["lb1"].index >= pd.Timestamp(LO)) & (arms[k]["lb1"].index <= pd.Timestamp(HI))].to_numpy(float)
        rng = np.random.default_rng(SEED)
        nb = len(xa) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = calmar_of(xa[sel]) - calmar_of(xb[sel])
        pv = float((diffs <= 0).mean())
        boots[k] = {"p_dcalmar_le0": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
                    "q50": round(float(np.percentile(diffs, 50)), 3),
                    "q95": round(float(np.percentile(diffs, 95)), 3), "block": BLOCK, "B": B_BOOT, "seed": SEED}
        cb, co = tab["C0_base"], tab[f"C0_{k}"]
        res.setdefault("d", {})[k] = {"dCalmar": round(o["calmar"] - b["calmar"], 3),
                                      "dMDD": round(o["mdd"] - b["mdd"], 2),
                                      "dCAGR": round(o["cagr"] - b["cagr"], 2),
                                      "c0_dCalmar": round(co["calmar"] - cb["calmar"], 3),
                                      "c0_dMDD": round(co["mdd"] - cb["mdd"], 2),
                                      "c0_dCAGR": round(co["cagr"] - cb["cagr"], 2)}
        res.setdefault("halves", {})[k] = {
            "h1": round(mets(arms[k]["lb1"], *H1)["calmar"] - mets(lb1_base, *H1)["calmar"], 3),
            "h2": round(mets(arms[k]["lb1"], *H2)["calmar"] - mets(lb1_base, *H2)["calmar"], 3)}
    res["bootstrap"] = boots

    # 민감도(판정 아님)
    sens = {}
    for k, w, dv in SENS:
        rC, r, _ = build(k, w, dv)
        mm = mets(r)
        sens[f"{k}_w{w:.2f}_d{'self' if dv is None else dv}"] = {
            "LB1": mm, "dCalmar": round(mm["calmar"] - b["calmar"], 3),
            "dMDD": round(mm["mdd"] - b["mdd"], 2), "dCAGR": round(mm["cagr"] - b["cagr"], 2)}
    res["sensitivity"] = sens

    # 진단
    win = cal[(cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))]
    diag = {"k_mean": round(float(k_d.loc[win].mean()), 3),
            "turnover_yr_base": round(float(to_base[to_base.index >= pd.Timestamp(LO)].mean()) * 252.0, 2)}
    for k in ALT_SRC:
        to = arms[k]["to"]
        diag[f"turnover_yr_{k}"] = round(float(to[to.index >= pd.Timestamp(LO)].mean()) * 252.0, 2)
        yr_o = (1.0 + arms[k]["lb1"][arms[k]["lb1"].index >= pd.Timestamp(LO)]).groupby(
            arms[k]["lb1"][arms[k]["lb1"].index >= pd.Timestamp(LO)].index.year).prod() - 1.0
        yr_b = (1.0 + lb1_base[lb1_base.index >= pd.Timestamp(LO)]).groupby(
            lb1_base[lb1_base.index >= pd.Timestamp(LO)].index.year).prod() - 1.0
        diag[f"year_diff_pp_{k}"] = {int(a): float(v) for a, v in ((yr_o - yr_b) * 100.0).round(1).items()}
        dd_o = (1.0 + arms[k]["lb1"]).cumprod()
        dd_o = dd_o / dd_o.cummax() - 1.0
        ddb = (1.0 + lb1_base).cumprod()
        ddb = ddb / ddb.cummax() - 1.0
        w15 = (arms[k]["lb1"].index >= pd.Timestamp("2015-08-19")) & (arms[k]["lb1"].index <= pd.Timestamp("2015-08-25"))
        diag[f"w2015_08_{k}"] = {"arm_pct": round(float(((1 + arms[k]["lb1"][w15]).prod() - 1) * 100), 2),
                                 "base_pct": round(float(((1 + lb1_base[w15]).prod() - 1) * 100), 2)}
        m22 = (dd_o.index >= pd.Timestamp("2022-01-01")) & (dd_o.index <= pd.Timestamp("2023-12-31"))
        diag[f"ddmin_2022_23_{k}"] = round(float(dd_o[m22].min()) * 100, 2)
    m22b = (ddb.index >= pd.Timestamp("2022-01-01")) & (ddb.index <= pd.Timestamp("2023-12-31"))
    diag["ddmin_2022_23_base"] = round(float(ddb[m22b].min()) * 100, 2)
    res["diag"] = diag

    # 지수 단독
    idxs = {}
    for nm, s in [("SPXpx", spx_px), ("nasdaq", alt_px["nasdaq"]), ("rut", alt_px["rut"])]:
        r = s.reindex(cal).ffill().pct_change().fillna(0.0)
        idxs[nm] = mets(r)
    res["index_standalone"] = idxs

    # 자기검정
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q151_intramonth_exit/daily.csv",
                      index_col=0, parse_dates=True)
    j = lb1_base.index.intersection(ref.index)
    res["selftest"] = {"n_overlap": int(len(j)),
                       "maxdiff_LB1_base_vs_q151base": round(float((lb1_base.loc[j] - ref.loc[j, "LB1_base"]).abs().max()), 12),
                       "maxdiff_C0_base_vs_q151base": round(float((rC_base.loc[j] - ref.loc[j, "C0_base"]).abs().max()), 12)}
    ref7 = pd.read_csv(REPO / "projects/quant/experiments/_harness/q147_exec_lag/daily.csv",
                       index_col=0, parse_dates=True)
    j7 = lb1_base.index.intersection(ref7.index)
    res["selftest"]["maxdiff_LB1_base_vs_q147L0"] = round(float((lb1_base.loc[j7] - ref7.loc[j7, "LB1_L0"]).abs().max()), 10)

    wB0 = pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=wC.index)
    res["bench"] = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0)), "B1": mets(sim(rmat[["SPX", "BOND"]], wB1))}

    verdict = {}
    for k in ALT_SRC:
        dd = res["d"][k]
        cond = {"dCalmar": dd["dCalmar"] >= 0.030, "dCAGR": dd["dCAGR"] >= 0.0,
                "dMDD": dd["dMDD"] >= -2.0, "p": boots[k]["p_dcalmar_le0"] <= 0.10,
                "halves": (res["halves"][k]["h1"] > 0) and (res["halves"][k]["h2"] > 0)}
        verdict[k] = {"conditions": cond, "pass": all(cond.values())}
    res["verdict"] = verdict

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    out = pd.DataFrame({"LB1_base": lb1_base, "C0_base": rC_base, "rT2": rT2, "k": k_d,
                        "to_base": to_base, "S": base_S, "B": base_B}, index=cal)
    for k in ALT_SRC:
        out[f"LB1_{k}"] = arms[k]["lb1"]
        out[f"C0_{k}"] = arms[k]["rC"]
        out[f"to_{k}"] = arms[k]["to"]
    out = out[out.index >= pd.Timestamp(C0LO)]
    out.index.name = "date"
    out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(res, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
