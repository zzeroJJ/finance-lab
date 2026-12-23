#!/usr/bin/env python3
"""q328_dc3_industry_dispersion_gate — 49개 산업 수익의 횡단면 분산이 최근보다 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q328_dc3_industry_dispersion_gate.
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
    import zipfile, io as _io
    zf = zipfile.ZipFile(E.RAW / "french_49_industry_daily.zip")
    lines = zf.read("49_Industry_Portfolios_Daily.csv").decode("latin1").splitlines()
    hi = next(i for i, l in enumerate(lines) if l.startswith(",Agric"))
    blk = []
    for l in lines[hi + 1:]:
        k = l.split(",")[0].strip()
        if len(k) == 8 and k.isdigit():
            blk.append(l)
        elif blk:
            break
    df = pd.read_csv(_io.StringIO(lines[hi] + "\n" + "\n".join(blk)))
    df = df.rename(columns={df.columns[0]: "ymd"})
    vals = df.drop(columns=["ymd"]).apply(pd.to_numeric, errors="coerce")
    vals = vals.mask(vals <= -90.0)
    disp = vals.std(axis=1, ddof=0)
    dt = pd.to_datetime(df["ymd"].astype(str), format="%Y%m%d")
    ser = pd.Series(disp.values, index=dt).dropna()
    m = ser.rolling(21, min_periods=21).mean().dropna()
    z = E.zexp(m, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'd_t=49개 산업 일별 수익의 횡단면 표준편차(ddof=0), m_t=21거래일 평균 d, z=확장창 z(m, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['french_49_industry_daily.zip'], "sha256": {'french_49_industry_daily.zip': 'b9d36d571e968d71f7b03207e7fed6398554f953719b8c1bf3ee3ad8d00e7520'}}
    E.run_gate(HERE, f, meta, data, lag=True)
