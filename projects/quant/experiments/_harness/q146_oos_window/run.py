#!/usr/bin/env python3
"""q146 — LB1 사양의 표본 밖 검증: 1991-01-02~2003-12-31 창에서 C0 대비 우위가 남는가.

사전등록: projects/quant/prereg.md §q146_oos_1988 (커밋 713ebdf).

규칙 동결(2026-12-09 보드 사양). 바꾸는 것은 창 하나.
주 창 1991-01-02~2003-12-31(표본 밖), 전 창 1988-01-04~2026-11-30, 안 창 2004-01-02~2026-11-30.
금은 2000-08-30 에서 LBMA pm -> GCF 스팟(수준 맞춤). 집행 MOC, 5bp, 조달 T-bill+2.0%.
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

LO = "1991-01-02"          # 주 창(표본 밖)
LO_FULL = "1988-01-04"     # 전 창
LO_WARM = "1988-01-04"     # 폴백 구간 시작
HI = "2026-11-30"
IS_LO = "2004-01-02"       # 안 창(사양을 고른 창)
H1 = ("1991-01-02", "1997-06-30")
H2 = ("1997-07-01", "2003-12-31")
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 146
BASE_H = (1, 3, 12)


def gold_long(cal: pd.DatetimeIndex) -> tuple[pd.Series, dict]:
    """LBMA pm(1968~) 를 GCF 첫날에서 수준 맞춤해 잇는다."""
    lbma = pd.read_csv(A.RAW / "lbma_gold_pm_1d.csv")
    lbma["date"] = pd.to_datetime(lbma["date"])
    lb = pd.to_numeric(lbma.set_index("date")["close"], errors="coerce").dropna().sort_index()
    gcf = A.gold                       # gold_old + gold_new (2000-08-30~)
    J = gcf.index.min()
    f = float(gcf.loc[J]) / float(lb.asof(J))
    pre = lb[lb.index < J] * f
    out = pd.concat([pre, gcf]).sort_index()
    out = out[~out.index.duplicated(keep="last")]
    return out.reindex(cal).ffill(), {"junction": str(J.date()), "scale": round(f, 4),
                                      "lbma_start": str(lb.index.min().date())}


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[(cal >= pd.Timestamp(LO_FULL)) & (cal <= pd.Timestamp(HI))]

    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    gold_px, gmeta = gold_long(cal)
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

    # ---------------- C0 다리 ----------------
    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)},
                      index=pd.DatetimeIndex(c0t["D"]))
    wC = wC[~wC.index.duplicated(keep="last")]
    rC = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)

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

    def weights_T(D: pd.DatetimeIndex) -> pd.DataFrame:
        f = sign_score(D, BASE_H)
        inv = pd.DataFrame({a: at(inv_m[a].dropna(), D) for a in ASSETS_T}, index=D)
        return (f * inv.div(inv.sum(axis=1), axis=0)).fillna(0.0)

    wT_m = weights_T(Dm)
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
    k_real = sig.shift(1).notna()          # k 가 실제값인 날(폴백 아님)

    rT2 = tb + k_d * (rT_m.reindex(cal).fillna(0.0) - tb)
    mix = 0.5 * rC + 0.5 * rT2

    U = pd.DatetimeIndex(sorted(set(Dm).union(set(wC.index))))
    U = U[(U >= cal[0]) & (U <= cal[-1])]
    tgt = pd.DataFrame({"SPX": 0.5 * wC_asof["SPX"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                        "BOND": 0.5 * wC_asof["BOND"].reindex(U).to_numpy() + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                        "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                        "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                        "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
    to = tgt.diff().abs().sum(axis=1).fillna(0.0).reindex(cal).fillna(0.0)

    def mets(x: pd.Series, lo: str = LO, hi: str = HI) -> dict:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        tr = (eq / eq.cummax() - 1.0)
        t_lo = tr.idxmin()
        t_hi = eq.loc[:t_lo].idxmax()
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2),
                "calmar": round(cagr / abs(mdd), 3), "n": int(len(y)),
                "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
                "mdd_peak": str(t_hi.date()), "mdd_trough": str(t_lo.date())}

    mixn = mix.reindex(cal).fillna(0.0).to_numpy(float)
    tbn = tb.reindex(cal).fillna(0.0).to_numpy(float)
    ton = to.to_numpy(float)
    n = len(cal)
    r = np.zeros(n)
    for t in range(n):
        R = LEV * mixn[t] - (LEV - 1.0) * (tbn[t] + SPREAD / 252.0) - LEV * ton[t] * BPS / 1e4
        r[t] = R if 1.0 + R > 0 else -0.999
    base = pd.Series(r, index=cal)

    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    b0 = sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)
    b1 = sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0)

    def cm(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        cg = e[-1] ** (252.0 / len(z)) - 1.0
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cg / abs(dd)

    wins = {"oos_main": (LO, HI) if False else (LO, "2003-12-31"),
            "oos_warm": (LO_WARM, "2003-12-31"),
            "full": (LO_FULL, HI),
            "is": (IS_LO, HI)}
    tab = {}
    for wname, (lo, hi) in wins.items():
        tab[wname] = {"LB1": mets(base, lo, hi), "C0": mets(rC, lo, hi),
                      "B0": mets(b0, lo, hi), "B1": mets(b1, lo, hi)}
        a, b = tab[wname]["LB1"], tab[wname]["C0"]
        tab[wname]["d"] = {"dCalmar": round(a["calmar"] - b["calmar"], 3),
                           "dMDD": round(a["mdd"] - b["mdd"], 2),
                           "dCAGR": round(a["cagr"] - b["cagr"], 2)}

    # 부트스트랩 ΔCalmar (주 창)
    mw = (base.index >= pd.Timestamp(LO)) & (base.index <= pd.Timestamp("2003-12-31"))
    x, y = base[mw].to_numpy(float), rC[mw].to_numpy(float)
    rng = np.random.default_rng(SEED)
    nb = len(x) // BLOCK
    idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
    diffs = np.empty(B_BOOT)
    for i in range(B_BOOT):
        pick = rng.integers(0, nb, nb)
        sel = idx[pick].ravel()
        diffs[i] = cm(x[sel]) - cm(y[sel])
    pv = float((diffs <= 0).mean())

    def half_calmar(lo, hi):
        a = mets(base, lo, hi)["calmar"]
        b = mets(rC, lo, hi)["calmar"]
        return round(a - b, 3)

    w_lo, w_hi = pd.Timestamp(LO), pd.Timestamp("2003-12-31")
    kin = k_d[(k_d.index >= w_lo) & (k_d.index <= w_hi)]
    br = c0t["branch"]
    br_idx = pd.PeriodIndex(c0t.index)
    br_oos = br[(br_idx >= pd.Period(1991, freq="M")) & (br_idx <= pd.Period(2003, freq="M"))]

    out = {
        "prereg_sha": os.environ.get("PREREG_SHA", "713ebdf"),
        "window": {"main": [LO, "2003-12-31"], "full": [LO_FULL, HI], "is": [IS_LO, HI]},
        "spec": {"lev": LEV, "vol_k_tgt": VOL_TGT, "vol_k_cap": VOL_CAP, "spread": SPREAD,
                 "bps": BPS, "exe": "MOC", "k": "clip(0.08/sig36,0,3)", "mix": "0.5 C0 + 0.5 T'",
                 "gold": gmeta},
        "tables": tab,
        "bootstrap": {"p_dcalmar_le0": pv, "q05": round(float(np.percentile(diffs, 5)), 3),
                      "q50": round(float(np.percentile(diffs, 50)), 3),
                      "q95": round(float(np.percentile(diffs, 95)), 3),
                      "block": BLOCK, "B": B_BOOT, "seed": SEED,
                      "frac_le0": round(float((diffs <= 0).mean()), 3)},
        "halves": {"h1": half_calmar(*H1), "h2": half_calmar(*H2)},
        "diag": {"k_mean_oos": round(float(kin.mean()), 3), "k_min_oos": round(float(kin.min()), 3),
                 "k_max_oos": round(float(kin.max()), 3),
                 "k_cap_share_oos": round(float((kin >= VOL_CAP - 1e-9).mean()), 3),
                 "turnover_yr_oos": round(float(to[(to.index >= w_lo) & (to.index <= w_hi)].mean()) * 252.0, 2),
                 "turnover_yr_is": round(float(to[(to.index >= pd.Timestamp(IS_LO))].mean()) * 252.0, 2),
                 "branch_oos": {k: int(v) for k, v in br_oos.value_counts().items()},
                 "t_weight_mean_oos": {a: round(float(wT_m.loc[(Dm >= w_lo) & (Dm <= w_hi), a].mean()), 3) for a in ASSETS_T}},
    }

    # 판정
    mt = tab["oos_main"]
    cond = {"dCalmar": mt["d"]["dCalmar"] >= 0.030,
            "dMDD": mt["d"]["dMDD"] >= 2.0,
            "dCAGR": mt["d"]["dCAGR"] >= -0.50,
            "p": pv <= 0.10,
            "halves": (out["halves"]["h1"] > 0) and (out["halves"]["h2"] > 0),
            "full": (tab["full"]["d"]["dCalmar"] >= 0.030) and (tab["full"]["d"]["dCAGR"] >= -0.50)}
    out["verdict"] = {"conditions": cond, "pass": all(cond.values())}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    daily = pd.DataFrame({"LB1": base, "C0": rC, "B0": b0, "B1": b1})
    daily.index.name = "date"
    daily.to_csv(HERE / "daily.csv", float_format="%.8f")
    print(json.dumps(out["tables"], ensure_ascii=False, indent=1))
    print("boot", out["bootstrap"], "halves", out["halves"])
    print("diag", {k: v for k, v in out["diag"].items() if k != "t_weight_mean_oos"})
    print("t_w", out["diag"]["t_weight_mean_oos"])
    print("verdict", out["verdict"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
