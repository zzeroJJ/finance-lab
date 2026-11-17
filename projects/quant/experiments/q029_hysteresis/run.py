"""q029 — 히스테리시스: 청산·재진입 문턱을 분리해 SMA12 왕복을 줄인다.

사전등록: projects/quant/prereg.md §q029_hysteresis.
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
JUDGE = "H_S022"
# (h_in, h_out): f > h_in 이면 주식 1, f < -h_out 이면 0, 사이는 직전 상태 유지
CELLS = {
    "H_S022": (0.02, 0.02),
    "H_S010": (0.01, 0.01),
    "H_A010_030": (0.01, 0.03),
    "H_A030_010": (0.03, 0.01),
}


def state_machine(f: pd.Series, h_in: float, h_out: float) -> pd.Series:
    """f가 문턱을 넘을 때만 상태를 바꾼다. 첫 유효값에서 f>0이면 1."""
    vals = f.to_numpy(float)
    out = np.full(len(vals), np.nan)
    state = np.nan
    for i, v in enumerate(vals):
        if v != v:
            out[i] = np.nan
            continue
        if state != state:
            state = 1.0 if v > 0 else 0.0
        elif v > h_in:
            state = 1.0
        elif v < -h_out:
            state = 0.0
        out[i] = state
    return pd.Series(out, index=f.index)


def main() -> None:
    d = q.load_monthly(MONTH)
    rf = d["rf"].fillna(0.0)
    s0 = q.c0_stock(d)
    r_c0 = q.simulate(q.weights_by_stock(s0), d)
    bk, _ = q.books(d, rf, LO, HI)

    sma = d["sp_price"].rolling(12, min_periods=12).mean()
    f_raw = (d["sp_price"] / sma - 1.0).where(sma.notna())
    f_dec = f_raw.shift(1)   # 결정은 t월, 적용은 t+1월

    def build(name):
        h_in, h_out = CELLS[name]
        m = state_machine(f_dec, h_in, h_out)
        return q.weights_by_stock(m), f_dec, m

    out = {
        "id": "q029_hysteresis",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "books": bk,
        "validation": {
            "note": ("위치는 0/1 상태 기계다. 상태는 연속 f가 ±문턱을 넘을 때만 바뀐다. "
                     "인용할 때 이 라벨 성질을 밝힌다."),
            "f_sd": round(float(f_dec.loc[LO:HI].std(ddof=1)), 4),
            "share_inside_band": round(float(f_dec.loc[LO:HI].abs().lt(0.02).mean()), 3),
        },
    }
    out.update(qm.run_cells(exp_id="q029_hysteresis", d=d, rf=rf, r_c0=r_c0, s_c0=s0,
                            cells=CELLS, build=build, baseline="c0l", lo=LO, hi=HI,
                            splits=(SPLIT_A, SPLIT_B), subs=SUBS, threshold=THRESHOLD,
                            judge_name=JUDGE))

    # bool Series의 shift는 object가 되고 ~가 정수 비트연산으로 바뀐다. float로 센다.
    trans = {}
    for name in ["C0"] + list(CELLS):
        s = (s0 if name == "C0" else build(name)[2]).loc[LO:HI].fillna(0.0)
        on = (s.to_numpy(float) > 1e-9).astype(float)
        on = pd.Series(on, index=s.index)
        prev = on.shift(1)
        trans[name] = {
            "exit": int(((on == 0.0) & (prev == 1.0)).sum()),
            "reenter": int(((on == 1.0) & (prev == 0.0)).sum()),
        }
    out["transitions"] = trans
    qm.dump(HERE / "result.json", out)
    qm.summary(out)
    print("transitions", trans)


if __name__ == "__main__":
    main()
