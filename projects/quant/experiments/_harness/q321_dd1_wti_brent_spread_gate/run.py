#!/usr/bin/env python3
"""q321_dd1_wti_brent_spread_gate — 브렌트−WTI 유가 스프레드가 최근 63거래일 사이 크게 벌어졌을 때 다음 날 LB1G 노출을 줄이면 CAGR·MDD가 나아진다(원유 수급 충격).

사전등록: projects/quant/prereg.md §q321_dd1_wti_brent_spread_gate.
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
    b = rd("brent_fred_1d_20261113.csv", "DCOILBRENTEU"); w = rd("dcoilwtico_fred_1d.csv", "DCOILWTICO")
    df = pd.concat([b.rename("b"), w.rename("w")], axis=1).dropna()
    x = (df["b"] - df["w"]).diff(63).dropna()
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=(Brent_t−WTI_t)−(Brent_{t−63}−WTI_{t−63}), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['brent_fred_1d_20261113.csv', 'dcoilwtico_fred_1d.csv'], "sha256": {'brent_fred_1d_20261113.csv': '24c21dcefd22454f23390f58e8472c6b8a3cdea283d6cc5b7cfade9fede1d985', 'dcoilwtico_fred_1d.csv': '44734a4f4507e0e888ee7555893fe3547085d1e8bc4fa68cb177df2fe96d764c'}}
    E.run_gate(HERE, f, meta, data, lag=True)
