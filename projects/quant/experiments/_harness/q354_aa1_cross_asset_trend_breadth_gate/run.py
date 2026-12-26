#!/usr/bin/env python3
"""q354_aa1_cross_asset_trend_breadth_gate — 주식·채권·금·원자재·달러 5개 자산 중 200일선 위에 있는 자산 비중이 무너질 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q354_aa1_cross_asset_trend_breadth_gate.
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
    fs = [("sp500_tr_yahoo_1d.csv", "adjclose"), ("tlt_yahoo_1d.csv", "adjclose"), ("gld_yahoo_1d.csv", "adjclose"), ("dbc_yahoo_1d.csv", "adjclose"), ("dxy_yahoo_1d.csv", "adjclose")]
    up = {}
    for fn, col in fs:
        s = pd.read_csv(E.RAW / fn, parse_dates=["date"]).set_index("date")[col].astype(float).sort_index()
        ma = s.rolling(200, min_periods=200).mean()
        up[fn] = (s > ma).where(ma.notna())
    df = pd.DataFrame(up)
    b = df.mean(axis=1).dropna()
    z = E.zexp(b, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx, limit=5)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'b_t=5개 자산(SPX·TLT·GLD·DBC·DXY) 중 종가>200일 이동평균인 자산의 비중, z=확장창 z(b, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['sp500_tr_yahoo_1d.csv', 'tlt_yahoo_1d.csv', 'gld_yahoo_1d.csv', 'dbc_yahoo_1d.csv', 'dxy_yahoo_1d.csv'], "sha256": {'sp500_tr_yahoo_1d.csv': 'da445a8049518a3a198b110fe1ab527e9c59612e7211753dad39a6592a8c7f96', 'tlt_yahoo_1d.csv': 'f148fe4e3af9c0c7af267f18445ab3250c46ec81d812aac0716ab9116fe6d097', 'gld_yahoo_1d.csv': 'c0af380300601b02cbf51b2a05dbb50310fb06c8d5792febca2854420739ab84', 'dbc_yahoo_1d.csv': 'f9304a4bdfeb1c75e124acd53d6398f9290033e4692b832784c513691f8b9202', 'dxy_yahoo_1d.csv': 'c82670e5a7b5c6f3d103d034afea82139e3ddac58a51c0cf4bdbecd1cb65a563'}}
    E.run_gate(HERE, f, meta, data, lag=True)
