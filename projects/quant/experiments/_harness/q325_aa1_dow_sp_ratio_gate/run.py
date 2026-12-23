#!/usr/bin/env python3
"""q325_aa1_dow_sp_ratio_gate — 다우존스가 S&P 500 대비 최근 63거래일 동안 약해졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q325_aa1_dow_sp_ratio_gate.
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
    dji = pd.read_csv(E.RAW / "dji_yahoo_1d_20261113.csv", parse_dates=["Date"]).set_index("Date")["Close"].astype(float).sort_index()
    spx = pd.read_csv(E.RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    df = pd.concat([dji.rename("d"), spx.rename("s")], axis=1).dropna()
    s = np.log(df["d"] / df["s"]).diff(63).dropna()
    z = E.zexp(s, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'r_t=ln(DJIA_t/SPX_t), s_t=r_t−r_{t−63}, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['dji_yahoo_1d_20261113.csv', 'sp500_tr_yahoo_1d.csv'], "sha256": {'dji_yahoo_1d_20261113.csv': 'b0d42df1ffee322481970c51fcd16377a9487bdfca1e03a520c89bd9ab210dfb', 'sp500_tr_yahoo_1d.csv': 'da445a8049518a3a198b110fe1ab527e9c59612e7211753dad39a6592a8c7f96'}}
    E.run_gate(HERE, f, meta, data, lag=True)
