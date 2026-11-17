"""월별 단일 규칙 실험용 공통 실행기.

후보는 "주식 비중 시계열" 혹은 "슬리브 구성 DataFrame"으로 들어온다.
기준선은 두 가지 중 하나.
- c0l: C0를 후보의 평균 주식 노출로 맞춘 것(q021·q022 방식). 노출 차이의 값을 제거한다.
- c0: C0 그대로. 주식 규칙이 후보와 같고 채권 슬리브만 다를 때 쓴다.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import qcore as q


def run_cells(*, exp_id: str, d: pd.DataFrame, rf: pd.Series, r_c0: pd.Series,
              s_c0: pd.Series, cells: dict, build, baseline: str, lo: str, hi: str,
              splits: tuple, subs: tuple, threshold: float, judge_name: str,
              extra: dict | None = None) -> dict:
    """build(name) -> (weights DataFrame, f Series, w_for_matching Series)."""
    mc = q.metrics(r_c0, rf, lo, hi)
    out: dict = {"cells": {}, "baseline": baseline}
    for name, spec in cells.items():
        w, f, wm = build(name)
        r_v = q.simulate(w, d)
        mv = q.metrics(r_v, rf, lo, hi)
        if baseline == "c0l":
            r_b, k = q.c0l_series(r_c0, d, s_c0, wm, lo, hi)
            mb = q.metrics(r_b, rf, lo, hi)
        else:
            r_b, k = r_c0, 1.0
            mb = mc
        a, b = r_v.loc[lo:hi], r_b.loc[lo:hi]
        stats = q.mbb_pair(a, rf.loc[a.index], b, rf.loc[b.index])
        row = dict(mv)
        row.update({
            "k": round(float(k), 4),
            "base_cagr": mb["cagr"], "base_mdd": mb["mdd"], "base_sharpe": mb["sharpe"],
            "d_cagr": round(mv["cagr"] - mb["cagr"], 2),
            "d_mdd": round(mv["mdd"] - mb["mdd"], 2),
            "d_sharpe": round(mv["sharpe"] - mb["sharpe"], 3),
            "p_cagr_le0": stats["p_cagr_le0"], "p_sharpe_le0": stats["p_sharpe_le0"],
            "boot": stats,
            "half_a_d_sharpe": round(q.metrics(r_v, rf, *splits[0])["sharpe"]
                                     - q.metrics(r_b, rf, *splits[0])["sharpe"], 3),
            "half_b_d_sharpe": round(q.metrics(r_v, rf, *splits[1])["sharpe"]
                                     - q.metrics(r_b, rf, *splits[1])["sharpe"], 3),
            "diag": q.diag(w, s_c0, f, lo, hi),
        })
        row["judge"] = q.judge_cell(row, threshold)
        out["cells"][name] = row
        if name == judge_name:
            out["judge_cell"] = name
            out["judge"] = row["judge"]
            out["judge_stats"] = stats
            out["selftest"] = q.self_test(a, rf.loc[a.index], b, rf.loc[b.index], threshold)
            out["splits"] = {f"{s[0][:7]}~{s[1][:7]}": round(
                q.metrics(r_v, rf, *s)["sharpe"] - q.metrics(r_b, rf, *s)["sharpe"], 3)
                for s in subsets(splits, subs)}
            out["subs"] = {f"{s[0][:4]}-{s[1][:4]}": round(
                q.metrics(r_v, rf, *s)["sharpe"] - q.metrics(r_b, rf, *s)["sharpe"], 3)
                for s in subs}
            out["episodes"] = {
                lab: q.episode(r_v, r_b, w["stock"], s_c0, *ep) for lab, ep in EPISODES
            }
    j = out["cells"][judge_name]
    out["verdict"] = "통과" if all(j["judge"].values()) else "미입증"
    out["checks_passed"] = f"{sum(j['judge'].values())}/{len(j['judge'])}"
    if extra:
        out.update(extra)
    return out


def subsets(splits, subs):
    return [splits[0], splits[1]] + list(subs)


EPISODES = (
    ("1929-08~1932-06", ("1929-08-31", "1932-06-30")),
    ("1973-01~1974-09", ("1973-01-31", "1974-09-30")),
    ("1987-09~1987-12", ("1987-09-30", "1987-12-31")),
    ("2000-08~2002-09", ("2000-08-31", "2002-09-30")),
    ("2007-10~2009-02", ("2007-10-31", "2009-02-28")),
    ("2020-02~2020-04", ("2020-02-29", "2020-04-30")),
    ("2022-01~2022-10", ("2022-01-31", "2022-10-31")),
)


def dump(path, obj: dict) -> None:
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n")


def summary(out: dict) -> None:
    print(json.dumps({k: out[k] for k in ("verdict", "checks_passed", "judge_cell")},
                     indent=2, ensure_ascii=False))
    for k, v in out["cells"].items():
        print(k, {x: v[x] for x in ("cagr", "mdd", "sharpe", "k", "d_cagr", "d_mdd",
                                    "d_sharpe", "half_a_d_sharpe", "half_b_d_sharpe")},
              v["judge"])
