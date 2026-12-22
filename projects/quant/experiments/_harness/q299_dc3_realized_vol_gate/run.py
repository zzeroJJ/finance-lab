#!/usr/bin/env python3
"""q299 — S&P 500 21거래일 실현변동성(로그)의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q299_dc3_realized_vol_gate.
"""
from __future__ import annotations
import sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
import qbatch_engine as E


def signal(idx):
    px = pd.read_csv(E.RAW / "sp500_tr_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    r = np.log(px / px.shift(1))
    rv = r.rolling(21, min_periods=21).std(ddof=0) * np.sqrt(252.0)
    z = E.zexp(np.log(rv), 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'RV21_t=21거래일 일별 로그수익 표준편차(ddof=0)×√252, x=ln(RV21), z=확장창 z(x, 최소 252관측), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['sp500_tr_yahoo_1d.csv'], "sha256": {'sp500_tr_yahoo_1d.csv': 'da445a8049518a3a198b110fe1ab527e9c59612e7211753dad39a6592a8c7f96'}}
    E.run_gate(HERE, f, meta, data, lag=True)
