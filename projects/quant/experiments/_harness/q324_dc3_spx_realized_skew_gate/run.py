#!/usr/bin/env python3
"""q324_dc3_spx_realized_skew_gate — S&P 500 최근 63거래일 수익의 왜도가 크게 음(−)일 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(하방 꼬리 위험).

사전등록: projects/quant/prereg.md §q324_dc3_spx_realized_skew_gate.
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
    r = np.log(spx).diff()
    sk = r.rolling(63, min_periods=63).skew().dropna()
    z = E.zexp(sk, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'r_t=일별 로그수익, sk_t=최근 63거래일 왜도, z=확장창 z(sk, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['sp500_tr_yahoo_1d.csv'], "sha256": {'sp500_tr_yahoo_1d.csv': 'da445a8049518a3a198b110fe1ab527e9c59612e7211753dad39a6592a8c7f96'}}
    E.run_gate(HERE, f, meta, data, lag=True)
