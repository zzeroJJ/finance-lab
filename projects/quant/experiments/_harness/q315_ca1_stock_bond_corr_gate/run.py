#!/usr/bin/env python3
"""q315_ca1_stock_bond_corr_gate — S&P 500과 장기국채(TLT)의 63거래일 수익 상관이 역사적으로 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q315_ca1_stock_bond_corr_gate.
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
    spx = pd.read_csv(E.RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    tlt = pd.read_csv(E.RAW / "tlt_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["adjclose"].astype(float).sort_index()
    df = pd.concat([np.log(spx).diff().rename("a"), np.log(tlt).diff().rename("b")], axis=1).dropna()
    c = df["a"].rolling(63, min_periods=63).corr(df["b"]).dropna()
    z = E.zexp(c, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'ρ_t=corr(log r_SPX, log r_TLT) 최근 63거래일, z=확장창 z(ρ, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['sp500_tr_yahoo_1d.csv', 'tlt_yahoo_1d.csv'], "sha256": {'sp500_tr_yahoo_1d.csv': 'da445a8049518a3a198b110fe1ab527e9c59612e7211753dad39a6592a8c7f96', 'tlt_yahoo_1d.csv': 'f148fe4e3af9c0c7af267f18445ab3250c46ec81d812aac0716ab9116fe6d097'}}
    E.run_gate(HERE, f, meta, data, lag=True)
