#!/usr/bin/env python3
"""q306 — 10년 실질금리(DFII10) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q306_ca1_real_yield_gate.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0]))
import qbatch_engine as E


def signal(idx):
    s = pd.read_csv(E.RAW / "dfii10_fred.csv", parse_dates=["observation_date"]).set_index("observation_date")["DFII10"].astype(float).sort_index()
    x = s - s.shift(63)
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=DFII10_t−DFII10_{t−63}, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['dfii10_fred.csv'], "sha256": {'dfii10_fred.csv': '0fa949dcbc8227fdd8f3ded697dd6fdd6b362deb2e1b350f1d13404ce9fe9f02'}}
    E.run_gate(HERE, f, meta, data, lag=True)
