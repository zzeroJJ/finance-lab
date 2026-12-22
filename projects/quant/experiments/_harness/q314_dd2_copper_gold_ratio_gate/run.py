#!/usr/bin/env python3
"""q314 — 구리/금 비율 63거래일 변화의 확장창 z가 음일 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q314_dd2_copper_gold_ratio_gate.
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
    hg = pd.read_csv(E.RAW / "copper_hg_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    gld = pd.read_csv(E.RAW / "gld_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    df = pd.concat([hg.rename("hg"), gld.rename("gld")], axis=1).dropna()
    x = np.log(df["hg"] / df["gld"])
    c = x - x.shift(63)
    z = E.zexp(c, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(HG_t/GLD_t), c_t=x_t−x_{t−63}, z=확장창 z(c, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['copper_hg_yahoo_1d.csv', 'gld_yahoo_1d.csv'], "sha256": {'copper_hg_yahoo_1d.csv': '2f4d8cece8d67625c228118e9fb67dac8712c18e404fae97103242cc68c2f69a', 'gld_yahoo_1d.csv': 'b18038ee407fd2e650648daeeec3b23c531a5a56f817c98a689ffb6b175649a5'}}
    E.run_gate(HERE, f, meta, data, lag=True)
