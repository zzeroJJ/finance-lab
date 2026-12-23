#!/usr/bin/env python3
"""q319_ca3_nikkei_decline_gate — 닛케이225가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(일본 충격 전이).

사전등록: projects/quant/prereg.md §q319_ca3_nikkei_decline_gate.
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
    h = pd.read_csv(E.RAW / "global_index_bundle_20261022/n225.csv", parse_dates=["Date"]).set_index("Date")["Close"].astype(float).sort_index()
    s = np.log(h / h.shift(63)).dropna()
    z = E.zexp(s, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 's_t=ln(N225_t/N225_{t−63}), z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['global_index_bundle_20261022/n225.csv'], "sha256": {'global_index_bundle_20261022/n225.csv': '28ffb6d4731ac7adc45ff7d0b80830c8c93ddb01f94efaaa790be73f654858e7'}}
    E.run_gate(HERE, f, meta, data, lag=True)
