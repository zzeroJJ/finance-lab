#!/usr/bin/env python3
"""q333_ca1_treasury_realized_vol_gate — 미국 10년물 금리의 일별 변동성(실현)이 최근보다 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q333_ca1_treasury_realized_vol_gate.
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
    d = pd.read_csv(E.RAW / "DGS10.csv")
    d["date"] = pd.to_datetime(d["observation_date"])
    d["v"] = pd.to_numeric(d["DGS10"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("date", keep="last").set_index("date")["v"].astype(float).sort_index()
    dv = ser.diff()
    rv = dv.rolling(21, min_periods=21).std(ddof=0).dropna()
    x = np.log(rv[rv > 0])
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'dv_t=ΔDGS10_t, rv_t=21거래일 표준편차(ddof=0), x=ln(rv), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['DGS10.csv'], "sha256": {'DGS10.csv': 'f3cb5f6561476d38f63975f5d0e1ca4c947f93bc5eb7834526f35bee2b648031'}}
    E.run_gate(HERE, f, meta, data, lag=True)
