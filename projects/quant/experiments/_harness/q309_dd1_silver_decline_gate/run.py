#!/usr/bin/env python3
"""q309 — 은(SI=F) 63거래일 급락의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q309_dd1_silver_decline_gate.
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
    px = pd.read_csv(E.RAW / "si_f_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    x = np.log(px / px.shift(63))
    z = E.zexp(x, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(C_t/C_{t−63}) SI=F, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['si_f_yahoo_1d.csv'], "sha256": {'si_f_yahoo_1d.csv': 'fc20c907a647ee81e91b8ab2cb6ec2fc5e6ebe37b59ebcfff8cdf84c79065bb9'}}
    E.run_gate(HERE, f, meta, data, lag=True)
