"""q011 진단3 — 2010·2022 게이트 차단을 11 오프셋 전부에서 확인."""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "projects/quant/code"))
import c0_books as BOOKS  # noqa: E402

spec = importlib.util.spec_from_file_location("q8run", REPO / "projects/quant/experiments/q008_asof_splice_repair/run.py")
Q8R = importlib.util.module_from_spec(spec)
sys.modules["q8run"] = Q8R
spec.loader.exec_module(Q8R)
spec2 = importlib.util.spec_from_file_location("q11run", HERE / "run.py")
R = importlib.util.module_from_spec(spec2)
sys.modules["q11run"] = R
spec2.loader.exec_module(R)

for W in (24, 36):
    print(f"===== W={W}")
    for k in Q8R.A.KS:
        b = BOOKS.monthly_books(k)
        D = pd.DatetimeIndex(b["C0"].index)
        st = [Q8R.state_new(pd.Timestamp(d)) for d in D]
        corr = R.corr_series(b["m"], W, D)
        hits = []
        for i, d in enumerate(D):
            y = str(d.date())[:7]
            if y in ("2010-05", "2022-03", "2022-04", "2022-05"):
                hits.append(f"{y} bad={st[i] in Q8R.BAD} rho={corr[i]:+.3f} rot={bool(np.isfinite(corr[i]) and corr[i] < 0) if st[i] in Q8R.BAD else '-'}")
        print(f"k={k:+d} " + " | ".join(hits))
