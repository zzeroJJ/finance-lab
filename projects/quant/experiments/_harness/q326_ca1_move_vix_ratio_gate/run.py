#!/usr/bin/env python3
"""q326_ca1_move_vix_ratio_gate — 금리변동성(MOVE)이 주식변동성(VIX)보다 역사적으로 크게 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q326_ca1_move_vix_ratio_gate.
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
    mv = pd.read_csv(E.RAW / "move_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    vx = pd.read_csv(E.RAW / "vix_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    df = pd.concat([mv.rename("m"), vx.rename("v")], axis=1).dropna()
    x = np.log(df["m"] / df["v"]).dropna()
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(MOVE_t/VIX_t), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['move_yahoo_1d.csv', 'vix_yahoo_1d.csv'], "sha256": {'move_yahoo_1d.csv': '73da8a5411bec669b75b67509ab17087624b7f4b45061eac2e3ce6d74e2f1273', 'vix_yahoo_1d.csv': '4559c8fb1a33fcf5e2dcf53af4d504ee7613495b94737de1e67e0c6da0a02e78'}}
    E.run_gate(HERE, f, meta, data, lag=True)
