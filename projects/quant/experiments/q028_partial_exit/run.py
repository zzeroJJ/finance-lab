"""q028 — 부분 청산: 추세 이탈 때 전량이 아니라 단계적으로 줄인다.

사전등록: projects/quant/prereg.md §q028_partial_exit.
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
JUDGE = "S_P50_K2"
CELLS = {
    "S_P50_K2": (0.50, 2),
    "S_P50_K3": (0.50, 3),
    "S_P75_K2": (0.75, 2),
    "S_P25_K2": (0.25, 2),
}


def run_lengths(sig: pd.Series) -> pd.Series:
    """sig가 0인 연속 개월 수(1부터). sig가 1이면 0."""
    out = []
    n = 0
    for v in sig.to_numpy(float):
        if v != v:          # NaN
            out.append(np.nan)
            n = 0
            continue
        n = n + 1 if v == 0 else 0
        out.append(n)
    return pd.Series(out, index=sig.index)


import numpy as np  # noqa: E402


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

    # 왕복 진단: 후보와 C0의 청산·재진입 전환 횟수
    trans = {}
    for name in list(CELLS) + ["C0"]:
        s = s0 if name == "C0" else q.weights_by_stock(build(name)[2])["stock"]
        s = s.loc[LO:HI].fillna(0.0)
        chg = s.diff().abs().gt(1e-9)
        on = s.gt(1e-9)
        trans[name] = {
            "off_to_on": int((on & ~on.shift(1).fillna(on.iloc[0])).sum()),
            "on_to_off": int((~on & on.shift(1).fillna(on.iloc[0])).sum()),
            "months_changed": int(chg.sum()),
        }
    out["transitions"] = trans
    qm.dump(HERE / "result.json", out)
    qm.summary(out)
    print("transitions", trans)


if __name__ == "__main__":
    main()
