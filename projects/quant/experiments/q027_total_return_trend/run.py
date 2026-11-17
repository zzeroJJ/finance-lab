"""q027 — 총수익 기준 신호: 배당을 넣은 지수에 SMA12를 건다.

사전등록: projects/quant/prereg.md §q027_total_return_trend.
실행: /home/rakazo/venv/bin/python run.py
"""
from __future__ import annotations

import sys
from pathlib import Path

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
JUDGE = "T_L20_EXP"
CELLS = {
    "T_L20_EXP": (2.0, "exp", 0),
    "T_L20_R120": (2.0, "roll", 120),
    "T_L40_EXP": (4.0, "exp", 0),
    "T_L40_R120": (4.0, "roll", 120),
}


def main() -> None:
    d = q.load_monthly(MONTH)
    rf = d["rf"].fillna(0.0)
    s0 = q.c0_stock(d)
    r_c0 = q.simulate(q.weights_by_stock(s0), d)
    bk, _ = q.books(d, rf, LO, HI)

    tr = (1.0 + d["r_stock"].fillna(0.0)).cumprod()
    tr = tr.where(d["r_stock"].notna())
    sma = tr.rolling(12, min_periods=12).mean()
    raw = tr / sma - 1.0

    def build(name):
        lam, kind, win = CELLS[name]
        f = q.zscore_of(raw, kind, win)
        m = (1.0 + lam * f.shift(1)).clip(lower=0.0, upper=1.0)
        m = m.where(f.shift(1).notna(), 0.0)
        return q.weights_by_stock(m), f, m

    out = {
        "id": "q027_total_return_trend",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "books": bk,
        "validation": {
            "note": ("총수익지수는 r_stock을 누적해 만든다. 신호는 t월 말까지의 값만 쓰고 "
                     "적용은 t+1월이라 누수 없음."),
            "raw_sd": round(float(raw.std(ddof=1)), 4),
            "corr_with_price_gap": round(float((raw).corr(
                d["sp_price"] / d["sp_price"].rolling(12, min_periods=12).mean() - 1.0)), 4),
        },
    }
    out.update(qm.run_cells(exp_id="q027_total_return_trend", d=d, rf=rf, r_c0=r_c0, s_c0=s0,
                            cells=CELLS, build=build, baseline="c0l", lo=LO, hi=HI,
                            splits=(SPLIT_A, SPLIT_B), subs=SUBS, threshold=THRESHOLD,
                            judge_name=JUDGE))
    diag = {}
    for lam in (1.0, 2.0, 4.0, 8.0):
        f = q.zscore_of(raw, "exp", 0)
        m = (1.0 + lam * f.shift(1)).clip(lower=0.0, upper=1.0).where(f.shift(1).notna(), 0.0)
        r_v = q.simulate(q.weights_by_stock(m), d)
        r_b, _ = q.c0l_series(r_c0, d, s0, m, LO, HI)
        diag[str(lam)] = {
            "d_sharpe": round(q.metrics(r_v, rf, LO, HI)["sharpe"]
                              - q.metrics(r_b, rf, LO, HI)["sharpe"], 3),
            "d_cagr": round(q.metrics(r_v, rf, LO, HI)["cagr"]
                            - q.metrics(r_b, rf, LO, HI)["cagr"], 2),
            "mean_stock": round(float(m.loc[LO:HI].mean()), 3),
        }
    out["diag_lambda"] = diag
    qm.dump(HERE / "result.json", out)
    qm.summary(out)
    print("diag", diag)


if __name__ == "__main__":
    main()
