#!/usr/bin/env python3
"""q149 — LB1 두 다리 혼합비를 고정 1/2 대신 추적 위험 균등으로 정하면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q149_lb1_risk_mix (e1b6f45).
바꾸는 것은 두 다리 사이 혼합비 하나. 신호·k·배율 1.64·MOC·5bp·조달 T+2.0% 동결.
  base : 현행 (0.5·C0 + 0.5·k·T)
  ER   : w_T = σ_C0/(σ_C0+σ_T2), 36개월 월간 초과수익 변동성, 1개월 지연, 클립 [0.20,0.80]
  PL   : 같은 평균 혼합을 상수로 고정한 위약 (판정 6번 대조, 성과 인용 금지)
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

LO_WARM = "1988-01-04"
LO = "2004-01-02"
HI = "2026-11-30"
FULL = "1988-01-04"
H1 = ("2004-01-02", "2015-12-31")
H2 = ("2016-01-01", "2026-11-30")
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 149
BASE_H = (1, 3, 12)
CLIP = (0.20, 0.80)
MIX_WIN = 36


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

    def sim(assets: pd.DataFrame, tgt: pd.DataFrame, spread: float) -> pd.Series:
        idx = assets.index
        Tg = tgt.reindex(columns=assets.columns).fillna(0.0)
        pos = idx.get_indexer(pd.DatetimeIndex(Tg.index))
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

    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)

    # ---- C0 다리 (현행 사양 그대로) ----
    orig = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": orig["S"].to_numpy(float), "B10": orig["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(orig["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)
    rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)

    # ---- T 다리 (q148과 같은 식) ----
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
    rT_m = sim(rmat, wT_m, 0.0)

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

    # ---- 혼합비: 두 다리의 월간 초과수익 36개월 변동성 ----
    per_c = (1.0 + rC.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    cex = pd.Series(per_c.reindex(range(len(idxs))).to_numpy(float) - per_tb.reindex(range(len(idxs))).to_numpy(float),
                    index=idxs)
    # σ_T2 는 k를 먹인 T 다리(rT2)의 월간 초과수익 변동성이다(prereg §2).
    per_t2 = (1.0 + rT2.reindex(keepd)).groupby(sg.to_numpy()).prod() - 1.0
    kex = (1.0 + per_t2.reindex(range(len(idxs))).to_numpy(float)) / (1.0 + per_tb.reindex(range(len(idxs))).to_numpy(float)) - 1.0
    kex = pd.Series(kex, index=idxs)
    sigC = cex.rolling(MIX_WIN, min_periods=24).std() * np.sqrt(12.0)
    sigT = kex.rolling(MIX_WIN, min_periods=24).std() * np.sqrt(12.0)
    wT_raw = (sigC / (sigC + sigT)).shift(1)
    wT_m_ = wT_raw.clip(*CLIP).fillna(0.5)
    wT_d = pd.Series(at(wT_m_, cal), index=cal).ffill().fillna(0.5)

    lo_mask = wT_d.index >= pd.Timestamp(LO)
    wbar = float(wT_d[lo_mask].mean())

    # ---- 책 조립 ----
    def book(mode: str) -> tuple[pd.Series, pd.Series, pd.Series]:
        if mode == "base":
            wt = pd.Series(0.5, index=cal)
        elif mode == "ER":
            wt = wT_d
        elif mode == "PL":
            wt = pd.Series(wbar, index=cal)
        else:
            raise ValueError(mode)
        wc = 1.0 - wt
        U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
        U = U[(U >= cal[0]) & (U <= cal[-1])]
        tgt = pd.DataFrame({"SPX": at(wc, U) * wC_asof["SPX"].reindex(U).to_numpy() + at(wt, U) * at(k_d, U) * at(wT_m["SPX"], U),
                            "BOND": at(wc, U) * wC_asof["BOND"].reindex(U).to_numpy() + at(wt, U) * at(k_d, U) * at(wT_m["BOND"], U),
                            "GOLD": at(wt, U) * at(k_d, U) * at(wT_m["GOLD"], U),
                            "COM": at(wt, U) * at(k_d, U) * at(wT_m["COM"], U),
                            "USD": at(wt, U) * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
        d_to = tgt.diff().abs().sum(axis=1).fillna(0.0)
        to = pd.Series(0.0, index=cal)
        posU = cal.get_indexer(U)
        ok = (posU >= 0) & (posU < n)
        to.iloc[posU[ok]] = d_to.to_numpy(float)[ok]

        mix = wc * rC + wt * rT2
        rs = (LEV * mix.reindex(cal).fillna(0.0).to_numpy(float)
              - (LEV - 1.0) * (tb.reindex(cal).fillna(0.0).to_numpy(float) + SPREAD / 252.0)
              - LEV * to.to_numpy(float) * BPS / 1e4)
        b = pd.Series(np.where(1.0 + rs > 0, rs, -0.999), index=cal)
        return b, to, wt

    def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        tr = eq / eq.cummax() - 1.0
        mdd = float(tr.min()) * 100.0
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
                "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
                "mdd_peak": str(eq.loc[:tr.idxmin()].idxmax().date()), "mdd_trough": str(tr.idxmin().date())}

    def cm(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        cg = e[-1] ** (252.0 / len(z)) - 1.0
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cg / abs(dd)

    res: dict = {"window": [LO, HI], "n_days": int(((cal >= pd.Timestamp(LO)) & (cal <= pd.Timestamp(HI))).sum()),
                 "spec": {"lev": LEV, "vol_tgt": VOL_TGT, "vol_cap": VOL_CAP, "spread": SPREAD, "bps": BPS,
                          "clip": list(CLIP), "mix_window": MIX_WIN, "seed": SEED, "block": BLOCK, "B": B_BOOT},
                 "modes": {}, "diag": {}, "tables": {}}
    daily = pd.DataFrame(index=cal)
    tos = {}
    for mode in ("base", "ER", "PL"):
        b, to, wt = book(mode)
        daily[f"LB1_{mode}"] = b
        tos[mode] = to
        res["modes"][mode] = {"LB1": mets(b), "LB1_full": mets(b, FULL, HI)}
    daily["C0"] = rC
    res["modes"]["C0"] = {"C0": mets(rC), "C0_full": mets(rC, FULL, HI)}
    res["diag"] = {
        "wT_mean": round(wbar, 4), "wT_min": round(float(wT_d[lo_mask].min()), 4),
        "wT_max": round(float(wT_d[lo_mask].max()), 4), "wT_sd": round(float(wT_d[lo_mask].std()), 4),
        "wT_clip_hit_frac": round(float(((wT_d[lo_mask] <= CLIP[0] + 1e-9) | (wT_d[lo_mask] >= CLIP[1] - 1e-9)).mean()), 4),
        "sigC_mean": round(float(sigC[sigC.index >= pd.Timestamp(LO)].mean()), 4),
        "sigT_mean": round(float(sigT[sigT.index >= pd.Timestamp(LO)].mean()), 4),
        "turnover_yr": {k: round(float(v[v.index >= pd.Timestamp(LO)].mean()) * 252.0, 2) for k, v in tos.items()},
        "y2015": {k: round(float((1.0 + daily.loc[daily.index.year == 2015, f"LB1_{k}"]).prod() - 1.0) * 100.0, 2)
                  for k in ("base", "ER", "PL")},
        "dd_20150819_25": {k: round(float((1.0 + daily.loc[(daily.index >= "2015-08-19") & (daily.index <= "2015-08-25"),
                                                          f"LB1_{k}"]).prod() - 1.0) * 100.0) for k in ("base", "ER", "PL")},
    }

    base = daily["LB1_base"]

    def compare(mode: str) -> dict:
        v = daily[f"LB1_{mode}"]
        t, b = mets(v), mets(base)
        d = {"dCalmar": round(t["calmar"] - b["calmar"], 3), "dMDD": round(t["mdd"] - b["mdd"], 2),
             "dCAGR": round(t["cagr"] - b["cagr"], 2)}
        halves = {"h1": round(mets(v, *H1)["calmar"] - mets(base, *H1)["calmar"], 3),
                  "h2": round(mets(v, *H2)["calmar"] - mets(base, *H2)["calmar"], 3)}
        x, y = v.to_numpy(float), base.to_numpy(float)
        lo_i = int(np.searchsorted(cal.to_numpy(), np.datetime64(LO)))
        x, y = x[lo_i:], y[lo_i:]
        rng = np.random.default_rng(SEED)
        nb = len(x) // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        diffs = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            diffs[i] = cm(x[sel]) - cm(y[sel])
        return {"LB1": t, "base": b, "d": d, "halves": halves,
                "p_dcalmar_le0": float((diffs <= 0).mean()),
                "q05": round(float(np.percentile(diffs, 5)), 3), "q50": round(float(np.percentile(diffs, 50)), 3),
                "q95": round(float(np.percentile(diffs, 95)), 3)}

    res["tables"]["ER"] = compare("ER")
    res["tables"]["PL"] = compare("PL")

    er, pl = res["tables"]["ER"], res["tables"]["PL"]
    cond = {"dCalmar": er["d"]["dCalmar"] >= 0.030, "dMDD": er["d"]["dMDD"] >= 2.0,
            "dCAGR": er["d"]["dCAGR"] >= -0.50, "p": er["p_dcalmar_le0"] <= 0.10,
            "halves": (er["halves"]["h1"] > 0) and (er["halves"]["h2"] > 0),
            "vs_placebo": (er["d"]["dCalmar"] - pl["d"]["dCalmar"]) >= 0.0}
    res["verdict"] = {"conditions": cond, "pass": all(cond.values()),
                      "ER_minus_PL_calmar": round(er["d"]["dCalmar"] - pl["d"]["dCalmar"], 3)}

    yr = {}
    for y in range(2004, 2027):
        row = {}
        for k in ("base", "ER", "PL"):
            row[k] = round(float((1.0 + daily.loc[daily.index.year == y, f"LB1_{k}"]).prod() - 1.0) * 100.0, 2)
        yr[str(y)] = row
    res["by_year"] = yr

    # ---- 자기검정 ----
    ref = pd.read_csv(REPO / "projects/quant/experiments/_harness/q147_exec_lag/daily.csv",
                      index_col=0, parse_dates=True)
    d_out = daily[daily.index >= pd.Timestamp(LO)]
    jj = d_out.index.intersection(ref.index)
    st = float((d_out.loc[jj, "LB1_base"] - ref.loc[jj, "LB1_L0"]).abs().max())
    res["selftest"] = {"n_overlap_q147": int(len(jj)), "maxdiff_base_vs_q147L0": st}

    b0 = sim(rmat[["SPX", "BOND"]], pd.DataFrame({"SPX": 1.0, "BOND": 0.0}, index=orig["D"]), 0.0)
    b1 = sim(rmat[["SPX", "BOND"]], pd.DataFrame({"SPX": 0.6, "BOND": 0.4}, index=orig["D"]), 0.0)
    res["bench"] = {"B0": mets(b0), "B1": mets(b1)}

    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
    d_out.index.name = "date"
    d_out.to_csv(HERE / "daily.csv", float_format="%.8f")

    print(json.dumps(res["modes"], ensure_ascii=False, indent=1))
    print("diag", json.dumps(res["diag"], ensure_ascii=False))
    print("tables", json.dumps(res["tables"], ensure_ascii=False, indent=1))
    print("selftest", json.dumps(res["selftest"], ensure_ascii=False))
    print("bench", json.dumps(res["bench"], ensure_ascii=False))
    print("verdict", json.dumps(res["verdict"], ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
