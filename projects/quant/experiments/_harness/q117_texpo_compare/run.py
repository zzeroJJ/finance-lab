#!/usr/bin/env python3
"""q117 — T 노출 1.0 판을 비용과 재조정 규약을 바꿔 현행 EQ3T와 비교한다.

사전등록: projects/quant/prereg.md §q117_texpo_compare [사후 기록].
두 재조정 규약을 모두 잰다.
  daily : (C0 + G + T')/3 일별 등가중 (q064 규약).
  mreb  : 월 1회 목표 1/3로 되돌리고 월중 드리프트 허용.
비용 0bp·5bp 두 판, 배율 L*는 각 기준선 MDD에 맞춘 0.02 격자. 조달 T-bill + 2.0%/yr.
"""
from __future__ import annotations

import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
LO, HI = "2004-01-02", "2026-11-30"
H1 = ("2004-01-02", "2015-06-30")
H2 = ("2015-07-01", "2026-11-30")
LEV_BASE, VCAP, VTGT = 2.086, 3.0, 0.08
LGRID = np.round(np.arange(1.20, 2.3001, 0.02), 4)
THR, ALPHA, NBOOT, BLOCK, SEED = 0.50, 0.10, 2000, 12, 20261208

os.environ["C0_END"] = HI
os.environ["C0_LIVE_TAIL"] = "1"
os.environ["C0_EXE_LAG"] = "0"
os.environ["OMP_NUM_THREADS"] = "1"

sys.path.insert(0, str(REPO / "projects/quant/code"))
import c0_lib as A  # noqa: E402
import sleeves as S  # noqa: E402


