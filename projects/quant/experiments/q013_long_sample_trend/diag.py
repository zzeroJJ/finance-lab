"""q013 보조 진단 — 판정에 쓰지 않는다.

1) 신호 상태별 평균 수익(주식·채권), 구간별
2) T12의 최대 낙폭 구간 시점과 그 전후 상태
3) 회전 손실(휩소) 몫
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
PRE = ("1926-07-31", "1989-12-31")
POST = ("1990-01-31", "2026-08-31")


def load() -> pd.DataFrame:
    return pd.read_csv(HERE / "data_monthly.csv", index_col=0, parse_dates=True).dropna(
        subset=["r_stock", "r_bond", "sp_price"])


def main() -> None:
    d = load()
    sma = d["sp_price"].rolling(12, min_periods=12).mean()
    sig = (d["sp_price"] > sma).astype(float).shift(1)  # t-1월 말 신호 = t월 적용
    out = {}
    for tag, (a, b) in {"pre": (PRE[0], PRE[1]), "post": (POST[0], POST[1])}.items():
        seg = d.loc[a:b].copy()
        s = sig.loc[a:b]
        res = {}
        for st, name in ((1.0, "stock_mode"), (0.0, "bond_mode")):
            m = seg[s == st]
            res[name] = {
                "months": int(len(m)),
                "stock_mean_ann": round(float(m["r_stock"].mean() * 12 * 100), 2),
                "bond_mean_ann": round(float(m["r_bond"].mean() * 12 * 100), 2),
                "stock_vol_ann": round(float(m["r_stock"].std() * np.sqrt(12) * 100), 2),
            }
        out[tag] = res

    # T12 낙폭 구간
    seg = d.loc[PRE[0]:POST[1]]
    w = sig.reindex(seg.index).fillna(0.0)
    r = w * seg["r_stock"] + (1 - w) * seg["r_bond"]
    for tag, (a, b) in {"pre": PRE, "post": (POST[0], "2026-08-31")}.items():
        rr = r.loc[a:b]
        eq = (1 + rr).cumprod()
        peak = eq.cummax()
        dd = eq / peak - 1
        trough = dd.idxmin()
        peak_date = eq.loc[:trough].idxmax()
        out.setdefault("dd", {})[tag] = {
            "peak": str(peak_date.date()), "trough": str(trough.date()),
            "dd_pct": round(float(dd.min()) * 100, 2),
            "months_in_dd": int(((dd < -0.10).loc[peak_date:trough]).sum()),
            "mode_at_trough": "stock" if w.loc[trough] > 0.5 else "bond",
        }

    # 휩소: 전환 직후 12개월의 회전 손실 근사
    sw = w.diff().abs()
    idx = sw[sw > 0].index
    wh = []
    for t in idx:
        pos = seg.index.get_loc(t)
        fwd = seg["r_stock"].iloc[pos:pos + 12].mean() - seg["r_bond"].iloc[pos:pos + 12].mean()
        to_stock = w.loc[t] > 0.5
        wh.append(float(fwd) * (1 if to_stock else -1))
    out["switch_fwd12_excess_pct"] = {
        "n_switches": int(len(wh)),
        "mean_fwd12_excess": round(float(np.mean(wh)) * 100, 2) if wh else None,
        "share_negative": round(float(np.mean(np.array(wh) < 0)), 3) if wh else None,
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))
    (HERE / "diag.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
