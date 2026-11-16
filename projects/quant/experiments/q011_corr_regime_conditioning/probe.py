"""q011 사전 점검(계산 없이 신호만) — 상관 계열이 말이 되는지 본다.

실행: /home/rakazo/venv/bin/python probe.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))

import c0_books as BOOKS  # noqa: E402

books = BOOKS.monthly_books(0)
m = books["m"]
spx = m["spx_tr"].astype(float).pct_change()
b10 = m["b10"].astype(float).pct_change()

print("rows", len(m), str(m.index.min()), str(m.index.max()))
for W in (12, 24, 36, 48, 60):
    r = spx.rolling(W, min_periods=W).corr(b10)
    print(f"W={W:3d} n_finite={int(r.notna().sum()):4d} "
          f"mean={r.mean():+.3f} neg_share={(r < 0).mean():.3f} "
          f"first={str(r.first_valid_index())[:7] if r.notna().any() else 'none'}")

r36 = spx.rolling(36, min_periods=36).corr(b10)
for lab in ("1990-09", "2000-04", "2008-10", "2010-05", "2011-08", "2020-03",
            "2022-05", "2022-10", "2023-08", "2025-06"):
    t = pd.Period(lab, freq="M")
    if t in r36.index:
        print(lab, f"rho36={r36.loc[t]:+.3f}")
    else:
        print(lab, "없음")
