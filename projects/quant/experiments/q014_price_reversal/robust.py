"""q014 강건성·진단 (판정 미사용). 사전등록 §5 R1~R6.

실행: /home/rakazo/venv/bin/python robust.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

import run as q

HERE = Path(__file__).resolve().parent
SEED = 20261116


def main() -> int:
    d = q.load()
    rng = np.random.default_rng(SEED)
    out: dict = {"id": "q014_price_reversal", "note": "강건성·진단, 판정 미사용"}
    trend = q.weights_trend(d, 12)
    c0l = q.simulate(d, trend)
    rc12 = q.simulate(d, q.weights_reversal(d, 12, match=True, lev=True, c0l_stock=trend["stock"]))
    base_c = q.metrics(c0l, q.LO, q.HI)["cagr"]

    # R1 비용
    r1 = {}
    for c in (5.0, 10.0, 20.0):
        w = q.weights_reversal(d, 12, match=True, lev=True, c0l_stock=trend["stock"])
        s = q.simulate(d, w, cost_bps=c)
        b = q.simulate(d, trend, cost_bps=c)
        r1[f"cost_{int(c)}bp"] = {"rc12_cagr": q.metrics(s, q.LO, q.HI)["cagr"],
                                 "rc12_mdd": q.metrics(s, q.LO, q.HI)["mdd"],
                                 "d_cagr_vs_c0l": round(q.metrics(s, q.LO, q.HI)["cagr"]
                                                        - q.metrics(b, q.LO, q.HI)["cagr"], 2)}
    out["R1_cost"] = r1

    # R2 듀레이션
    r2 = {}
    for D in (5.0, 7.0, 10.0):
        dd = d.copy()
        dd["r_bond"] = dd["gs10"].shift(1) / 1200.0 - D * dd["dy10"] / 100.0
        dd = dd.dropna(subset=["r_bond"])
        t2 = q.weights_trend(dd, 12)
        c2 = q.simulate(dd, t2)
        r2b = q.simulate(dd, q.weights_reversal(dd, 12, match=True, lev=True, c0l_stock=t2["stock"]))
        ma = q.metrics(r2b, q.LO, q.HI); mb = q.metrics(c2, q.LO, q.HI)
        r2[f"D{int(D)}"] = {"rc12_cagr": ma["cagr"], "rc12_mdd": ma["mdd"],
                            "c0l_cagr": mb["cagr"], "c0l_mdd": mb["mdd"],
                            "d_cagr_vs_c0l": round(ma["cagr"] - mb["cagr"], 2)}
    out["R2_duration"] = r2

    # R3 노출 맞춤 제거
    nm = q.simulate(d, q.weights_reversal(d, 12, match=False, lev=True))
    out["R3_nomatch"] = {"cagr": q.metrics(nm, q.LO, q.HI)["cagr"], "mdd": q.metrics(nm, q.LO, q.HI)["mdd"],
                         "d_cagr_vs_c0l": round(q.metrics(nm, q.LO, q.HI)["cagr"] - base_c, 2)}

    # R4 f 극단 구간의 다음 달 성과
    fwd = (d["r_stock"] - d["r_bond"]).shift(-1)
    r4 = {}
    for k in q.KS:
        pct = q.pct_rank((d["sp_price"] / d["sp_price"].shift(k) - 1.0).dropna()).loc[q.LO:q.HI]
        y = fwd.loc[q.LO:q.HI]
        hi = y.where(pct >= 0.75).dropna()
        lo = y.where(pct < 0.25).dropna()
        r4[f"f{k}"] = {"mean_next_spread_top_quartile": round(float(hi.mean()) * 100, 3),
                       "mean_next_spread_bottom_quartile": round(float(lo.mean()) * 100, 3),
                       "n_top": int(len(hi)), "n_bottom": int(len(lo))}
    out["R4_extremes"] = r4

    # R5 회전 (diag 재사용)
    out["R5_diag"] = {"C0L_avg_w": round(float(trend.loc[q.LO:q.HI, "stock"].mean()), 3),
                      "RC12_avg_w": round(float(q.weights_reversal(d, 12, match=True, lev=True,
                                                                   c0l_stock=trend["stock"]).loc[q.LO:q.HI, "stock"].mean()), 3)}

    # R6 예측력 (run.py와 동일 정의)
    pred = {}
    for k in q.KS:
        p = q.pct_rank((d["sp_price"] / d["sp_price"].shift(k) - 1.0).dropna())
        pred[f"f{k}"] = q.ols_t(fwd.loc[q.LO:q.HI], p.loc[q.LO:q.HI])
    out["R6_predictive"] = pred

    # 누수 점검: 같은 달 승자를 그 달에 보유(완전예지). 하네스가 신호를 해당 월 수익에
    # 전달하는지 확인한다. 값이 비정상적으로 커야 정상이다.
    w_perfect = (d["r_stock"] > d["r_bond"]).astype(float)
    s_perfect = q.simulate(d, q._bonds_cash(w_perfect))
    out["leak_check_perfect_foresight"] = {
        "cagr": q.metrics(s_perfect, q.LO, q.HI)["cagr"],
        "mdd": q.metrics(s_perfect, q.LO, q.HI)["mdd"],
        "note": "완전예지. 33% 근처가 나와야 simulate()가 신호를 해당 월 수익에 전달한다"}

    print(json.dumps(out, ensure_ascii=False, indent=1, default=str))
    (HERE / "robust.json").write_text(json.dumps(out, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
