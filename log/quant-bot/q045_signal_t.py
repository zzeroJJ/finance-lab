"""q045 점검 — 신호일 다음날 수익의 t값과 갭/장중 분해(서술, 판정에 안 씀).

규칙 7: 점검은 experiments/를 만들지 않고 log/quant-bot/에 둔다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
EXP = HERE.parent.parent / "projects/quant"
sys.path.insert(0, str(EXP / "experiments/q045_intraday_reversion"))

import run as Q45  # noqa: E402

df = Q45.load_ohlc()
sig = Q45.signals(df)
o, h, l, c = df["open"], df["high"], df["low"], df["close"]

out = {}
for nm, s in sig.items():
    nxt = s.shift(1).fillna(False).astype(bool)
    c2c = c.pct_change()
    # 진입 시가 → 당일 종가(장중), 신호일 종가 → 다음날 시가(갭)
    intraday = (c / o - 1.0)
    gap = (o / c.shift(1) - 1.0)

    def stat(x: pd.Series) -> dict:
        v = x.where(nxt, np.nan).dropna()
        n = len(v)
        m, sd = float(v.mean()), float(v.std(ddof=1))
        return {"n": n, "mean_pct": round(m * 100, 4), "win": round(float((v > 0).mean()) * 100, 1),
                "t": round(m / (sd / np.sqrt(n)), 2)}

    base = {"mean_pct": round(float(c2c.mean()) * 100, 4), "win": round(float((c2c > 0).mean()) * 100, 1)}
    out[nm] = {"close_to_close": stat(c2c), "intraday_open_close": stat(intraday),
               "overnight_gap": stat(gap), "unconditional_c2c": base}
    print(nm, json.dumps(out[nm], ensure_ascii=False), flush=True)

(HERE / "q045_signal_t.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print("saved", HERE / "q045_signal_t.json")
