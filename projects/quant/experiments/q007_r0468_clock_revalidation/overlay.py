"""q007 운영 모니터 — R0468 9D CUT50을 C0 위에 얹는 옵션. 등급 아님, pass 열지 않음.

- 현재 지시: 마지막으로 끝난 달의 결정일 시계 상태 → 다음 달 C0 주식 노출 배율(1.0 또는 0.5)
- 발동 이력: 연도별 발동 월수, 에피소드, 스위치, 증분 회전·비용
- 개선의 시간 분포: 10년 단위 ΔCAGR·ΔMDD (k=0 실제 결정일, 11 오프셋 평균 둘 다)
- 비용은 A.simulate가 이미 회전분에 5bp로 물린다. 아래 증분 회전은 참고용 회계다.

실행: /home/rakazo/venv/bin/python overlay.py
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
_spec = importlib.util.spec_from_file_location("q007run", HERE / "run.py")
Q7 = importlib.util.module_from_spec(_spec)
sys.modules["q007run"] = Q7
_spec.loader.exec_module(Q7)

A = Q7.A
Q6RUN = Q7.Q6RUN
KS = A.KS
BAD = {(0, 2), (2, 2)}
HOLD = ("1990-01-02", "2026-08-31")
BPS = float(A.COST_BPS)


def run_offset(k: int):
    books, _ = Q6RUN.monthly_books(k), None
    D = pd.DatetimeIndex(books["C0"].index)
    states = [Q7.state_at(pd.Timestamp(d)) for d in D]
    trig = np.array([st in BAD for st in states])
    sim0 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], books["C0"], fin_mode="tb")
    sim1 = A.simulate(Q6RUN.ASSETS[["SPX", "B10"]], Q7.cut(books["C0"], states, BAD), fin_mode="tb")
    return D, states, trig, sim0["r"], sim1["r"]


def tab(r0: pd.Series, r1: pd.Series, lo: str, hi: str) -> dict:
    a, b = Q7.metrics(r0, lo, hi), Q7.metrics(r1, lo, hi)
    return {"c0": a["cagr"], "cut": b["cagr"], "d_cagr": round(b["cagr"] - a["cagr"], 2),
            "c0_mdd": a["mdd"], "cut_mdd": b["mdd"], "d_mdd": round(b["mdd"] - a["mdd"], 2)}


DECADES = (("1990-01-01", "1999-12-31"), ("2000-01-01", "2009-12-31"),
           ("2010-01-01", "2019-12-31"), ("2020-01-01", "2026-08-31"))


def episodes(D, trig) -> list[list[str]]:
    out, start, prev = [], None, None
    for d, t in zip(D, trig):
        d = pd.Timestamp(d)
        if t and start is None:
            start = d
        if not t and start is not None:
            out.append([str(start.date()), str(prev.date())])
            start = None
        prev = d
    if start is not None:
        out.append([str(start.date()), str(prev.date())])
    return out


def main() -> int:
    out: dict = {"hold": HOLD, "cost_bps": BPS, "bad": sorted(BAD)}
    per = {}
    for k in KS:
        per[k] = run_offset(k)

    # 11 오프셋 평균
    avg0 = pd.concat([per[k][3] for k in KS], axis=1).mean(axis=1)
    avg1 = pd.concat([per[k][4] for k in KS], axis=1).mean(axis=1)
    out["avg11"] = {"overall": tab(avg0, avg1, *HOLD),
                    "decades": {f"{lo[:4]}_{hi[:4]}": tab(avg0, avg1, lo, hi) for lo, hi in DECADES},
                    "halves": {nm: tab(avg0, avg1, lo, hi) for nm, lo, hi in
                               (("1990_2008", "1990-01-02", "2008-12-31"),
                                ("2009_2026", "2009-01-01", "2026-08-31"))}}

    # k=0 실제 결정일 (운용 판본)
    D0, S0, T0, r0, r1 = per[0]
    out["live_k0"] = {"overall": tab(r0, r1, *HOLD),
                      "decades": {f"{lo[:4]}_{hi[:4]}": tab(r0, r1, lo, hi) for lo, hi in DECADES}}

    # 발동 이력 (k=0)
    done = [i for i, d in enumerate(D0) if pd.Timestamp(d).day >= 20]
    last = done[-1]
    out["current"] = {
        "decision_date": str(pd.Timestamp(D0[last]).date()),
        "state": list(S0[last]) if S0[last] else None,
        "state_names": (["둔화", "보합", "가속"][S0[last][0]], ["하락", "보합", "상승"][S0[last][1]]) if S0[last] else None,
        "triggered": bool(T0[last]),
        "stock_multiplier": 0.5 if T0[last] else 1.0,
        "applies_to": str((pd.Timestamp(D0[last]).to_period("M") + 1)),
        "data_end": str(A.CAL[-1].date()),
        "truncated_row": str(pd.Timestamp(D0[-1]).date()),
    }
    out["recent"] = [{"decision": str(pd.Timestamp(D0[i]).date()),
                      "state": list(S0[i]) if S0[i] else None,
                      "triggered": bool(T0[i])} for i in done[-6:]]

    hold_mask = np.array([HOLD[0] <= str(pd.Timestamp(d).date()) <= HOLD[1] for d in D0])
    ep = episodes(D0[hold_mask], T0[hold_mask])
    trig_hold = T0[hold_mask]
    switches = 2 * len(ep) - (1 if trig_hold[0] else 0)
    turnover = switches * 1.0          # 스위치당 회전 100% (주식 50%p + 채권 50%p)
    yrs = (pd.Timestamp(HOLD[1]) - pd.Timestamp(HOLD[0])).days / 365.25
    out["trigger"] = {"months": int(trig_hold.sum()), "n": int(len(trig_hold)),
                      "share_pct": round(float(trig_hold.mean()) * 100, 1),
                      "episodes": len(ep), "episode_list": ep, "switches": switches,
                      "turnover_cum_pct": round(turnover * 100, 1),
                      "cost_cum_pct_of_nav": round(turnover * BPS / 100.0, 2),
                      "cost_cagr_pct": round(turnover * BPS / 100.0 / yrs, 3)}
    by = {}
    for d, t in zip(D0[hold_mask], trig_hold):
        y = str(pd.Timestamp(d).year)
        by.setdefault(y, [0, 0])
        by[y][0] += int(t)
        by[y][1] += 1
    out["by_year"] = {y: {"trig": v[0], "n": v[1]} for y, v in sorted(by.items())}

    (HERE / "overlay.json").write_text(json.dumps(out, ensure_ascii=False, indent=2, default=str))
    print(json.dumps({k: out[k] for k in ("current", "recent", "trigger", "live_k0", "avg11")},
                     ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
