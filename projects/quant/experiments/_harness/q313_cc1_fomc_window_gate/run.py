#!/usr/bin/env python3
"""q313 — FOMC 회의일과의 거래일 거리에 따라 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q313_cc1_fomc_window_gate.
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
    fm = pd.read_csv(E.RAW / "fomc_dates_1936_2026_20261119/fomc_dates.csv", parse_dates=["date"])["date"].sort_values()
    fm = pd.DatetimeIndex(fm)
    fm = fm[(fm >= idx[0]) & (fm <= idx[-1])]
    mark = np.zeros(len(idx))
    for dt in fm:
        p = int(np.searchsorted(idx.values, np.datetime64(dt.date()), side="left"))
        cand = [q for q in (p - 1, p) if 0 <= q < len(idx)]
        q = min(cand, key=lambda q: abs((idx[q].date() - dt.date()).days))
        mark[q] = 1.0
    d = np.full(len(idx), 10**6, int)
    last = -10**6
    for i in range(len(idx)):
        if mark[i] > 0:
            last = i
        d[i] = i - last
    last = 10**6
    for i in range(len(idx) - 1, -1, -1):
        if mark[i] > 0:
            last = i
        d[i] = min(d[i], last - i)
    f = np.exp(-d / 2.0)
    return f


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'd_t=가장 가까운 FOMC 회의일까지의 거래일 거리(회의일 0), f_t=exp(−d_t/2), 지연 없이 r*=r_LB1G(1−κf_t), 비용 0.'}
    data = {"files": ['fomc_dates_1936_2026_20261119/fomc_dates.csv'], "sha256": {'fomc_dates_1936_2026_20261119/fomc_dates.csv': '705e645a455505a077c413456ae9f3ace4b2e4699e27c7186a56fe085d47fb89'}}
    E.run_gate(HERE, f, meta, data, lag=True)
