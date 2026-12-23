#!/usr/bin/env python3
"""q332_ba2_smb_63d_gate — Fama-French 소형주−대형주 팩터(SMB)가 최근 63거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q332_ba2_smb_63d_gate.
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
    lines = open(E.RAW / "ff_factors_daily.csv", encoding="latin1").read().splitlines()
    hi = next(i for i, l in enumerate(lines) if "Mkt-RF" in l)
    df = pd.read_csv(E.RAW / "ff_factors_daily.csv", skiprows=hi + 1, names=["ymd", "MktRF", "SMB", "HML", "RF"])
    ymd = pd.to_numeric(df["ymd"], errors="coerce")
    df = df[ymd.notna()].copy()
    dt = pd.to_datetime(df["ymd"].astype(int).astype(str), format="%Y%m%d")
    ser = pd.Series(pd.to_numeric(df["SMB"], errors="coerce").values / 100.0, index=dt).dropna()
    s = ser.rolling(63, min_periods=63).sum().dropna()
    z = E.zexp(s, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 's_t=SMB 일별 수익의 63거래일 합, z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['ff_factors_daily.csv'], "sha256": {'ff_factors_daily.csv': '3f7910502dd6f188748210e5145d95642de1d8cff56c2cf0fa85985299610ff0'}}
    E.run_gate(HERE, f, meta, data, lag=True)
