#!/usr/bin/env python3
"""q114 — q099 배율 사다리. 배율을 낮추면 Calmar가 오르는가.

사전등록: projects/quant/prereg.md §q114_lev_ladder.
q099 = LB1 0.5 + 풋매도 0.5. 그 혼합 수익에 L을 곱하고 조달 0.4%p를 뺀다.
L = 0.50 ~ 2.00, 0.25 간격 7칸. 창 2004-01-02~2026-11-30, 5bp.
측정이라 등급을 올리지 않는다.
"""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[4]
HARNESS = REPO / "projects/quant/experiments/_harness/q094_q103/run.py"
spec = importlib.util.spec_from_file_location("q94", HARNESS)
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)

LG = [0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00]
LO, HI = m.LO, m.HI


def main() -> int:
    m.A.COST_BPS = m.BP
    cal = pd.DatetimeIndex(m.A.CAL)
    cal = cal[(cal >= LO) & (cal <= HI)]
    books, tb = m.build_books(cal)
    base = books["C0"]
    mb = m.monthly(base)
    mc0 = m.met(base.to_numpy(float))
    rm = m.mix_returns(books, {"LB1": 0.5, "PUTS": 0.5}, cal, tb, m.BP)

    i1 = (cal >= m.H1[0]) & (cal <= m.H1[1])
    i2 = (cal >= m.H2[0]) & (cal <= m.H2[1])

    out = {"window": [str(cal[0].date()), str(cal[-1].date())], "days": int(len(cal)),
           "cost_bps": m.BP, "fin": m.FIN, "seed": m.SEED, "lgrid": LG,
           "base": {"cagr": round(mc0[0], 2), "mdd": round(mc0[1], 2), "calmar": round(mc0[2], 3)},
           "ladder": {}}

    print("기준 C0  CAGR %.2f  MDD %.2f  Calmar %.3f" % mc0)
    print("%5s %7s %7s %7s %6s %5s %6s %6s" % ("L", "CAGR", "MDD", "Calmar", "f", "p", "앞", "뒤"))
    for L in LG:
        rl = m.lever(rm, tb, L)
        mm = m.met(rl.to_numpy(float))
        p = m.boot_p_cagr(m.monthly(rl), mb, m.BLOCK, m.NBOOT, m.SEED)
        f1 = m.met(rl[i1].to_numpy(float))[0] - m.met(base[i1].to_numpy(float))[0]
        f2 = m.met(rl[i2].to_numpy(float))[0] - m.met(base[i2].to_numpy(float))[0]
        f = mm[0] - mc0[0]
        out["ladder"][str(L)] = {"cagr": round(mm[0], 2), "mdd": round(mm[1], 2),
                                 "calmar": round(mm[2], 3), "f": round(f, 2),
                                 "p": round(p, 3), "h1": round(f1, 2), "h2": round(f2, 2)}
        print("%5.2f %7.2f %7.2f %7.3f %6.2f %5.3f %6.2f %6.2f"
              % (L, mm[0], mm[1], mm[2], f, p, f1, f2))

    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
