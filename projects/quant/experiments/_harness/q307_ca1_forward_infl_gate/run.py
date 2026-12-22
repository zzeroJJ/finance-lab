#!/usr/bin/env python3
"""q307 — 5년 5년 기대인플레이션(T5YIFR) 63거래일 급등의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q307_ca1_forward_infl_gate.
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
    d = pd.read_csv(E.RAW / "t5yifr_fred_1d.csv", parse_dates=["date"]).set_index("date")["value"].astype(float).sort_index()
    x = d - d.shift(63)
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=T5YIFR_t−T5YIFR_{t−63}, z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['t5yifr_fred_1d.csv'], "sha256": {'t5yifr_fred_1d.csv': '0130fcc9f2c39b3a52d96b606d70c84b43341746123eae792d8a01acba42b94d'}}
    E.run_gate(HERE, f, meta, data, lag=True)
