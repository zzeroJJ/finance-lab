#!/usr/bin/env python3
"""q304 — 미국 주택착공 12개월 로그 변화의 확장창 z가 깊을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q304_cb2_houst_gate.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import qbatch_engine as E


def signal(idx):
    h = pd.read_csv(E.RAW / "houst_fred_m.csv", parse_dates=["observation_date"]).set_index("observation_date")["HOUST"].astype(float).sort_index()
    y = np.log(h / h.shift(12))
    z = E.zexp(y, 60)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=45)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'y_m=ln(HOUST_m/HOUST_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['houst_fred_m.csv'], "sha256": {'houst_fred_m.csv': '25cddb53a96d534c100693789b58842e29ac58da83520380e8aa346458b67457'}}
    E.run_gate(HERE, f, meta, data, lag=True)