def load(p: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


Q64 = load(REPO / "projects/quant/experiments/q064_risk_matched/run.py", "q64")
Q94 = load(REPO / "projects/quant/experiments/_harness/q094_q103/run.py", "q94")
Q54 = load(REPO / "projects/quant/experiments/q054_daily_brake/run.py", "q54")
Q51 = load(REPO / "projects/quant/experiments/q051_turnover_cost/run.py", "q51")


def mix_of(cols: dict, conv: str, idx: pd.DatetimeIndex, tb: pd.Series, bp: float) -> np.ndarray:
    w = {c: 1.0 / len(cols) for c in cols}
    if conv == "daily":
        M = np.column_stack([v.to_numpy(float) for v in cols.values()]).mean(axis=1)
        if bp:
            M = M - bp / 1e4 * 0.0
        return M
    s = Q94.mix_returns(pd.DataFrame(cols), w, idx, tb, bp)
    return s.to_numpy(float)


def main() -> int:
    A.COST_BPS = 0.0
    tb_m = S.tb_month()
    D = Q54.daily_assets(tb_m)
    idx = pd.DatetimeIndex(D["tb"].index)
    tb = D["tb"].reindex(idx).fillna(0.0)
    C0 = D["C0"].reindex(idx).ffill().fillna(0.0)
    G = D["G"].reindex(idx).ffill().fillna(0.0)
    T = D["T"].reindex(idx).ffill().fillna(0.0)
    tex = T - tb

    per = pd.PeriodIndex(idx, freq="M")
    W, _, _ = Q51.tsmom_weights(tb_m)
    gross = W.sum(axis=1)
    gross.index = pd.PeriodIndex(gross.index, freq="M")
    tex_m = tex.groupby(per).apply(lambda x: (1.0 + x).prod() - 1.0)

    sel = (idx >= LO) & (idx <= HI)
    I = idx[sel]
    Tb = tb[sel].to_numpy(float)
    C0s, Gs, Ts, tbs = C0[sel], G[sel], T[sel], tb[sel]

    def k_series(s_m: pd.Series) -> np.ndarray:
        s = s_m.copy()
        s.index = pd.PeriodIndex(s.index, freq="M")
        return s.reindex(per).ffill().fillna(1.0).to_numpy(float)

    g36 = gross.rolling(36, min_periods=24).mean()
    v36 = tex_m.rolling(36, min_periods=24).std() * np.sqrt(12.0)
    specs = {
        "k2": np.full(len(idx), 2.0),
        "kdyn": k_series((1.0 / g36).clip(upper=VCAP)),
        "kvol8": k_series((VTGT / v36).clip(upper=VCAP)),
    }

    out = {"window": [str(I[0].date()), str(I[-1].date())], "days": int(len(I)),
           "thr": THR, "alpha": ALPHA, "lev_base": LEV_BASE, "cells": {}, "ref": {},
           "fixed_lev": {}}

    for conv in ("daily", "mreb"):
        for bp in (0.0, 5.0):
            tag = "%s_bp%g" % (conv, bp)
            mb = mix_of({"C0": C0s, "G": Gs, "T": Ts}, conv, I, tbs, bp)
            r_base = Q64.lever(mb, Tb, LEV_BASE)
            m_base = Q64.metrics(r_base)
            out["ref"][tag] = {"cagr": round(m_base[0], 2), "mdd": round(m_base[1], 2)}
            for nm, kd in specs.items():
                tp = tb.to_numpy(float) + kd * tex.to_numpy(float)
                tp = pd.Series(tp, index=idx)[sel]
                mx = mix_of({"C0": C0s, "G": Gs, "TP": tp}, conv, I, tbs, bp)
                best = None
                for L in LGRID:
                    r = Q64.lever(mx, Tb, float(L))
                    mv = Q64.metrics(r)
                    gap = abs(mv[1] - m_base[1])
                    if best is None or gap < best[0] - 1e-12:
                        best = (gap, float(L), mv, r)
                _, L, mv, r = best
                i1 = (I >= H1[0]) & (I <= H1[1])
                i2 = (I >= H2[0]) & (I <= H2[1])
                f = mv[0] - m_base[0]
                f1 = Q64.metrics(r[i1])[0] - Q64.metrics(r_base[i1])[0]
                f2 = Q64.metrics(r[i2])[0] - Q64.metrics(r_base[i2])[0]
                out["cells"]["%s_%s" % (nm, tag)] = {
                    "L_star": round(L, 2), "cagr": round(mv[0], 2), "mdd": round(mv[1], 2),
                    "f": round(f, 2),
                    "p": round(Q64.boot_f(r, r_base, I), 3),
                    "h1": round(f1, 2), "h2": round(f2, 2)}
                mf = Q64.metrics(Q64.lever(mx, Tb, LEV_BASE))
                out["fixed_lev"]["%s_%s" % (nm, tag)] = {
                    "cagr": round(mf[0], 2), "mdd": round(mf[1], 2),
                    "f": round(mf[0] - m_base[0], 2)}

    bd = pd.read_csv(REPO / "projects/quant/knowledge/board/equity_daily.csv",
                     parse_dates=["date"]).set_index("date").reindex(I).ffill()
    out["board"] = {}
    for c in ("B0", "B1", "C0", "EQ3T", "LB1"):
        e = bd[c].to_numpy(float)
        yrs = len(e) / 252.0
        cg = ((e[-1] / e[0]) ** (1.0 / yrs) - 1.0) * 100
        dd = (e / np.maximum.accumulate(e) - 1.0).min() * 100
        out["board"][c] = {"cagr": round(cg, 2), "mdd": round(dd, 2)}

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2),
                                      encoding="utf-8")
    print("창", out["window"][0], "~", out["window"][1], out["days"], "행")
    for tag, v in out["ref"].items():
        print("기준 %-11s CAGR %6.2f  MDD %7.2f" % (tag, v["cagr"], v["mdd"]))
    print("%-18s %5s %6s %7s %6s %5s %6s %6s" %
          ("칸", "L*", "CAGR", "MDD", "f", "p", "앞", "뒤"))
    for k, v in out["cells"].items():
        print("%-18s %5.2f %6.2f %7.2f %+6.2f %5.3f %+6.2f %+6.2f" %
              (k, v["L_star"], v["cagr"], v["mdd"], v["f"], v["p"], v["h1"], v["h2"]))
    print("고정 2.086:", out["fixed_lev"])
    print("보드:", out["board"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
