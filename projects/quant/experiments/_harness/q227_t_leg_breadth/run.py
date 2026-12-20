#!/usr/bin/env python3
"""q227 — LB1A의 T 다리 SPX 비중도 브레드스 b로 줄이면(κ 0.50·1.00) CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q227_t_leg_breadth (커밋 5f3d984c).
기존 엔진(equity_daily·q054 daily_assets·q051 tsmom_weights)을 그대로 쓴다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
sys.path.insert(0, str(REPO / "projects/quant/code"))
sys.path.insert(0, str(REPO / "projects/quant/lib"))
sys.path.insert(0, str(REPO / "projects/quant/experiments/q051_turnover_cost"))

import equity_daily as E  # noqa: E402  (환경변수·경로 설정 겸용)
import c0_lib as A  # noqa: E402
import c0_books as Q6B  # noqa: E402
import sleeves as S  # noqa: E402

LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
KAPPAS = (0.50, 1.00)
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0
LEV = 1.61
BOARD = REPO / "projects/quant/knowledge/board"
COLS = ["SPX", "BOND", "GOLD", "COM", "USD"]


def metrics(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    dd = eq / np.maximum.accumulate(eq) - 1.0
    mdd = float(dd.min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def mdd_span(r, idx):
    eq = np.cumprod(1.0 + r)
    dd = eq / np.maximum.accumulate(eq) - 1.0
    j = int(np.argmin(dd))
    i = int(np.argmax(eq[: j + 1]))
    return str(idx[i].date()), str(idx[j].date())


def main():
    Q54 = E.load_q54()
    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    Q51 = sys.modules["run"]

    b0 = Q6B.monthly_books(0)
    dts = pd.DatetimeIndex(b0["C0"].index)
    cal = pd.DatetimeIndex(A.CAL)
    f_all = E.breadth(cal)
    f_dec = f_all.reindex(dts).ffill().fillna(0.5).to_numpy(float)
    wS_dec = b0["C0"]["SPX"].to_numpy(float)

    W, _, _ = Q51.tsmom_weights(tb_m)  # 월별 TSMOM 가중 (PeriodIndex)
    b_per = pd.Series(f_dec, index=pd.PeriodIndex(dts, freq="M"))
    b_per = b_per[~b_per.index.duplicated(keep="last")]
    bW = b_per.reindex(W.index).ffill().fillna(0.5).to_numpy(float)
    assert np.isfinite(bW).all()

    # 기존 daily_assets와 같은 자산 일별 수익
    tb_d = A.R_TB.copy()
    tb_d.index = pd.DatetimeIndex(tb_d.index)
    gold_d = A.gold_d.copy()
    gold_d.index = pd.DatetimeIndex(gold_d.index)
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    px = {
        "SPX": A.R_SPX, "BOND": A.R_B10, "GOLD": gold_ret,
        "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
        "USD": S.price("dxy_yahoo_1d.csv").pct_change(),
    }
    Rd = pd.DataFrame({k: v.reindex(tb_d.index).fillna(0.0) for k, v in px.items()})
    per_d = pd.PeriodIndex(tb_d.index, freq="M")

    def t_leg_modified(kappa):
        Wm = W.copy()
        factor = 1.0 - kappa * (1.0 - bW)
        Wm["SPX"] = W["SPX"].to_numpy(float) * factor
        Wl = Wm.shift(1)
        Wl.index = pd.PeriodIndex(Wl.index, freq="M")
        Wd = pd.DataFrame({k: pd.Series(Wl[k].reindex(per_d).fillna(0.0).to_numpy(),
                                       index=tb_d.index) for k in COLS})
        gross = Wd.abs().sum(axis=1)
        return (Wd * Rd).sum(axis=1) + (1.0 - gross).clip(lower=0.0) * tb_d, Wm, factor

    # C0A 일별 수익 (equity_daily.build와 같은 식)
    wn = pd.Series(wS_dec * f_dec, index=dts)
    rS_all = pd.Series(np.asarray(A.R_SPX, float), index=cal)
    rB_all = pd.Series(np.asarray(A.R_B10, float), index=cal)

    board = pd.read_csv(BOARD / "equity_daily.csv", parse_dates=["date"]).set_index("date")
    idx_all = pd.DatetimeIndex(D["tb"].index)
    sel = (idx_all >= LO) & (idx_all <= HI)
    idx = idx_all[sel]
    tb = D["tb"].reindex(idx).fillna(0.0).to_numpy(float)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0).to_numpy(float)
    wd = wn.reindex(idx, method="ffill").fillna(0.5).to_numpy(float)
    r_c0a = (wd * rS_all.reindex(idx).fillna(0.0).to_numpy(float)
             + (1.0 - wd) * rB_all.reindex(idx).fillna(0.0).to_numpy(float))

    board_d = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1A"):
        rr = board[c].loc[LO:HI].pct_change().fillna(0.0).to_numpy(float)
        m = metrics(rr)
        board_d[c] = [round(m[0], 2), round(m[1], 2)]
    r_board_lb1a = board["LB1A"].loc[LO:HI].pct_change().fillna(0.0).to_numpy(float)
    base = metrics(r_board_lb1a)

    def lb1a_for(kappa):
        tsm, Wm, factor = t_leg_modified(kappa)
        full = pd.DatetimeIndex(D["tb"].index)
        tb_f = D["tb"].reindex(full).fillna(0.0)
        tex_f = tsm.reindex(full).ffill().fillna(0.0) - tb_f
        per_f = pd.PeriodIndex(full, freq="M")
        texm = tex_f.groupby(per_f).apply(lambda x: (1.0 + x).prod() - 1.0)
        vol36 = texm.rolling(36, min_periods=24).std() * np.sqrt(12.0)
        kk = (E.VOL_K_TGT / vol36).clip(upper=E.VOL_K_CAP)
        kk.index = pd.PeriodIndex(kk.index, freq="M")
        kd = kk.shift(1).reindex(per_f).ffill().fillna(1.0)
        Kv = pd.Series(np.asarray(kd, dtype=float), index=full)
        T_k = tb_f + Kv * tex_f
        Tk_v = T_k.reindex(idx).ffill().fillna(0.0).to_numpy(float)
        M = 0.5 * C0 + 0.5 * Tk_v
        saved = Q54.LEV_HI
        Q54.LEV_HI = LEV
        r_lb1, _, _ = Q54.path(M, tb, np.ones(len(M)), "fixed")
        Q54.LEV_HI = saved
        r_lb1a = r_lb1 + 0.5 * (r_c0a - C0)
        r_lb1a[0] = 0.0  # equity_daily 곡선과 같은 첫날 1.0 규약
        return r_lb1a, Kv.reindex(idx).ffill().fillna(1.0).to_numpy(), Wm, factor

    r0, Kv0, Wm0, fac0 = lb1a_for(0.0)
    self_maxdiff = float(np.max(np.abs(r0[1:] - r_board_lb1a[1:])))
    m0 = metrics(r0)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    bh1, bh2 = metrics(r_board_lb1a[i1]), metrics(r_board_lb1a[i2])

    spx_w_base = 0.5 * LEV * (W.shift(1).reindex(per_d).fillna(0.0)["SPX"].to_numpy())

    variants = {}
    any_pass = False
    for k in KAPPAS:
        rv, Kv, Wm, factor = lb1a_for(k)
        v = metrics(rv)
        v1, v2 = metrics(rv[i1]), metrics(rv[i2])
        d1 = (round(v1[0] - bh1[0], 2), round(v1[1] - bh1[1], 2))
        d2 = (round(v2[0] - bh2[0], 2), round(v2[1] - bh2[1], 2))
        dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
        ok1 = bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)
        ok2 = bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)
        ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok1 and ok2)
        any_pass = any_pass or ok
        # 5bp 감독: 월별 SPX 가중 변화 × 0.5 × 1.61
        Wl_b = W["SPX"].shift(1)
        Wl_v = Wm["SPX"].shift(1)
        dW = (Wl_v - Wl_b).abs().reindex(W.index)
        ann_cost_pct = float(dW.mean() * 12.0 * 0.5 * LEV * COST_BP / 1e4 * 100.0)
        spx_w = 0.5 * LEV * pd.Series(Wl_v.reindex(per_d).fillna(0.0).to_numpy(), index=tb_d.index).reindex(idx).fillna(0.0)
        yrs = idx.year.to_numpy()
        yearly = {}
        for y in (2008, 2015, 2020, 2022, 2023):
            mk = yrs == y
            yearly[str(y)] = [round(float(np.prod(1.0 + rv[mk]) - 1.0) * 100.0, 2),
                              round(float(np.prod(1.0 + r_board_lb1a[mk]) - 1.0) * 100.0, 2)]
        variants[f"kappa_{k:.2f}"] = {
            "cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
            "dcagr": dcagr, "dmdd": dmdd,
            "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": ok1},
            "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": ok2},
            "mdd_span": mdd_span(rv, idx),
            "cost5bp_ann_pct": round(ann_cost_pct, 3),
            "k_mean": round(float(Kv.mean()), 3),
            "spx_factor_mean": round(float(factor.mean()), 3),
            "t_spx_weight_mean_pct": round(float(spx_w.mean() * 100.0), 2),
            "yearly": yearly,
            "pass": ok,
        }

    base_spx_w = pd.Series(spx_w_base, index=pd.DatetimeIndex(D["tb"].index)).reindex(idx).to_numpy()
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board_d,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3),
                      "mdd_span": mdd_span(r_board_lb1a, idx)},
        "self_check_kappa0_lb1a": [round(m0[0], 2), round(m0[1], 2)],
        "self_check_max_diff": self_maxdiff,
        "t_spx_weight_base_mean_pct": round(float(base_spx_w.mean() * 100.0), 2),
        "k_base_mean": round(float(Kv0.mean()), 3),
        "breadth_b_mean": round(float(bW.mean()), 3),
        "variants": variants,
        "thresholds": {"dmdd": DMDD_THR, "dcagr": DCAGR_THR, "cost_bp": COST_BP},
        "pass_any": bool(any_pass),
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
