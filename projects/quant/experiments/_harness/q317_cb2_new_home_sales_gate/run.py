#!/usr/bin/env python3
"""q317_cb2_new_home_sales_gate — 미국 신규주택판매가 12개월 전보다 크게 줄었을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q317_cb2_new_home_sales_gate.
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
    h = pd.read_csv(E.RAW / "hsn1f_fred_m.csv", parse_dates=["observation_date"]).dropna()
    h = h.drop_duplicates("observation_date", keep="last").sort_values("observation_date")
    s = h.set_index("observation_date")["HSN1F"].astype(float)
    y = np.log(s / s.shift(12)).dropna()
    z = E.zexp(y, 60)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=45)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'y_m=ln(HSN1F_m/HSN1F_{m−12}), z=확장창 z(y, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['hsn1f_fred_m.csv'], "sha256": {'hsn1f_fred_m.csv': '0c01f8c2bc34d63fcd2e9a02674607288313957283cbaa4926c84d79715b4b76'}}
    E.run_gate(HERE, f, meta, data, lag=True)
