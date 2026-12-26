#!/usr/bin/env python3
"""q348_cb2_real_gdp_gate — 미국 실질 GDP 성장률(전분기 대비 연율)이 역사적으로 낮을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q348_cb2_real_gdp_gate.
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
    d = pd.read_csv(E.RAW / "fred_a191rl1q225sbea_20261226.csv", parse_dates=["observation_date"])
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("observation_date", keep="last").sort_values("observation_date").set_index("observation_date")["v"].astype(float)
    z = E.zexp(ser, 20)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=120)
    return E.to_board(f, idx, limit=120)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_q=실질 GDP 성장률(연율 %), z=확장창 z(x, 최소 20분기, ddof=0), f=clip(−z,0,2)/2, 관측일+120일부터 유효, 보드 거래일 ffill(limit=120), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fred_a191rl1q225sbea_20261226.csv'], "sha256": {'fred_a191rl1q225sbea_20261226.csv': 'f23345222383a08fb7c1e7025e6d44962aaf1b2fffe0153afd4ca6a89f512900'}}
    E.run_gate(HERE, f, meta, data, lag=True)
