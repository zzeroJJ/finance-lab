#!/usr/bin/env python3
"""q295 — SPY 오버나이트 갭 21거래일 평균의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q295_ac1_overnight_gap_gate.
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
    spy = pd.read_csv(E.RAW / "spy_yahoo_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    x = np.log(spy["open"] / spy["close"].shift(1))
    m = x.rolling(21, min_periods=21).mean()
    z = E.zexp(m, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(SPY open_t/close_{t−1}), m_t=21거래일 평균 x, z=확장창 z(m, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['spy_yahoo_1d.csv'], "sha256": {'spy_yahoo_1d.csv': 'f9f0b66d99c1066ba301258741fdf665e80ad83366ef3f1cff3abef54a65ac11'}}
    E.run_gate(HERE, f, meta, data, lag=True)
