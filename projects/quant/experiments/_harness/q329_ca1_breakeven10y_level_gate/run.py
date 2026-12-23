#!/usr/bin/env python3
"""q329_ca1_breakeven10y_level_gate — 10년 기대인플레이션(T10YIE) 수준이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q329_ca1_breakeven10y_level_gate.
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
    d = pd.read_csv(E.RAW / "t10yie_fred_1d.csv", parse_dates=["date"])
    d["value"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["value"]).drop_duplicates("date", keep="last").set_index("date")["value"].astype(float).sort_index()
    z = E.zexp(ser, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=T10YIE_t(%), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['t10yie_fred_1d.csv'], "sha256": {'t10yie_fred_1d.csv': 'b918b6c3e0734cd5d66ac5f5669703477f0b2286bb89ef8392bec9b23c2069b5'}}
    E.run_gate(HERE, f, meta, data, lag=True)
