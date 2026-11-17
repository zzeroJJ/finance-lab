"""q024 — EY 1.5배 규칙을 연속으로: 싼 구간에서만 레버리지를 키운다.

사전등록: projects/quant/prereg.md §q024_ey_leverage.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
import qcore as q  # noqa: E402
import qmonth as qm  # noqa: E402

MONTH = HERE.parent / "q022_term_spread_product" / "data_monthly.csv"
LO, HI = "1926-07-31", "2026-09-30"
SPLIT_A = ("1926-07-31", "1976-08-31")
SPLIT_B = ("1976-09-30", "2026-09-30")
SUBS = (("1926-07-31", "1950-12-31"), ("1951-01-31", "1999-12-31"),
        ("2000-01-31", "2026-09-30"))
THRESHOLD = 0.030
JUDGE = "L050_EXP"
CELLS = {
    "L050_EXP": (0.50, "exp", 0),
    "L050_R120": (0.50, "roll", 120),
    "L025_EXP": (0.25, "exp", 0),
    "L025_R120": (0.25, "roll", 120),
}


def main() -> None:
    d = q.load_monthly(MONTH)
    rf = d["rf"].fillna(0.0)
    s0 = q.c0_stock(d)
    w0 = q.weights_by_stock(s0)
    r_c0 = q.simulate(w0, d)
    bk, _ = q.books(d, rf, LO, HI)

    sma = d["sp_price"].rolling(12, min_periods=12).mean()
    base = (d["sp_price"] > sma).astype(float).where(sma.notna()).shift(1)
    ey = 100.0 / d["cape"]
    raw = ey - d["gs10"]

    def build(name):
        lam, kind, win = CELLS[name]
        f = q.zscore_of(raw, kind, win)
        factor = (1.0 + lam * f.shift(1)).clip(lower=1.0, upper=1.5).fillna(1.0)
        m = (base * factor).fillna(0.0)
        return q.weights_by_stock(m), f, m

    out = {
        "id": "q024_ey_leverage",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "books": bk,
        "validation": {
            "c0_full": q.metrics(r_c0, rf, "1926-07-31", "2026-09-30"),
            "target": {"cagr": 13.62, "mdd": -58.13, "sharpe": 0.655, "months": 1203},
            "note": "q020 result.json books.C0와 대조. 재현되면 하네스 정합.",
        },
    }
    out.update(qm.run_cells(exp_id="q024_ey_leverage", d=d, rf=rf, r_c0=r_c0, s_c0=s0,
                            cells=CELLS, build=build, baseline="c0l", lo=LO, hi=HI,
                            splits=(SPLIT_A, SPLIT_B), subs=SUBS, threshold=THRESHOLD,
                            judge_name=JUDGE))
    # 진단: λ와 문턱을 넓게 훑어 방향만 본다(판정 아님)
    diag = {}
    for lam in (0.15, 0.25, 0.50, 1.00):
        f = q.zscore_of(raw, "exp", 0)
        factor = (1.0 + lam * f.shift(1)).clip(lower=1.0, upper=1.5).fillna(1.0)
        m = (base * factor).fillna(0.0)
        w = q.weights_by_stock(m)
        r_v = q.simulate(w, d)
        r_b, _ = q.c0l_series(r_c0, d, s0, m, LO, HI)
        diag[str(lam)] = {
            "d_sharpe": round(q.metrics(r_v, rf, LO, HI)["sharpe"]
                              - q.metrics(r_b, rf, LO, HI)["sharpe"], 3),
            "d_cagr": round(q.metrics(r_v, rf, LO, HI)["cagr"]
                            - q.metrics(r_b, rf, LO, HI)["cagr"], 2),
            "mean_stock": round(float(m.loc[LO:HI].mean()), 3),
        }
    out["diag_lambda"] = diag
    out["compare_c0_as_is"] = {
        "note": "C0 원래 규칙(0·1·1.5)이 후보보다 나은지도 같이 본다(판정 아님).",
        "C0": q.metrics(r_c0, rf, LO, HI),
        "sharpe_sma_only": q.metrics(q.simulate(
            q.weights_by_stock((d["sp_price"] > d["sp_price"].rolling(12, min_periods=12).mean())
                               .astype(float).where(d["sp_price"].rolling(12, min_periods=12).mean()
                                                    .notna()).shift(1).fillna(0.0)), d), rf, LO, HI),
    }
    qm.dump(HERE / "result.json", out)
    qm.summary(out)
    print("diag", out["diag_lambda"])


if __name__ == "__main__":
    main()
