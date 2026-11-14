"""q006 사후 진단 — 금 슬리브 규칙(월 12개월 추세 vs 일 63일 추세)이 혼합 책 MDD에 미친 몫.
사전등록 판정에는 쓰지 않는다. results.md §7에 사후 진단으로 적는다.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[4] / "projects/quant/code"))
import c0_lib as A  # noqa: E402  공용 자료·규칙(D-0062)
import run as R

gold_d = A.gold_d


def g_alt(k: int) -> pd.DataFrame:
    """books.py 방식: 일별 63일 추세 + 20일 변동성 10% 목표, 결정일 D에서 평가."""
    m, _ = A.monthly_view(k)
    D = pd.DatetimeIndex(m["D"])
    gp = gold_d.reindex(D)
    ma63 = gold_d.rolling(63).mean().reindex(D)
    v20 = gold_d.pct_change().rolling(20).std().reindex(D) * np.sqrt(252)
    w = (0.10 / v20).clip(upper=2.0).where(gp > ma63, 0.0).fillna(0.0)
    return pd.DataFrame({"GOLD": w.to_numpy()}, index=D)


def build(k: int, alt: bool):
    m, _ = A.monthly_view(k)
    D = pd.DatetimeIndex(m["D"])
    T = A.c0_targets(m)
    c0 = pd.DataFrame({"SPX": T["S"].to_numpy(), "B10": T["B"].to_numpy()}, index=pd.DatetimeIndex(T["D"]))
    g = g_alt(k) if alt else None
    if alt:
        mix = R.combine([c0 * 0.5, g * 0.5], D)
    else:
        g = R.monthly_books(k)["G"]
        mix = R.combine([c0 * 0.5, g * 0.5], D)
    r_mix = A.simulate(R.ASSETS, mix, fin_mode="tb")["r"]
    return A.leverage_overlay(r_mix), r_mix, g


out = {}
for alt, tag in ((False, "G_monthly12m"), (True, "G_daily63d")):
    rs, mixes = [], []
    for k in A.KS:
        r, rm, g = build(k, alt)
        rs.append(r)
        mixes.append(rm)
    r = pd.concat(rs, axis=1).mean(axis=1)
    rm = pd.concat(mixes, axis=1).mean(axis=1)
    out[tag] = {"with_tv": A.metrics(r), "unlevered": A.metrics(rm)}

# 자산별 기여: 금 슬리브 단독 성과(2004~)
g_series = []
for k in A.KS:
    _, _, g = build(k, False)
    gw = g["GOLD"].shift(1).fillna(0.0).values
    days = gold_d.pct_change().reindex(g.index).fillna(0.0).values
    g_series.append(pd.Series(gw * days, index=g.index))
gs = pd.concat(g_series, axis=1).mean(axis=1)
d = pd.Series(0.0, index=A.CAL)
d.loc[gs.index] = gs.values
out["G_sleeve_only"] = A.metrics(d)

(A.OUT / "posthoc.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
print(json.dumps(out, ensure_ascii=False, indent=1))
