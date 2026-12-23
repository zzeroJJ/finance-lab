#!/usr/bin/env python3
"""q316_ca1_inversion_duration_gate — 10년물이 3개월물보다 낮은(역전) 날이 최근 1년에 오래 이어질수록 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다.

사전등록: projects/quant/prereg.md §q316_ca1_inversion_duration_gate.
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
    def rd(fn, col):
        d = pd.read_csv(E.RAW / fn)
        d["date"] = pd.to_datetime(d["observation_date"])
        d["v"] = pd.to_numeric(d[col], errors="coerce")
        d = d.dropna(subset=["v"]).drop_duplicates("date", keep="first").sort_values("date")
        return d.set_index("date")["v"].astype(float)
    d10 = rd("DGS10.csv", "DGS10"); d3 = rd("DTB3.csv", "DTB3")
    df = pd.concat([d10.rename("a"), d3.rename("b")], axis=1).dropna()
    inv = (df["a"] < df["b"]).astype(float)
    c = inv.rolling(252, min_periods=252).sum().dropna()
    z = E.zexp(c, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'inv_t=1[DGS10_t<DTB3_t], c_t=inv의 252거래일 합(최소 252), z=확장창 z(c, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['DGS10.csv', 'DTB3.csv'], "sha256": {'DGS10.csv': 'f3cb5f6561476d38f63975f5d0e1ca4c947f93bc5eb7834526f35bee2b648031', 'DTB3.csv': 'f524d6761c4728f2288fd6d8bc0dedb7b95ca0eb7836b9a73c7d6449c508640d'}}
    E.run_gate(HERE, f, meta, data, lag=True)
