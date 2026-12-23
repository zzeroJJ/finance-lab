#!/usr/bin/env python3
"""q331_cd1_sunspot_cycle_gate — 태양흑점 수(SILSO 월별)가 확장창 기준 높을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q331_cd1_sunspot_cycle_gate.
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
    s = pd.read_csv(E.RAW / "silso_sunspot_monthly_20261212/snmtot.csv", sep=";", header=None)
    s = s.iloc[:, [0, 1, 3]]
    s.columns = ["y", "m", "ss"]
    s["ss"] = pd.to_numeric(s["ss"], errors="coerce")
    s = s.dropna()
    dt = pd.to_datetime(dict(year=s["y"].astype(int), month=s["m"].astype(int), day=1))
    ser = pd.Series(s["ss"].values.astype(float), index=dt).sort_index()
    z = E.zexp(ser, 120)
    f = np.clip(z, 0.0, 2.0) / 2.0
    f.index = f.index + pd.Timedelta(days=45)
    return E.to_board(f, idx, limit=45)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_m=월별 흑점 수, z=확장창 z(x, 최소 120개월, ddof=0), f=clip(z,0,2)/2, 관측월+45일부터 유효, 보드 거래일 ffill(limit=45), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['silso_sunspot_monthly_20261212/snmtot.csv'], "sha256": {'silso_sunspot_monthly_20261212/snmtot.csv': '89f7a2e6044d4b5f50d1d5fad1a0987d971b3bef5861b8244586319d5bfc1e79'}}
    E.run_gate(HERE, f, meta, data, lag=True)
