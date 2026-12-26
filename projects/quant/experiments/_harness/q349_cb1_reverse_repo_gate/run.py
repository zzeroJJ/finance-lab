#!/usr/bin/env python3
"""q349_cb1_reverse_repo_gate — 연준 역레포(RRP) 잔고가 최근 63거래일 사이 크게 줄었을 때(유동성 회수) 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q349_cb1_reverse_repo_gate.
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
    d = pd.read_csv(E.RAW / "fred_rrpontsyd_20261226.csv", parse_dates=["observation_date"])
    d["v"] = pd.to_numeric(d["value"], errors="coerce")
    ser = d.dropna(subset=["v"]).drop_duplicates("observation_date", keep="last").sort_values("observation_date").set_index("observation_date")["v"].astype(float)
    x = ser.diff(63).dropna()
    z = E.zexp(x, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx, limit=5)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=RRP_t−RRP_{t−63}(십억 달러), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fred_rrpontsyd_20261226.csv'], "sha256": {'fred_rrpontsyd_20261226.csv': '4c20827f0816fbe01f4b75f9478d5d3aa7f63783017b753b6fb2de58633f1e09'}}
    E.run_gate(HERE, f, meta, data, lag=True)
