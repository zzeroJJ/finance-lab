#!/usr/bin/env python3
"""q147 — LB1 집행을 1·2거래일 늦춰도 같은 지연의 C0 대비 Calmar 우위가 남는가.

사전등록: projects/quant/prereg.md §q147_exec_lag.
규칙 동결(2026-12-09 보드 사양). 바꾸는 것은 집행 오프셋 L 하나.
결정일 D 의 목표를 달력 위치 pos(D)+L 의 종가에 집행한다. L=0 이 현 정본 MOC.
창 2004-01-02~2026-11-30, 편도 5bp, 조달 T-bill+2.0%, 배율 1.64.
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

LO_WARM = "1988-01-04"   # 워밍업 시작(측정 창은 2004-01-02~)
LO = "2004-01-02"        # 측정 창
HI = "2026-11-30"
H1 = ("2004-01-02", "2015-12-31")
H2 = ("2016-01-01", "2026-11-30")
LAGS = (0, 1, 2)
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 147
BASE_H = (1, 3, 12)


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_WARM)) & (cal <= pd.Timestamp(HI))]
    n = len(cal)

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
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

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, spread: float, lag: int) -> pd.Series:
        """집행 오프셋 lag: 결정일 위치 + lag 의 종가에 목표 체결."""
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index)) + lag
        keep = (pos >= 0) & (pos < len(idx))
        exe = {int(p): r for p, r in zip(pos[keep], Tg.to_numpy(float)[keep])}
        M = assets.to_numpy(float)
        n_, m_ = M.shape
        h = np.zeros(m_)
        out = np.zeros(n_)
        tbr = tb.reindex(idx).fillna(0.0).to_numpy(float)
        for t in range(n_):
            cash = 1.0 - h.sum()
            R = float(h @ M[t]) + cash * (tbr[t] + (spread / 252.0 if cash < 0 else 0.0))
            if 1.0 + R > 0:
                h = h * (1.0 + M[t]) / (1.0 + R)
            if t in exe:
                h = exe[t].copy()
            out[t] = R
        return pd.Series(out, index=idx)

    # ---------------- C0 다리 목표 ----------------
    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)

    # ---------------- T 다리 목표 ----------------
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

    wT_m = (sign_score(Dm, BASE_H) * inv_m.div(inv_m.sum(axis=1), axis=0)).fillna(0.0)

    # ---------------- 통합 목표(지연 무관) ----------------
    U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
    U = U[(U >= cal[0]) & (U <= cal[-1])]

    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    rC0 = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB, 0)
    b0 = sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0, 0)
    b1 = sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0, 0)

    def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        tr = (eq / eq.cummax() - 1.0)
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
                "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
                "mdd_peak": str(eq.loc[:tr.idxmin()].idxmax().date()), "mdd_trough": str(tr.idxmin().date())}

    def cm(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        cg = e[-1] ** (252.0 / len(z)) - 1.0
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cg / abs(dd)

    res: dict = {"tables": {}, "diag": {}}
    daily_all = pd.DataFrame(index=cal)
    for L in LAGS:
        rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB, L)
        rT_m = sim(rmat, wT_m, 0.0, L)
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
        mix = 0.5 * rC + 0.5 * rT2

        tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                            "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                            "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                            "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                            "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
        d_to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        posU = cal.get_indexer(U) + L
        to = pd.Series(0.0, index=cal)
        ok = (posU >= 0) & (posU < n)
        to.iloc[posU[ok]] = d_to.to_numpy(float)[ok]

        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * to.to_numpy(float) * BPS / 1e4)
        base = pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)
        daily_all[f"LB1_L{L}"] = base
        daily_all[f"C0_L{L}"] = rC

        tab = {"LB1": mets(base), "C0": mets(rC)}
        d = {"dCalmar": round(tab["LB1"]["calmar"] - tab["C0"]["calmar"], 3),
             "dMDD": round(tab["LB1"]["mdd"] - tab["C0"]["mdd"], 2),
             "dCAGR": round(tab["LB1"]["cagr"] - tab["C0"]["cagr"], 2)}
        tab["d"] = d
        tab["halves"] = {"h1": round(mets(base, *H1)["calmar"] - mets(rC, *H1)["calmar"], 3),
                         "h2": round(mets(base, *H2)["calmar"] - mets(rC, *H2)["calmar"], 3)}
        res["tables"][f"L{L}"] = tab

        x, y = base.to_numpy(float), rC.to_numpy(float)
        rng = np.random.default_rng(SEED)
        nb = len(x) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cm(x[sel]) - cm(y[sel])
        pv = float((diffs <= 0).mean())
        res["bootstrap"] = res.get("bootstrap", {})
        res["bootstrap"][f"L{L}"] = {"p_dcalmar_le0": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
                                     "q50": round(float(np.percentile(diffs, 50)), 3),
                                     "q95": round(float(np.percentile(diffs, 95)), 3),
                                     "block": BLOCK, "B": B_BOOT, "seed": SEED}
        res["diag"][f"L{L}"] = {"k_mean": round(float(k_d.mean()), 3),
                                "turnover_yr": round(float(to[to.index >= pd.Timestamp(LO)].mean()) * 252.0, 2),
                                "n_exe": int(ok.sum())}

    # 자기검정: L=0 대 q146 일별
    daily_out = daily_all[daily_all.index >= pd.Timestamp(LO)]
    sel = "L0"
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q146_oos_window/daily.csv",
                      index_col=0, parse_dates=True)
    j = daily_out.index.intersection(ref.index)
    st_LB1 = float((daily_out.loc[j, "LB1_L0"] - ref.loc[j, "LB1"]).abs().max())
    st_C0 = float((daily_out.loc[j, "C0_L0"] - ref.loc[j, "C0"]).abs().max())
    res["selftest"] = {"n_overlap": int(len(j)), "maxdiff_LB1_L0_vs_q146": round(st_LB1, 10),
                       "maxdiff_C0_L0_vs_q146": round(st_C0, 10),
                       "LB1_mean_w_L0": round(float(daily_out["LB1_L0"].mean()) * 252, 4),
                       "LB1_mean_w_L1": round(float(daily_out["LB1_L1"].mean()) * 252, 4),
                       "LB1_mean_w_L2": round(float(daily_out["LB1_L2"].mean()) * 252, 4)}
    res["bench"] = {"B0": mets(b0), "B1": mets(b1), "C0": mets(rC0)}

    cond = {}
    for L in (1, 2):
        t = res["tables"][f"L{L}"]
        cond[f"L{L}"] = {"dCalmar": t["d"]["dCalmar"] >= 0.030, "dMDD": t["d"]["dMDD"] >= 2.0,
                         "dCAGR": t["d"]["dCAGR"] >= -0.50,
                         "p": res["bootstrap"][f"L{L}"]["p_dcalmar_le0"] <= 0.10,
                         "halves": (t["halves"]["h1"] > 0) and (t["halves"]["h2"] > 0)}
    pass1, pass2 = all(cond["L1"].values()), all(cond["L2"].values())
    res["verdict"] = {"conditions": cond, "pass_L1": pass1, "pass_L2": pass2, "pass": pass1 and pass2}
    res["prereg_note"] = "prereg §3 L=1·2 각각 다섯 조건 전부"

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    daily_out.index.name = "date"
    daily_out.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps({k: res["tables"][k] for k in res["tables"]}, ensure_ascii=False, indent=1))
    print("boot", json.dumps(res["bootstrap"], ensure_ascii=False))
    print("diag", json.dumps(res["diag"], ensure_ascii=False))
    print("selftest", json.dumps(res["selftest"], ensure_ascii=False))
    print("bench", json.dumps(res["bench"], ensure_ascii=False))
    print("verdict", json.dumps(res["verdict"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
