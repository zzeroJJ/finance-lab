"""q023 — 판정 시점을 일별로: 월말 SMA 판정 대신 장중 이탈 시 그날 종가로 나간다.

사전등록: projects/quant/prereg.md §q023_daily_timing.
실행: /home/rakazo/venv/bin/python run.py

구성
- f_d = close_d / SMA252_d − 1 (일별, 연속).
- 후보: t월 초 보유 여부는 t-1월 말 C0 규칙(12개월 SMA·EY)으로 정해진다. 월중에 f_d가 문턱 아래로
  내려가면 그날 종가로 주식 슬리브를 현금화하고, 재진입은 다음 월말 판정에서만 한다.
- 기준선: 같은 C0를 월말에만 판정(현행).
- 월 수익 복원: 월별 총수익 r_stock을 일별 가격수익 + 배당 accrual로 분해해 장중 경로를 만든다.
  검증으로 문턱을 아주 낮춰(이탈 없음) 월별 C0와 같은지 확인한다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE.parents[1] / "lib"))
import qcore as q  # noqa: E402

RAW = REPO / "data" / "raw" / "sp500_yahoo_1d.csv"
MONTH = HERE.parent / "q022_term_spread_product" / "data_monthly.csv"

LO, HI = "1971-01-31", "2026-09-30"
SPLIT_A = ("1971-01-31", "1998-11-30")
SPLIT_B = ("1998-12-31", "2026-09-30")
SUBS = (("1971-01-31", "1989-12-31"), ("1990-01-31", "2009-12-31"),
        ("2010-01-31", "2026-09-30"))
THRESHOLD = 0.030
JUDGE = "EXIT_0"
CELLS = [("EXIT_0", 0.0), ("EXIT_N2", -0.02)]
SMA_DAYS = 252


def load_daily() -> pd.Series:
    s = pd.read_csv(RAW, usecols=["date", "close"], parse_dates=["date"])
    s = s.dropna().sort_values("date").set_index("date")["close"].astype(float)
    return s[~s.index.duplicated(keep="last")]


def build_paths(dm: pd.Series, d: pd.DataFrame) -> tuple[dict, pd.Series]:
    """월별 일별 경로(가격수익)와 월별 배당 accrual."""
    sma = dm.rolling(SMA_DAYS, min_periods=SMA_DAYS).mean()
    f = dm / sma - 1.0
    month_end = dm.resample("ME").last()
    pr = month_end.pct_change()
    pr.index = pr.index + pd.offsets.MonthEnd(0)
    div = (1.0 + d["r_stock"]) / (1.0 + pr) - 1.0
    div = div.reindex(d.index, method="nearest")

    paths: dict = {}
    for per, close in dm.groupby(dm.index.to_period("M")):
        ts = close.index
        prev = dm.loc[:ts[0]].iloc[:-1]
        if len(ts) == 0 or len(prev) == 0:
            continue
        rets = close.to_numpy() / np.r_[prev.iloc[-1], close.to_numpy()[:-1]] - 1.0
        paths[per] = {"ts": ts, "rets": pd.Series(rets, index=ts), "f": f.reindex(ts)}
    return paths, div


def month_return(per: pd.Period, path: dict, thr: float, rf_m: float,
                 div_m: float) -> tuple[float, int]:
    """월중 이탈을 반영한 주식 슬리브의 그 달 총수익과 이탈 횟수."""
    ts, rets, fv = path["ts"], path["rets"], path["f"]
    n = len(ts)
    acc = (1.0 + div_m) ** (1.0 / n) - 1.0 if np.isfinite(div_m) else 0.0
    tot = (1.0 + rets) * (1.0 + acc) - 1.0
    if thr <= -9.0:
        return float((1.0 + tot).prod() - 1.0), 0
    hit = np.where(fv.to_numpy(float) < thr)[0]
    if not len(hit):
        return float((1.0 + tot).prod() - 1.0), 0
    k = int(hit[0])
    held = float((1.0 + tot.iloc[:k + 1]).prod() - 1.0)
    rest = n - (k + 1)
    tail = float((1.0 + rf_m) ** (rest / n) - 1.0) if rest > 0 else 0.0
    return float((1.0 + held) * (1.0 + tail) - 1.0), 1


def main() -> None:
    d = q.load_monthly(MONTH)
    dm = load_daily()
    rf = d["rf"].fillna(0.0)
    paths, div = build_paths(dm, d)

    s0 = q.c0_stock(d)
    w0 = q.weights_by_stock(s0)
    r_c0 = q.simulate(w0, d)
    bk, _ = q.books(d, rf, LO, HI)

    cost0 = q.cost_series(w0, q.COST_BPS).fillna(0.0)

    def run(thr: float) -> tuple[pd.Series, int]:
        rs, exits = [], 0
        for ts in d.loc[LO:HI].index:
            per = pd.Period(ts, freq="M")
            w = w0.loc[ts]
            # 월별 회전 비용을 기준선과 똑같이 뺀다(복원 검증이 이를 어긋남 없이 맞추기 위해).
            base = float(w["bond"] * d.loc[ts, "r_bond"] + w["cash"] * rf.loc[ts]
                         - cost0.loc[ts])
            if per not in paths or w["stock"] <= 0:
                rs.append(float(w["stock"] * d.loc[ts, "r_stock"] + base))
                continue
            eff, ex = month_return(per, paths[per], thr, float(rf.loc[ts]),
                                   float(div.loc[ts]))
            exits += ex
            cost = ex * q.COST_BPS / 1e4 * float(w["stock"])
            rs.append(float(w["stock"] * eff + base - cost))
        return pd.Series(rs, index=d.loc[LO:HI].index), exits

    out: dict = {
        "id": "q023_daily_timing",
        "prereg": "TBD",
        "eval": {"main": [LO, HI], "half_a": list(SPLIT_A), "half_b": list(SPLIT_B),
                 "subs": [list(s) for s in SUBS]},
        "threshold_d_sharpe": THRESHOLD,
        "cost_bps_oneway": q.COST_BPS, "b1_cost_bps": q.B1_COST_BPS,
        "seed": q.SEED, "block_months": q.BLOCK, "boot_reps": q.BOOT,
        "sma_days": SMA_DAYS, "judge_cell": JUDGE,
        "books": bk, "cells": {}, "validation": {},
    }

    rec, _ = run(-9.9)
    out["validation"]["no_exit_reconstruction"] = {
        "corr_vs_monthly_c0": round(float(rec.corr(r_c0.loc[LO:HI])), 6),
        "max_abs_diff": round(float((rec - r_c0.loc[LO:HI]).abs().max()), 6),
        "note": ("일별 경로 복원이 월별 r_stock을 되살리는지 확인. 최대차가 0.0005 이하여야 한다. "
                 "차이가 나면 복원 방식이 틀린 것이라 판정을 신뢰하지 않는다."),
    }

    for name, thr in CELLS:
        r_v, exits = run(thr)
        mv = q.metrics(r_v, rf, LO, HI)
        mc = q.metrics(r_c0, rf, LO, HI)
        a, b = r_v.loc[LO:HI], r_c0.loc[LO:HI]
        stats = q.mbb_pair(a, rf.loc[a.index], b, rf.loc[b.index])
        row = dict(mv)
        row.update({
            "c0_cagr": mc["cagr"], "c0_mdd": mc["mdd"], "c0_sharpe": mc["sharpe"],
            "d_cagr": round(mv["cagr"] - mc["cagr"], 2),
            "d_mdd": round(mv["mdd"] - mc["mdd"], 2),
            "d_sharpe": round(mv["sharpe"] - mc["sharpe"], 3),
            "exits": int(exits),
            "p_cagr_le0": stats["p_cagr_le0"], "p_sharpe_le0": stats["p_sharpe_le0"],
            "boot": stats,
            "half_a_d_sharpe": round(q.metrics(r_v, rf, *SPLIT_A)["sharpe"]
                                     - q.metrics(r_c0, rf, *SPLIT_A)["sharpe"], 3),
            "half_b_d_sharpe": round(q.metrics(r_v, rf, *SPLIT_B)["sharpe"]
                                     - q.metrics(r_c0, rf, *SPLIT_B)["sharpe"], 3),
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
            out["episodes"] = {lab: q.episode(r_v, r_c0, s0, s0, *ep) for lab, ep in (
                ("1987-09~1987-12", ("1987-09-30", "1987-12-31")),
                ("2007-10~2009-02", ("2007-10-31", "2009-02-28")),
                ("2020-02~2020-04", ("2020-02-29", "2020-04-30")),
                ("2022-01~2022-10", ("2022-01-31", "2022-10-31")),
                ("2018-09~2018-12", ("2018-09-30", "2018-12-31")),
            )}
    j = out["cells"][JUDGE]
    out["verdict"] = "통과" if all(j["judge"].values()) else "미입증"
    out["checks_passed"] = f"{sum(j['judge'].values())}/{len(j['judge'])}"
    (HERE / "result.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: out[k] for k in ("books", "validation", "verdict", "checks_passed")},
                     indent=2, ensure_ascii=False))
    for k, v in out["cells"].items():
        print(k, {x: v[x] for x in ("cagr", "mdd", "sharpe", "d_cagr", "d_mdd", "d_sharpe",
                                    "exits", "half_a_d_sharpe", "half_b_d_sharpe")}, v["judge"])


if __name__ == "__main__":
    main()
