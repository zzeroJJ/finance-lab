#!/usr/bin/env python3
"""q322_aa2_fidelity_sector_breadth_gate — 피델리티 섹터 펀드 중 최근 63거래일 수익이 양(+)인 비중이 무너질 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q322_aa2_fidelity_sector_breadth_gate.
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
    d = pd.read_csv(E.RAW / "fid_select_adjclose_20261113.csv.gz", parse_dates=["date"]).set_index("date").sort_index()
    d = d.apply(pd.to_numeric, errors="coerce")
    r = d.pct_change(63)
    ok = r.notna().sum(axis=1) >= 10
    p = (r > 0).mean(axis=1)[ok].dropna()
    z = E.zexp(p, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'p_t=최근 63거래일 수익>0인 펀드 비중(유효 펀드 10개 이상), z=확장창 z(p, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['fid_select_adjclose_20261113.csv.gz'], "sha256": {'fid_select_adjclose_20261113.csv.gz': 'fc6d36dc61a70da543729c252748598c12d9de736d645f2d76c980d8074e6342'}}
    E.run_gate(HERE, f, meta, data, lag=True)
