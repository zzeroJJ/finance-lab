#!/usr/bin/env python3
"""q341_cb1_stlfsi_gate — 세인트루이스 연준 금융스트레스지수(주간)가 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q341_cb1_stlfsi_gate.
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
    d = pd.read_csv(E.RAW / "fred_stlfsi4_20261226.csv", parse_dates=["observation_date"])
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("observation_date", keep="last").sort_values("observation_date").set_index("observation_date")["v"].astype(float)
    z = E.zexp(ser, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx, limit=5)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=STLFSI4 주간 수준, z=확장창 z(x, 최소 252주, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fred_stlfsi4_20261226.csv'], "sha256": {'fred_stlfsi4_20261226.csv': '807f9e8d4f7cfd6f1750ae9a17e949c6a8f39918992217205c48b671083fa992'}}
    E.run_gate(HERE, f, meta, data, lag=True)
