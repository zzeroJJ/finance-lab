#!/usr/bin/env python3
"""q335_cb1_cfnai_gate — 시카고 연준 국가활동지수(CFNAI) 3개월 평균이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q335_cb1_cfnai_gate.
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
    d = pd.read_csv(E.RAW / "fred_cfnai_20261226.csv", parse_dates=["observation_date"])
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("observation_date", keep="last").sort_values("observation_date").set_index("observation_date")["v"].astype(float)
    m = ser.rolling(3, min_periods=3).mean().dropna()
    z = E.zexp(m, 60)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=45)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_m=CFNAI 3개월 이동평균, z=확장창 z(x, 최소 60개월, ddof=0), f=clip(−z,0,2)/2, 관측일+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fred_cfnai_20261226.csv'], "sha256": {'fred_cfnai_20261226.csv': 'eef97b852bdc9e9a8d867782a4db991afc81a7311846eaa9acbc2131f374fbf0'}}
    E.run_gate(HERE, f, meta, data, lag=True)
