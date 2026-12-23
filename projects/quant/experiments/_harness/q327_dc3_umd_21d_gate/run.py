#!/usr/bin/env python3
"""q327_dc3_umd_21d_gate — Fama-French 모멘텀 팩터(UMD)가 최근 21거래일 동안 크게 하락했을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(모멘텀 크래시).

사전등록: projects/quant/prereg.md §q327_dc3_umd_21d_gate.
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
    lines = open(E.RAW / "ff_momentum_daily.csv", encoding="latin1").read().splitlines()
    hi = next(i for i, l in enumerate(lines) if l.strip() == ",Mom")
    df = pd.read_csv(E.RAW / "ff_momentum_daily.csv", skiprows=hi + 1, names=["ymd", "Mom"])
    ymd = pd.to_numeric(df["ymd"], errors="coerce")
    df = df[ymd.notna()].copy()
    dt = pd.to_datetime(df["ymd"].astype(int).astype(str), format="%Y%m%d")
    ser = pd.Series(pd.to_numeric(df["Mom"], errors="coerce").values / 100.0, index=dt).dropna()
    s = ser.rolling(21, min_periods=21).sum().dropna()
    z = E.zexp(s, 252)
    f = np.clip(-z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 's_t=Mom 일별 수익의 21거래일 합(모멘텀 팩터 수익), z=확장창 z(s, 최소 252관측, ddof=0), f=clip(−z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['ff_momentum_daily.csv'], "sha256": {'ff_momentum_daily.csv': '00b9291e5c7d5c35d4a94b62782a6fe2c0b25ba7999896016474d6d19757b0b4'}}
    E.run_gate(HERE, f, meta, data, lag=True)
