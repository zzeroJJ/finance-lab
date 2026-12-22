#!/usr/bin/env python3
"""q303 — 미국 실업률 3개월 상승폭의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q303_cb1_unrate_gate.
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
    u = pd.read_csv(E.RAW / "unrate_fred.csv", parse_dates=["observation_date"]).set_index("observation_date")["UNRATE"].astype(float).sort_index()
    d = u - u.shift(3)
    z = E.zexp(d, 60)
    f = np.clip(z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=35)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'd_m=UNRATE_m−UNRATE_{m−3}, z=확장창 z(d, 최소 60개월, ddof=0), f=clip(z,0,2)/2, 관측일+35일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['unrate_fred.csv'], "sha256": {'unrate_fred.csv': 'b38f97534d0fe1093cbc6462e68993c65d1a4eb45677c52038f11d68c586b3d4'}}
    E.run_gate(HERE, f, meta, data, lag=True)
