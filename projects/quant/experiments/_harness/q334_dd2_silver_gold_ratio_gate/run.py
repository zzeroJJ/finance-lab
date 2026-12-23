#!/usr/bin/env python3
"""q334_dd2_silver_gold_ratio_gate — 은/금 가격 비율이 최근 63거래일 동안 하락(은 약세, 안전자산 선호)했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q334_dd2_silver_gold_ratio_gate.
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
    g = pd.read_csv(E.RAW / "gld_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    s = pd.read_csv(E.RAW / "slv_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    df = pd.concat([g.rename("g"), s.rename("s")], axis=1).dropna()
    x = np.log(df["s"] / df["g"]).diff(63).dropna()
    z = E.zexp(x, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'r_t=ln(SLV_t/GLD_t), s_t=r_t−r_{t−63}, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['gld_yahoo_1d.csv', 'slv_yahoo_1d.csv'], "sha256": {'gld_yahoo_1d.csv': 'c0af380300601b02cbf51b2a05dbb50310fb06c8d5792febca2854420739ab84', 'slv_yahoo_1d.csv': '388d1fb2108d855a3c6458e0984be94c3da3135b4b89662f60a4160a621a4233'}}
    E.run_gate(HERE, f, meta, data, lag=True)
