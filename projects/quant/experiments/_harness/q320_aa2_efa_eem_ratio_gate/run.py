#!/usr/bin/env python3
"""q320_aa2_efa_eem_ratio_gate — 선진국 주식(EFA)이 신흥국(EEM) 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q320_aa2_efa_eem_ratio_gate.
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
    efa = pd.read_csv(E.RAW / "intl_equity_etf_20261204/EFA.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    eem = pd.read_csv(E.RAW / "intl_equity_etf_20261204/EEM.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    df = pd.concat([efa.rename("a"), eem.rename("b")], axis=1).dropna()
    s = (np.log(df["a"] / df["b"])).diff(63).dropna()
    z = E.zexp(s, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'r_t=ln(EFA_t/EEM_t), s_t=r_t−r_{t−63}, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['intl_equity_etf_20261204/EFA.csv', 'intl_equity_etf_20261204/EEM.csv'], "sha256": {'intl_equity_etf_20261204/EFA.csv': '19a9c4ce5ff652d51a297e2545c8445cc72b8b1b3462c5b695a1680f1ed955a7', 'intl_equity_etf_20261204/EEM.csv': '4ed55cb1e569bfbbb589848ecc72b887531a96b843ec6f0a055ac2f5a4836b79'}}
    E.run_gate(HERE, f, meta, data, lag=True)
