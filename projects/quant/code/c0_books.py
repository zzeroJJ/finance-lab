"""C0 책 조립 — 자산 패널과 월별 목표 가중치. q006과 q007이 함께 쓴다.

원래 `experiments/q006_candidate_reverification/run.py` 앞부분이었다. 2026-11-14 폴더 구조
통일(D-0062)로 옮겼고 계산식은 그대로다. import 전용이며 직접 실행하지 않는다.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

CODE = Path(__file__).resolve().parent
if str(CODE) not in sys.path:
    sys.path.insert(0, str(CODE))

import c0_lib as A  # noqa: E402

CAL = A.CAL
KS = A.KS

ASSETS = pd.DataFrame({"SPX": A.R_SPX, "B10": A.R_B10, "GOLD": A.gold_d.pct_change().fillna(0.0)})
for name in A.sect_d.columns:
    ASSETS[name] = A.sect_d[name].pct_change().fillna(0.0)
ASSETS = ASSETS.fillna(0.0)


def monthly_books(k: int):
    """k 오프셋에서 책별 목표 가중치(인덱스 = 결정일 D)."""
    m, sect_m = A.monthly_view(k)
    T = A.c0_targets(m)                      # index lab, cols S,B,D
    w_c0 = pd.DataFrame({"SPX": T["S"].to_numpy(), "B10": T["B"].to_numpy()}, index=pd.DatetimeIndex(T["D"]))
    w_c0 = w_c0[~w_c0.index.duplicated(keep="last")]

    # --- 금 추세 슬리브 G: 12개월 초과수익 > 0 & 36개월 변동성 10% 목표(상한 2) ---
    gp, tbi = m["gold"], m["tbill_idx"]
    g_exc12 = gp / gp.shift(12) - tbi / tbi.shift(12)
    g_vol = gp.pct_change().rolling(36, min_periods=24).std() * np.sqrt(12)
    g_scale = (0.10 / g_vol).clip(upper=2.0)
    g_w = g_scale.where(g_exc12 > 0, 0.0).fillna(0.0)
    w_g = pd.DataFrame({"GOLD": g_w.to_numpy()}, index=pd.DatetimeIndex(m["D"]))

    # --- RP3T: 역변동성(36개월, 최소 24) × 12개월 추세 ---
    px = pd.DataFrame({"SPX": m["spx_tr"], "B10": m["b10"], "GOLD": m["gold"]}, index=m.index)
    tbpx = m["tbill_idx"]
    ret = pd.DataFrame({c: px[c].pct_change() - tbpx.pct_change() for c in px})
    vol = ret.rolling(36, min_periods=24).std()
    inv = (1.0 / vol).replace([np.inf, -np.inf], np.nan)
    w = inv.div(inv.sum(axis=1), axis=0)
    mom12 = px.pct_change(12).sub(tbpx.pct_change(12), axis=0)
    w = w.where(mom12 > 0, 0.0).fillna(0.0)
    w_rp = pd.DataFrame(w.to_numpy(), index=pd.DatetimeIndex(m["D"]), columns=["SPX", "B10", "GOLD"])

    # --- R0563 대체판: C0의 S를 섹터 12개월 수익 상위 5 동일가중으로 ---
    sec_ret12 = sect_m / sect_m.shift(12) - 1.0
    rows = {}
    for i, d in enumerate(pd.DatetimeIndex(T["D"])):
        lab = T.index[i]
        s_w = float(T["S"].iloc[i])
        cand = sec_ret12.loc[lab].dropna()
        if len(cand) < 5:
            rows[d] = {"SPX": s_w}
            continue
        top = cand.nlargest(5).index
        rows[d] = {c: s_w / 5.0 for c in top}
    w_563 = pd.DataFrame.from_dict(rows, orient="index").fillna(0.0)
    w_563["B10"] = T["B"].to_numpy()

    return {"m": m, "T": T, "C0": w_c0, "G": w_g, "RP": w_rp, "R0563": w_563}


def combine(cols: dict, dates) -> pd.DataFrame:
    out = pd.DataFrame(0.0, index=pd.DatetimeIndex(dates), columns=list(ASSETS.columns))
    for w in cols:
        for c in w.columns:
            out[c] = out[c].add(w[c].reindex(out.index).fillna(0.0), fill_value=0.0)
    return out
