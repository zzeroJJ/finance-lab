#!/usr/bin/env python3
"""q312 — 변동성 타깃(목표 연 12%·14%)으로 LB1G 노출을 연속 조절.

사전등록: projects/quant/prereg.md §q312_da2_vol_target.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import qbatch_engine as E


def main():
    idx, r = E.base_series()
    sb = pd.Series(r, index=idx)
    rv = sb.rolling(63, min_periods=63).std(ddof=0) * np.sqrt(252.0)
    rvp = rv.shift(1).to_numpy(float)
    cells = {}
    for tgt, nm in ((0.12, "vol12"), (0.14, "vol14")):
        m = np.minimum(1.0, tgt / rvp)
        cells[nm] = np.nan_to_num(m, nan=1.0)
    meta = {"def": "m_t=min(1, sigma*/RV63_{t-1}), sigma* in {12%,14%}", "lag": 1}
    data = {"files": [], "sha256": {}}
    E.run_scale(HERE, cells, meta, data)


if __name__ == "__main__":
    main()
