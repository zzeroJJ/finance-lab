#!/usr/bin/env python3
"""q215 — TSMOM 유니버스에 REIT(VNQ)를 6번째 자산으로 더하면 LB1A의 CAGR·MDD가 나아지는가.

사전등록: projects/quant/prereg.md §q215_vnq_tsmom (커밋 3349e718).
기준은 보드 equity_daily.csv 의 LB1A. 후보 = LB1A + (1.61/2)(T_k6 - T_k5).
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
os.environ["C0_EXE_LAG"] = "0"
os.environ["C0_END"] = "2026-11-30"
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402
import equity_daily as E  # noqa: E402

RAW = REPO / "data/raw"
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV, VOL_K_TGT, VOL_K_CAP, SPREAD = 1.61, 0.08, 3.0, 0.02
DMDD_THR, DCAGR_THR, COST_BP = 0.5, -0.20, 5.0


def metrics(r):
    eq = np.cumprod(1.0 + r)
    yrs = len(r) / 252.0
    cagr = float(eq[-1] ** (1.0 / yrs) - 1.0) * 100.0
    mdd = float((eq / np.maximum.accumulate(eq) - 1.0).min()) * 100.0
    return cagr, mdd, cagr / abs(mdd)


def month_ret(s):
    s = s.dropna()
    per = pd.PeriodIndex(s.index, freq="M")
    out = (1.0 + s).groupby(per).apply(lambda x: float(np.prod(x)))
    out.index = pd.PeriodIndex(out.index, freq="M")
    return out - 1.0


def daily_returns(gold_ret):
    vnq = pd.read_csv(RAW / "vnq_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"]
    vnq.index = pd.DatetimeIndex(vnq.index)
    vnq = vnq[vnq.index <= pd.Timestamp(HI)]
    return {
        "SPX": pd.Series(np.asarray(A.R_SPX, float), index=pd.DatetimeIndex(A.R_SPX.index)),
        "BOND": pd.Series(np.asarray(A.R_B10, float), index=pd.DatetimeIndex(A.R_B10.index)),
        "GOLD": gold_ret,
        "COM": S.price("spgsci_yahoo_1d.csv").pct_change(),
        "USD": S.price("dxy_yahoo_1d.csv").pct_change(),
        "VNQ": vnq.pct_change(),
    }


def tsmom_weights(rd, tb_m):
    months = pd.PeriodIndex(tb_m.index, freq="M")
    EX = pd.DataFrame({k: month_ret(v).reindex(months) for k, v in rd.items()})
    for k in ("SPX", "BOND", "GOLD", "VNQ"):
        if k in EX:
            EX[k] = EX[k] - tb_m.reindex(months)
    f = pd.DataFrame(0.0, index=months, columns=EX.columns)
    for h in (1, 3, 12):
        r = (1.0 + EX).rolling(h, min_periods=h).apply(np.prod, raw=True) - 1.0
        f += (r > 0).astype(float) / 3.0
    good = ((1.0 + EX).rolling(12, min_periods=12).apply(np.prod, raw=True)).notna().all(axis=1)
    iv = 1.0 / EX.rolling(12, min_periods=12).std()
    W = (f * iv.div(iv.sum(axis=1), axis=0))[good]
    return W


def t_k(rd, W, tb_d):
    per = pd.PeriodIndex(tb_d.index, freq="M")
    Wl = W.sort_index().shift(1)
    Wl.index = pd.PeriodIndex(Wl.index, freq="M")
    wdf = pd.DataFrame({k: pd.Series(Wl[k].reindex(per).to_numpy(float), index=tb_d.index)
                        for k in W.columns})
    rdf = pd.DataFrame({k: v.reindex(tb_d.index).fillna(0.0) for k, v in rd.items()})
    leg = (wdf * rdf).sum(axis=1) + (1.0 - wdf.abs().sum(axis=1)).clip(lower=0.0) * tb_d
    tex_d = leg - tb_d
    tex_m = (1.0 + tex_d).groupby(per).apply(lambda x: float(np.prod(x))) - 1.0
    tex_m.index = pd.PeriodIndex(tex_m.index, freq="M")
    vol36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    kk = (VOL_K_TGT / vol36).clip(upper=VOL_K_CAP)
    kk.index = pd.PeriodIndex(kk.index, freq="M")
    K = kk.shift(1).reindex(per).to_numpy(float)
    K = pd.Series(K, index=tb_d.index).fillna(1.0)
    return tb_d + K * tex_d, K, tex_d


def main():
    A.COST_BPS = 0.0
    eqd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                      parse_dates=["date"]).set_index("date")
    idx = pd.DatetimeIndex(eqd.index)
    sel = (idx >= LO) & (idx <= HI)
    idx = idx[sel]
    r_lb1a = eqd["LB1A"].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
    board = {c: [round(x, 2) for x in metrics(eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float))[:2]]
             for c in ("B0", "B1", "C0", "EQ3T", "LB1A")}
    base = metrics(r_lb1a)

    D = E.load_q54().daily_assets(S.tb_month())
    tb_d = pd.Series(np.asarray(D["tb"], float), index=pd.DatetimeIndex(D["tb"].index))
    cal = pd.DatetimeIndex(tb_d.index)
    gold_d = pd.Series(np.asarray(A.gold_d, float), index=pd.DatetimeIndex(A.gold_d.index))
    gold_ret = gold_d.pct_change().reindex(tb_d.index).fillna(0.0)
    tb_m = month_ret(tb_d)

    rd6 = daily_returns(gold_ret)
    rd5 = {k: v for k, v in rd6.items() if k != "VNQ"}
    W5 = tsmom_weights(rd5, tb_m)
    W6raw = tsmom_weights(rd6, tb_m)
    # VNQ 이력 전 달(2005-08 결정 전)은 5자산 가중, VNQ 가중 0
    W6 = W6raw.combine_first(W5)
    W6["VNQ"] = W6["VNQ"].fillna(0.0)

    tk5, K5, tex5 = t_k(rd5, W5, tb_d)
    tk6, K6, tex6 = t_k(rd6, W6, tb_d)
    # 자기검정: VNQ 가중 0 -> 6자산 다리 = 5자산 다리
    W6z = W5.reindex(columns=W6.columns).fillna(0.0)
    tk6z, _, _ = t_k(rd6, W6z, tb_d)
    self_diff = float(np.max(np.abs(np.asarray(tk6z - tk5))))
    W6n = W6.copy(); W6n["VNQ"] = 0.0
    tk6n, _, _ = t_k(rd6, W6n, tb_d)
    norm_diff = float(np.max(np.abs(np.asarray(tk6n - tk5))))

    tk5v = tk5.reindex(idx).fillna(0.0).to_numpy(float)
    tk6v = tk6.reindex(idx).fillna(0.0).to_numpy(float)
    dvar = (LEV / 2.0) * (tk6v - tk5v)
    r_var = r_lb1a + dvar
    v = metrics(r_var)

    i1 = (idx >= H1[0]) & (idx <= H1[1])
    i2 = (idx >= H2[0]) & (idx <= H2[1])
    d1 = (round(metrics(r_var[i1])[0] - metrics(r_lb1a[i1])[0], 2),
          round(metrics(r_var[i1])[1] - metrics(r_lb1a[i1])[1], 2))
    d2 = (round(metrics(r_var[i2])[0] - metrics(r_lb1a[i2])[0], 2),
          round(metrics(r_var[i2])[1] - metrics(r_lb1a[i2])[1], 2))
    dmdd, dcagr = round(v[1] - base[1], 2), round(v[0] - base[0], 2)
    ok_h = (d1[1] >= 0 and d1[0] >= DCAGR_THR and d2[1] >= 0 and d2[0] >= DCAGR_THR)
    ok = bool(dmdd >= DMDD_THR and dcagr >= DCAGR_THR and ok_h)

    # 5bp 감독: 월별 T 다리 가중 변화(|Δw| 합) × 0.5 × 1.61 × 5bp
    per = pd.PeriodIndex(idx, freq="M")
    wsum = W6.abs().sum(axis=1)
    dw = wsum.diff().abs().fillna(0.0)
    r_cost = r_var.copy()
    pos = {m: np.where(per == m)[0] for m in dw.index}
    for m, val in dw.items():
        nxt = [k for k in dw.index if k > m]
        if nxt and len(pos.get(nxt[0], [])):
            r_cost[pos[nxt[0]][0]] -= float(val) * 0.5 * LEV * COST_BP / 1e4
    mc = metrics(r_cost)

    for c in ("LB1A", "B0", "B1", "C0", "EQ3T"):
        rr = eqd[c].pct_change().fillna(0.0).reindex(idx).to_numpy(float)
        board[c] = [round(metrics(rr)[0], 2), round(metrics(rr)[1], 2)]

    W6v = W6.reindex(per)
    out = {
        "window": [LO, HI], "days": int(len(idx)),
        "board_books": board,
        "base_lb1a": {"cagr": round(base[0], 2), "mdd": round(base[1], 2), "calmar": round(base[2], 3)},
        "candidate": {"cagr": round(v[0], 2), "mdd": round(v[1], 2), "calmar": round(v[2], 3),
                      "dcagr": dcagr, "dmdd": dmdd,
                      "h1": {"dcagr": d1[0], "dmdd": d1[1], "ok": bool(d1[1] >= 0 and d1[0] >= DCAGR_THR)},
                      "h2": {"dcagr": d2[0], "dmdd": d2[1], "ok": bool(d2[1] >= 0 and d2[0] >= DCAGR_THR)}},
        "vnq_weight": {"mean": round(float(W6v["VNQ"].mean()), 3),
                       "max": round(float(W6v["VNQ"].max()), 3),
                       "share_gt0": round(float((W6v["VNQ"] > 0).mean()), 3)},
        "k_mean_5": round(float(K5.reindex(idx).mean()), 2),
        "k_mean_6": round(float(K6.reindex(idx).mean()), 2),
        "corr_tk5_tk6": round(float(np.corrcoef(np.asarray(tk5.reindex(idx)), np.asarray(tk6.reindex(idx)))[0, 1]), 3),
        "selftest_vnq0_maxdiff": self_diff,
        "diagnostic_vnq_weight_zeroed_after_norm_maxdiff": round(norm_diff, 6),
        "cost5bp": {"cagr": round(mc[0], 2), "mdd": round(mc[1], 2)},
        "pass": ok, "verdict": "채택" if ok else "미달",
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
