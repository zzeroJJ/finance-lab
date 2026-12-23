#!/usr/bin/env python3
"""q323_cd2_quad_witching_gate — 분기 옵션·선물 동시 만기(3·6·9·12월 세 번째 금요일)에 가까운 날일수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q323_cd2_quad_witching_gate.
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
    exp = pd.DatetimeIndex([d for d in idx if d.month in (3, 6, 9, 12) and d.weekday() == 4 and 15 <= d.day <= 21])
    ep = np.searchsorted(idx.values, exp.values)
    pos = np.arange(len(idx))
    d = np.abs(pos[:, None] - ep[None, :]).min(axis=1)
    f = np.exp(-d / 2.0)
    return f


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'd_t=보드 거래일 기준 가장 가까운 쿼드러플 위칭일까지의 거리(거래일 수, 만기일 0), f_t=exp(−d_t/2) (0~1 연속), 보드 거래일 격자 그대로, 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": [], "sha256": {}}
    E.run_gate(HERE, f, meta, data, lag=True)
