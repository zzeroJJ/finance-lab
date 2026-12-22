#!/usr/bin/env python3
"""q308 — 장단기 금리차(T10Y2Y) 수준의 확장창 z가 음(역전)일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q308_ca1_curve_level_gate.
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
    s = pd.read_csv(E.RAW / "t10y2y_fred.csv", parse_dates=["observation_date"]).set_index("observation_date")["T10Y2Y"].astype(float).sort_index()
    z = E.zexp(s, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=T10Y2Y_t, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['t10y2y_fred.csv'], "sha256": {'t10y2y_fred.csv': '7d5fa81783a9ccb0d315d9b00544e39321896aff172882daa0d6d5f8e434e8c6'}}
    E.run_gate(HERE, f, meta, data, lag=True)
