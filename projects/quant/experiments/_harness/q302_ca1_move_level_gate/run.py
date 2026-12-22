#!/usr/bin/env python3
"""q302 — MOVE 금리변동성 지수 로그 수준의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q302_ca1_move_level_gate.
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
    z = E.zexp(np.log(mv), 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(MOVE close_t), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['move_yahoo_1d.csv'], "sha256": {'move_yahoo_1d.csv': '73da8a5411bec669b75b67509ab17087624b7f4b45061eac2e3ce6d74e2f1273'}}
    E.run_gate(HERE, f, meta, data, lag=True)
