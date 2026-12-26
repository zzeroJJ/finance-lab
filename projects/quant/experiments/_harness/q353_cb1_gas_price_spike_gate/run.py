#!/usr/bin/env python3
"""q353_cb1_gas_price_spike_gate — 미국 휘발유 소매가격이 최근 4주 사이 크게 올랐을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q353_cb1_gas_price_spike_gate.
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
    d = pd.read_csv(E.RAW / "fred_gasregw_20261226.csv", parse_dates=["observation_date"])
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("observation_date", keep="last").sort_values("observation_date").set_index("observation_date")["v"].astype(float)
    x = np.log(ser / ser.shift(4)).dropna()
    z = E.zexp(x, 104)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx, limit=5)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(GASREGW_t/GASREGW_{t−4}), z=확장창 z(x, 최소 104주, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fred_gasregw_20261226.csv'], "sha256": {'fred_gasregw_20261226.csv': '45fa233bc32a1a8c94d2aa01323918b3b6428c2bc6c909da752d65c153a9e836'}}
    E.run_gate(HERE, f, meta, data, lag=True)
