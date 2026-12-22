#!/usr/bin/env python3
"""q311 — 가치 팩터(HML) 63거래일 누적수익의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q311_ba2_hml_63d_gate.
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
    lines = open(E.RAW / "ff_factors_daily.csv", encoding="utf-8", errors="ignore").read().splitlines()
    hidx = next(k for k, l in enumerate(lines) if "Mkt-RF" in l)
    ff = pd.read_csv(E.RAW / "ff_factors_daily.csv", skiprows=hidx)
    ff = ff.rename(columns={ff.columns[0]: "ymd"})
    ff = ff[ff["ymd"].astype(str).str.fullmatch(r"\d{8}")]
    ff["date"] = pd.to_datetime(ff["ymd"].astype(str), format="%Y%m%d")
    ff["HML"] = pd.to_numeric(ff["HML"], errors="coerce")
    hml = ff.dropna(subset=["HML"]).set_index("date")["HML"].sort_index()
    x = hml.rolling(63, min_periods=63).sum()
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=HML의 최근 63거래일 누적(%p, FF 일별), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['ff_factors_daily.csv'], "sha256": {'ff_factors_daily.csv': '3f7910502dd6f188748210e5145d95642de1d8cff56c2cf0fa85985299610ff0'}}
    E.run_gate(HERE, f, meta, data, lag=True)
