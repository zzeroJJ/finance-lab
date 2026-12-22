#!/usr/bin/env python3
"""q305 — 시카고 연준 신용 하위지수(NFCICREDIT) 수준의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q305_cb1_nfcicredit_gate.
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
    nf = pd.read_csv(E.RAW / "nfcicredit_fred_w.csv", parse_dates=["observation_date"]).set_index("observation_date")["NFCICREDIT"].astype(float).sort_index()
    z = E.zexp(nf, 156)
    f = np.clip(z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=7)
    return E.to_board(f, idx, limit=10)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=NFCICREDIT 주간 수준, z=확장창 z(x, 최소 156주, ddof=0), f=clip(z,0,2)/2, 관측일+7일부터 유효, 보드 거래일 ffill(limit=10), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['nfcicredit_fred_w.csv'], "sha256": {'nfcicredit_fred_w.csv': '25572bd0e66d74de628ff3dc1b334bff24cbe96e524198fac55b8db37a0a0557'}}
    E.run_gate(HERE, f, meta, data, lag=True)
