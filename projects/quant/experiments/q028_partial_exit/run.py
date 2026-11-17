"""q028 — 부분 청산: 추세 이탈 때 전량이 아니라 단계적으로 줄인다.

사전등록: projects/quant/prereg.md §q028_partial_exit.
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
JUDGE = "S_P50_K2"
CELLS = {
    "S_P50_K2": (0.50, 2),
    "S_P50_K3": (0.50, 3),
    "S_P75_K2": (0.75, 2),
    "S_P25_K2": (0.25, 2),
}


def run_lengths(flag: pd.Series) -> pd.Series:
    """flag(=SMA 아래)가 1인 연속 개월 수(1부터). flag가 0이면 0."""
    out = []
    n = 0
    for v in flag.to_numpy(float):
        if v != v:          # NaN
            out.append(np.nan)
            n = 0
            continue
        n = n + 1 if v == 1 else 0
        out.append(n)
    return pd.Series(out, index=flag.index)


def main() -> None:
    d = q.load_monthly(MONTH)
    rf = d["rf"].fillna(0.0)
    s0 = q.c0_stock(d)
    r_c0 = q.simulate(q.weights_by_stock(s0), d)
    bk, _ = q.books(d, rf, LO, HI)

    sma = d["sp_price"].rolling(12, min_periods=12).mean()
    off = (d["sp_price"] <= sma).astype(float).where(sma.notna())
    n_run = run_lengths(off)
    # 결정은 t월 말, 적용은 t+1월
    n_dec = n_run.shift(1)

    def build(name):
        p, k = CELLS[name]
        f = (n_dec.clip(upper=k) / k)
        m = (1.0 - p * f).where(f.notna())
        return q.weights_by_stock(m), f, m

    out = {
        "id": "q028_partial_exit",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "books": bk,
    }
    out.update(qm.run_cells(exp_id="q028_partial_exit", d=d, rf=rf, r_c0=r_c0, s_c0=s0,
                            cells=CELLS, build=build, baseline="c0l", lo=LO, hi=HI,
                            splits=(SPLIT_A, SPLIT_B), subs=SUBS, threshold=THRESHOLD,
                            judge_name=JUDGE))

    # 왕복 진단: 추세 상태(0=주식, 1=SMA 아래)의 전환 횟수와 보유 개월 분포.
    # 부분 청산은 주식 비중이 0이 되지 않으므로 포지션 0/1로 세면 안 된다.
    on_state = (1.0 - off.fillna(1.0)).shift(1).loc[LO:HI]
    trans = {"trend_state": {}}
    for name in ["C0"] + list(CELLS):
        prev = on_state.shift(1)
        trans["trend_state"][name] = {
            "exit": int(((on_state == 0) & (prev == 1)).sum()),
            "reenter": int(((on_state == 1) & (prev == 0)).sum()),
        }
    trans["months_below_sma"] = int((on_state == 0).sum())
    levels = {}
    for name in CELLS:
        s = build(name)[2].loc[LO:HI]
        levels[name] = {f"{lvl:.2f}": round(float((s - lvl).abs().lt(1e-9).mean()), 3)
                        for lvl in [0.0, 0.25, 0.375, 0.5, 0.625, 0.75, 1.0]}
    trans["share_at_level"] = levels
    out["transitions"] = trans
    qm.dump(HERE / "result.json", out)
    qm.summary(out)
    print("transitions", trans)


if __name__ == "__main__":
    main()
