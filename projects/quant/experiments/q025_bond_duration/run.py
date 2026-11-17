"""q025 — 채권 슬리브의 듀레이션: 금리차가 크면 10년, 작으면 3개월.

사전등록: projects/quant/prereg.md §q025_bond_duration.
실행: /home/rakazo/venv/bin/python run.py

주식 슬리브는 C0 그대로 두고 비주식 슬리브의 만기만 바꾼다. 그래서 기준선은 노출 맞춤이 아니라
C0 자체다(주식 규칙이 같으므로 차이는 채권 쪽에서만 생긴다).
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "lib"))
import qcore as q  # noqa: E402

MONTH = HERE.parent / "q022_term_spread_product" / "data_monthly.csv"
LO, HI = "1934-01-31", "2026-09-30"
SPLIT_A = ("1934-01-31", "1980-05-31")
SPLIT_B = ("1980-06-30", "2026-09-30")
SUBS = (("1934-01-31", "1969-12-31"), ("1970-01-31", "1999-12-31"),
        ("2000-01-31", "2026-09-30"))
THRESHOLD = 0.030
JUDGE = "B_L10_EXP"
CELLS = {"B_L10_EXP": (1.0, "exp", 0), "B_L10_R120": (1.0, "roll", 120),
         "B_L20_EXP": (2.0, "exp", 0), "B_L20_R120": (2.0, "roll", 120)}
EPISODES = (("1937-02~1938-06", ("1937-02-28", "1938-06-30")),
            ("1973-01~1974-09", ("1973-01-31", "1974-09-30")),
            ("1980-01~1981-09", ("1980-01-31", "1981-09-30")),
            ("2007-10~2009-02", ("2007-10-31", "2009-02-28")),
            ("2021-07~2023-10", ("2021-07-31", "2023-10-31")))


def simulate_sleeves(s: pd.Series, long_share: pd.Series, d: pd.DataFrame) -> pd.Series:
    bond_total = (1.0 - s).clip(lower=0.0)
    lev = (1.0 - s).clip(upper=0.0)
    w_long = bond_total * long_share
    w_short = bond_total * (1.0 - long_share)
    rf = d["rf"].fillna(0.0)
    r = (s * d["r_stock"] + w_long * d["r_bond"] + w_short * rf
         + lev * d["fund"])
    comp = pd.DataFrame({"stock": s, "long": w_long, "short": w_short, "lev": lev}).fillna(0.0)
    cost = q.cost_series(comp, q.COST_BPS).fillna(0.0)
    return r - cost


def main() -> None:
    d = q.load_monthly(MONTH)
    rf = d["rf"].fillna(0.0)
    s0 = q.c0_stock(d)
    r_c0 = q.simulate(q.weights_by_stock(s0), d)
    bk, _ = q.books(d, rf, LO, HI)

    raw = d["gs10"] - d["tb3ms"]

    out: dict = {
        "id": "q025_bond_duration",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "books": bk, "judge_cell": JUDGE, "cells": {},
        "validation": {
            "note": "주식 슬리브 동일. 기준선 C0. 금리차는 Shiller GS10 − FRED TB3MS.",
            "c0_full": q.metrics(r_c0, rf, "1926-07-31", "2026-09-30"),
            "target": {"cagr": 13.62, "mdd": -58.13, "sharpe": 0.655, "months": 1203},
        },
    }
    mc = q.metrics(r_c0, rf, LO, HI)

    for name, (lam, kind, win) in CELLS.items():
        f = q.zscore_of(raw, kind, win)
        long_share = (1.0 + lam * f.shift(1)).clip(lower=0.0, upper=1.0)
        long_share = long_share.where(f.shift(1).notna(), 1.0)
        r_v = simulate_sleeves(s0, long_share, d)
        mv = q.metrics(r_v, rf, LO, HI)
        a, b = r_v.loc[LO:HI], r_c0.loc[LO:HI]
        stats = q.mbb_pair(a, rf.loc[a.index], b, rf.loc[b.index])
        row = dict(mv)
        row.update({
            "base_cagr": mc["cagr"], "base_mdd": mc["mdd"], "base_sharpe": mc["sharpe"],
            "d_cagr": round(mv["cagr"] - mc["cagr"], 2),
            "d_mdd": round(mv["mdd"] - mc["mdd"], 2),
            "d_sharpe": round(mv["sharpe"] - mc["sharpe"], 3),
            "p_cagr_le0": stats["p_cagr_le0"], "p_sharpe_le0": stats["p_sharpe_le0"],
            "boot": stats,
            "half_a_d_sharpe": round(q.metrics(r_v, rf, *SPLIT_A)["sharpe"]
                                     - q.metrics(r_c0, rf, *SPLIT_A)["sharpe"], 3),
            "half_b_d_sharpe": round(q.metrics(r_v, rf, *SPLIT_B)["sharpe"]
                                     - q.metrics(r_c0, rf, *SPLIT_B)["sharpe"], 3),
            "mean_long_share": round(float(long_share.loc[LO:HI].mean()), 3),
            "flip_share": round(float((long_share.loc[LO:HI] < 0.5).mean()), 3),
        })
        row["judge"] = q.judge_cell(row, THRESHOLD)
        out["cells"][name] = row
        if name == JUDGE:
            out["judge"] = row["judge"]
            out["judge_stats"] = stats
            out["selftest"] = q.self_test(a, rf.loc[a.index], b, rf.loc[b.index], THRESHOLD)
            out["subs"] = {f"{s[0][:4]}-{s[1][:4]}": round(
                q.metrics(r_v, rf, *s)["sharpe"] - q.metrics(r_c0, rf, *s)["sharpe"], 3)
                for s in SUBS}
            out["episodes"] = {lab: q.episode(r_v, r_c0, s0, s0, *ep) for lab, ep in EPISODES}

    j = out["cells"][JUDGE]
    out["verdict"] = "통과" if all(j["judge"].values()) else "미입증"
    out["checks_passed"] = f"{sum(j['judge'].values())}/{len(j['judge'])}"

    diag = {}
    for lam in (0.5, 1.0, 2.0, 4.0, -1.0):
        f = q.zscore_of(raw, "exp", 0)
        ls_ = (1.0 + lam * f.shift(1)).clip(lower=0.0, upper=1.0).where(f.shift(1).notna(), 1.0)
        r_v = simulate_sleeves(s0, ls_, d)
        diag[str(lam)] = {
            "d_sharpe": round(q.metrics(r_v, rf, LO, HI)["sharpe"] - mc["sharpe"], 3),
            "d_cagr": round(q.metrics(r_v, rf, LO, HI)["cagr"] - mc["cagr"], 2),
            "mean_long_share": round(float(ls_.loc[LO:HI].mean()), 3),
        }
    out["diag_lambda"] = diag
    out["sleeve_only"] = {
        "note": "주식 0, 채권 슬리브만 10년 보유했을 때의 성과(맥락용, 판정 아님).",
        "ten_year_buy_hold": q.metrics(d["r_bond"], rf, LO, HI),
        "three_month": q.metrics(rf, rf, LO, HI),
    }
    (HERE / "result.json").write_text(json_dump(out))
    print(json_str(out))
    print("diag", diag)


def json_dump(o):
    import json
    return json.dumps(o, indent=2, ensure_ascii=False) + "\n"


def json_str(o):
    import json
    return json.dumps({k: o[k] for k in ("books", "verdict", "checks_passed")},
                      indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
