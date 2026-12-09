#!/usr/bin/env python3
"""q141 — C0 방어 슬리브(10년채)에 채권 자체 12개월 초과수익 게이트를 걸면 낙폭이 얕아지는가.

사전등록: projects/quant/prereg.md §q141_c0_bond_trend (커밋 c13c155).

f_t = 10년채 총수익 12개월 수익 − T-bill 12개월 수익(결정일 값).
m_t = clip(f_t / tau, 0, 1). C0: S 그대로, B' = B*m, 나머지는 현금.
tau ∈ {0.05(주), 0.10}. MOC, 5bp, 창 1988-01-04~2026-11-30(C0) / 2004~ (LB1).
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

LO, HI = "1988-01-04", "2026-11-30"
LO_LB = "2004-01-02"
HALF = "2007-12-31"
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = HI

import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402

LEV, VOL_TGT, VOL_CAP, SPREAD, BPS = 1.64, 0.08, 3.0, 0.02, 5.0
ASSETS_T = ("SPX", "BOND", "GOLD", "COM", "USD")
EXC = ("SPX", "BOND", "GOLD")
B_BOOT, BLOCK, SEED = 2000, 252, 141
TAUS = {"tau_0.05": 0.05, "tau_0.10": 0.10}
PRIMARY = "tau_0.05"


def main() -> int:
    A.COST_BPS = 0.0
    cal = pd.DatetimeIndex(A.CAL)
    cal = cal[cal <= pd.Timestamp(HI)]
    tb = pd.Series(np.asarray(A.R_TB, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_spx = pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    r_b10 = pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).fillna(0.0)
    spx_px = pd.Series(np.asarray(A.spxt_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
    b10_px = (1.0 + r_b10).cumprod()
    tb_px = (1.0 + tb).cumprod()
    gold_px = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.CAL)).reindex(cal).ffill()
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

    def turn_of(tgt: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.Series:
        t = tgt.diff().abs().sum(axis=1).fillna(0.0)
        return t.reindex(idx).fillna(0.0)

    # ---------------- C0 다리 ----------------
    me = pd.DatetimeIndex(A.ME)
    Dm = me[me <= cal[-1]]
    m, _ = A.monthly_view(0)
    c0t = A.c0_targets(m).dropna(subset=["S", "B"])
    Dec = pd.DatetimeIndex(c0t["D"])
    wC = pd.DataFrame({"SPX": c0t["S"].to_numpy(float), "B10": c0t["B"].to_numpy(float)}, index=Dec)
    wC = wC[~wC.index.duplicated(keep="last")]

    # 채권 12개월 초과수익 (결정일 값)
    f12 = (at(b10_px, Dec) / at(b10_px, Dec - pd.DateOffset(months=12)) - 1.0) \
        - (at(tb_px, Dec) / at(tb_px, Dec - pd.DateOffset(months=12)) - 1.0)
    f12 = pd.Series(f12, index=Dec)

    def gated(tau: float) -> pd.DataFrame:
        mm = np.clip(f12.to_numpy(float) / tau, 0.0, 1.0)
        mm = np.where(np.isfinite(f12.to_numpy(float)), mm, 1.0)  # 창 초반 결측은 게이트 없음
        out = pd.DataFrame({"SPX": wC["SPX"].to_numpy(float),
                            "B10": wC["B10"].to_numpy(float) * mm}, index=Dec)
        return out

    base_c0 = sim(rmat[["SPX", "BOND"]], wC.rename(columns={"B10": "BOND"}), A.TB)
    to_base = turn_of(wC, cal)
    c0_base = base_c0 - to_base * BPS / 1e4

    cells_c0, cells_lb = {}, {}
    gated_c0, gated_to, gate_stats = {}, {}, {}
    for lab, tau in TAUS.items():
        g = gated(tau)
        r = sim(rmat[["SPX", "BOND"]], g.rename(columns={"B10": "BOND"}), A.TB)
        to = turn_of(g, cal)
        gated_c0[lab], gated_to[lab] = r, to
        cells_c0[lab] = r - to * BPS / 1e4
        mm = np.clip(f12.to_numpy(float) / tau, 0.0, 1.0)
        ok = np.isfinite(f12.to_numpy(float))
        gate_stats[lab] = {"m_mean": round(float(mm[ok].mean()), 3),
                           "m_below1_share": round(float((mm[ok] < 1 - 1e-9).mean()), 3),
                           "m_zero_share": round(float((mm[ok] <= 1e-9).mean()), 3),
                           "f_mean": round(float(f12[ok].mean()), 4)}

    # ---------------- T 다리 (보드 사양) ----------------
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

    fT = sign_score(Dm, (1, 3, 12))
    invd = pd.DataFrame({a: at(inv_m[a].dropna(), Dm) for a in ASSETS_T}, index=Dm)
    wT_m = (fT * invd.div(invd.sum(axis=1), axis=0)).fillna(0.0)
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

    wC_asof = pd.DataFrame({"SPX": at(wC["SPX"], cal), "BOND": at(wC["B10"], cal)}, index=cal).fillna(0.0)

    def book_turn(c0_targets: pd.DataFrame) -> pd.Series:
        U = pd.DatetimeIndex(sorted(set(Dm).union(set(c0_targets.index))))
        U = U[(U >= cal[0]) & (U <= cal[-1])]
        c0a = pd.DataFrame({"SPX": at(c0_targets["SPX"], U), "BOND": at(c0_targets["B10"], U)}, index=U).fillna(0.0)
        tgt = pd.DataFrame({"SPX": 0.5 * c0a["SPX"] + 0.5 * at(k_d, U) * at(wT_m["SPX"], U),
                            "BOND": 0.5 * c0a["BOND"] + 0.5 * at(k_d, U) * at(wT_m["BOND"], U),
                            "GOLD": 0.5 * at(k_d, U) * at(wT_m["GOLD"], U),
                            "COM": 0.5 * at(k_d, U) * at(wT_m["COM"], U),
                            "USD": 0.5 * at(k_d, U) * at(wT_m["USD"], U)}, index=U)
        return turn_of(tgt, cal)

    mix_base = 0.5 * base_c0 + 0.5 * rT2
    to_lb_base = book_turn(wC)

    def mets(x: pd.Series, lo=LO, hi=HI) -> dict:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        days = (y.index[-1] - y.index[0]).days
        cagr = float(eq.iloc[-1] ** (365.25 / days) - 1.0) * 100.0
        mdd = float((eq / eq.cummax() - 1.0).min()) * 100.0
        tr = (eq / eq.cummax() - 1.0)
        t_lo = tr.idxmin()
        t_hi = eq.loc[:t_lo].idxmax()
        return {"cagr": round(cagr, 2), "mdd": round(mdd, 2), "calmar": round(cagr / abs(mdd), 3),
                "n": int(len(y)), "start": str(y.index[0].date()), "end": str(y.index[-1].date()),
                "mdd_peak": str(t_hi.date()), "mdd_trough": str(t_lo.date())}

    def book_ret(mix: pd.Series, to: pd.Series) -> pd.Series:
        mn = mix.reindex(cal).fillna(0.0).to_numpy(float)
        tbn = tb.reindex(cal).fillna(0.0).to_numpy(float)
        ton = to.to_numpy(float)
        R = LEV * mn - (LEV - 1.0) * (tbn + SPREAD / 252.0) - LEV * ton * BPS / 1e4
        return pd.Series(R, index=cal)

    lb_base = book_ret(mix_base, to_lb_base)

    def half(x: pd.Series, lo, hi) -> float:
        y = x[(x.index >= lo) & (x.index <= hi)].fillna(0.0)
        eq = (1.0 + y).cumprod()
        d = (y.index[-1] - y.index[0]).days
        c = float(eq.iloc[-1] ** (365.25 / d) - 1.0) * 100.0
        m_ = float((eq / eq.cummax() - 1.0).min()) * 100.0
        return c / abs(m_)

    def cm(z: np.ndarray) -> float:
        e = np.cumprod(1.0 + z)
        cg = e[-1] ** (252.0 / len(z)) - 1.0
        dd = float((e / np.maximum.accumulate(e) - 1.0).min())
        return cg / abs(dd)

    def boot(cand: pd.Series, base: pd.Series, lo, hi, rng) -> tuple[float, float, float]:
        a = cand[(cand.index >= lo) & (cand.index <= hi)].fillna(0.0)
        b = base[(base.index >= lo) & (base.index <= hi)].fillna(0.0)
        x, y = a.to_numpy(float), b.to_numpy(float)
        n = len(x)
        nb = n // BLOCK
        idx = np.arange(nb * BLOCK).reshape(nb, BLOCK)
        d = np.empty(B_BOOT)
        for i in range(B_BOOT):
            pick = rng.integers(0, nb, nb)
            sel = idx[pick].ravel()
            d[i] = cm(x[sel]) - cm(y[sel])
        return round(float((d <= 0).mean()), 3), round(float(d.std()), 4), round(float(2.802 * d.std()), 3)

    # B0·B1
    wB0 = pd.DataFrame({"SPX": 1.0, "B10": 0.0}, index=wC.index)
    wB1 = pd.DataFrame({"SPX": 0.6, "B10": 0.4}, index=wC.index)
    basis = {"B0": mets(sim(rmat[["SPX", "BOND"]], wB0.rename(columns={"B10": "BOND"}), 0.0)),
             "B1": mets(sim(rmat[["SPX", "BOND"]], wB1.rename(columns={"B10": "BOND"}), 0.0))}
    base_m = mets(c0_base)
    lb_base_m = mets(lb_base, LO_LB, HI)

    out = {"prereg_sha": "c13c155", "window_c0": [LO, HI], "window_lb1": [LO_LB, HI],
           "half_split": HALF,
           "spec": {"lev": LEV, "tau": TAUS, "primary": PRIMARY, "bps": BPS, "exe": "MOC",
                    "gate": "m = clip(f12/tau,0,1); B'=B*m, rest cash",
                    "c0_branch": "S unchanged"},
           "basis": basis, "c0_base": dict(book=base_m, turnover_yr=round(float(to_base.mean()) * 252.0, 2)),
           "lb1_base": dict(book=lb_base_m, turnover_yr=round(float(to_lb_base.mean()) * 252.0, 2)),
           "gate_stats": gate_stats, "cells_c0": {}, "cells_lb1": {}}

    rng = np.random.default_rng(SEED)
    for lab, tau in TAUS.items():
        cand = cells_c0[lab]
        m_c = mets(cand)
        p, se, mde = boot(cand, c0_base, LO, HI, rng)
        h1 = round(half(cand, LO, HALF) - half(c0_base, LO, HALF), 3)
        h2 = round(half(cand, HALF, HI) - half(c0_base, HALF, HI), 3)
        cell = {"tau": tau, "book": m_c,
                "d": {"dcagr": round(m_c["cagr"] - base_m["cagr"], 2),
                      "dmdd": round(m_c["mdd"] - base_m["mdd"], 2),
                      "dcalmar": round(m_c["calmar"] - base_m["calmar"], 3)},
                "p_dcalmar": p, "se": se, "mde": mde,
                "half": {"h1": h1, "h2": h2},
                "turnover_yr": round(float(gated_to[lab].mean()) * 252.0, 2),
                "d_vs_2022_excluded": None}
        # 2022년 제외
        exc = cand.index[(cand.index < "2022-01-01") | (cand.index > "2022-12-31")]
        y = cand.reindex(exc).fillna(0.0)
        yb = c0_base.reindex(exc).fillna(0.0)
        e1 = (1.0 + y).cumprod()
        e0 = (1.0 + yb).cumprod()
        c1 = float(e1.iloc[-1] ** (365.25 / (y.index[-1] - y.index[0]).days) - 1.0) * 100.0
        c0v = float(e0.iloc[-1] ** (365.25 / (y.index[-1] - y.index[0]).days) - 1.0) * 100.0
        m1 = float((e1 / e1.cummax() - 1.0).min()) * 100.0
        m0 = float((e0 / e0.cummax() - 1.0).min()) * 100.0
        cell["d_vs_2022_excluded"] = {"dcalmar": round(c1 / abs(m1) - c0v / abs(m0), 3)}
        cell["pass"] = bool(cell["d"]["dcalmar"] >= 0.030 and cell["d"]["dmdd"] >= 2.0
                            and cell["d"]["dcagr"] >= -0.50 and p <= 0.10 and h1 > 0 and h2 > 0)
        out["cells_c0"][lab] = cell
        print("C0", lab, m_c, cell["d"], "p", p, "half", h1, h2, "to", cell["turnover_yr"],
              "PASS" if cell["pass"] else "fail", flush=True)

        # LB1 전파
        mix = 0.5 * gated_c0[lab] + 0.5 * rT2
        to_lb = book_turn(gated(tau))
        lb = book_ret(mix, to_lb)
        m_l = mets(lb, LO_LB, HI)
        p_l, se_l, mde_l = boot(lb.reindex(cal), lb_base.reindex(cal), LO_LB, HI, rng)
        h1l = round(half(lb, LO_LB, HALF) - half(lb_base, LO_LB, HALF), 3)
        h2l = round(half(lb, HALF, HI) - half(lb_base, HALF, HI), 3)
        out["cells_lb1"][lab] = {"book": m_l,
                                 "d": {"dcagr": round(m_l["cagr"] - lb_base_m["cagr"], 2),
                                       "dmdd": round(m_l["mdd"] - lb_base_m["mdd"], 2),
                                       "dcalmar": round(m_l["calmar"] - lb_base_m["calmar"], 3)},
                                 "p_dcalmar": p_l, "mde": mde_l,
                                 "half": {"h1": h1l, "h2": h2l},
                                 "turnover_yr": round(float(to_lb.mean()) * 252.0, 2),
                                 "pass_gate": bool(m_l["mdd"] - lb_base_m["mdd"] >= 1.0
                                                   and m_l["cagr"] - lb_base_m["cagr"] >= -0.50)}
        print("LB1", lab, m_l, out["cells_lb1"][lab]["d"], "p", p_l, "half", h1l, h2l,
              "GATE" if out["cells_lb1"][lab]["pass_gate"] else "fail", flush=True)

    # 연도별 (주 칸, C0)
    prim = cells_c0[PRIMARY]
    yb = (1.0 + c0_base).groupby(c0_base.index.year).prod() - 1.0
    yp = (1.0 + prim).groupby(prim.index.year).prod() - 1.0
    out["yearly_c0_base_vs_primary"] = {str(int(k)): [round(float(yb[k]) * 100, 2), round(float(yp[k]) * 100, 2)]
                                        for k in yb.index}
    ylb = (1.0 + lb_base[(lb_base.index >= LO_LB)]).groupby(lb_base[lb_base.index >= LO_LB].index.year).prod() - 1.0
    mix_p = 0.5 * gated_c0[PRIMARY] + 0.5 * rT2
    lb_p = book_ret(mix_p, book_turn(gated(TAUS[PRIMARY])))
    ylp = (1.0 + lb_p[lb_p.index >= LO_LB]).groupby(lb_p[lb_p.index >= LO_LB].index.year).prod() - 1.0
    out["yearly_lb1_base_vs_primary"] = {str(int(k)): [round(float(ylb[k]) * 100, 2), round(float(ylp[k]) * 100, 2)]
                                         for k in ylb.index}

    # 채권 12개월 초과수익이 0 미만인 해
    fy = f12.groupby(f12.index.year).last()
    out["f12_year_end_below_zero"] = [int(y) for y in fy.index[fy < 0]]
    out["f12_year_end"] = {str(int(k)): round(float(v) * 100, 2) for k, v in fy.items()}

    json.dump(out, open(HERE / "result.json", "w"), ensure_ascii=False, indent=1)
    pd.DataFrame({"c0_base": c0_base, "c0_primary": prim,
                  "lb1_base": lb_base, "lb1_primary": lb_p}).to_csv(HERE / "daily.csv")
    print("basis", basis)
    print("c0_base", base_m, "lb1_base", lb_base_m)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
