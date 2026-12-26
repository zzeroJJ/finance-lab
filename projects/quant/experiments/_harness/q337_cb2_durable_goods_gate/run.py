#!/usr/bin/env python3
"""q337_cb2_durable_goods_gate — 미국 내구재 신규주문이 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q337_cb2_durable_goods_gate.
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
    d = pd.read_csv(E.RAW / "fred_dgorder_20261226.csv", parse_dates=["observation_date"])
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("observation_date", keep="last").sort_values("observation_date").set_index("observation_date")["v"].astype(float)
    y = np.log(ser / ser.shift(12)).dropna()
    z = E.zexp(y, 60)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=45)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'y_m=ln(DGORDER_m/DGORDER_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fred_dgorder_20261226.csv'], "sha256": {'fred_dgorder_20261226.csv': '2eb3338693ea2242b04cf943127dfd43d7865baf7152f772383852cc0224633e'}}
    E.run_gate(HERE, f, meta, data, lag=True)
