#!/usr/bin/env python3
"""q330_cb1_m2_growth_gate — 미국 M2 통화량의 12개월 증가율이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q330_cb1_m2_growth_gate.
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
    h = pd.read_csv(E.RAW / "m2sl_fred_m.csv", parse_dates=["observation_date"]).dropna()
    h = h.drop_duplicates("observation_date", keep="last").sort_values("observation_date")
    s = h.set_index("observation_date")["M2SL"].astype(float)
    y = np.log(s / s.shift(12)).dropna()
    z = E.zexp(y, 60)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=45)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'y_m=ln(M2SL_m/M2SL_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['m2sl_fred_m.csv'], "sha256": {'m2sl_fred_m.csv': 'e5371cc72836930d184cda1c0d08252f11ef6014c5f70fffe3075071d7452be9'}}
    E.run_gate(HERE, f, meta, data, lag=True)
