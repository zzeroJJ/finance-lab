#!/usr/bin/env python3
"""q301 — VIX9D/VIX 비율(로그)의 확장창 z가 높을 때 LB1G 노출을 연속 축소하면 CAGR·MDD가 나아지는가 (κ 0.25·0.50, N=2)

사전등록: projects/quant/prereg.md §q301_dc3_vix9d_ratio_gate.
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
    v9 = pd.read_csv(E.RAW / "vix9d_cboe_1d.csv")
    v9["date"] = pd.to_datetime(v9["DATE"], format="%m/%d/%Y")
    v9 = v9.set_index("date")["CLOSE"].astype(float).sort_index()
    vx = pd.read_csv(E.RAW / "vix_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    df = pd.concat([v9.rename("v9"), vx.rename("vx")], axis=1).dropna()
    x = np.log(df["v9"] / df["vx"])
    z = E.zexp(x, 252)
    f = np.clip(z, 0.0, 2.0) / 2.0
    return E.to_board(f, idx)


if __name__ == "__main__":
    idx, _ = E.base_series()
    f = signal(idx)
    meta = {"def": 'x_t=ln(VIX9D_t/VIX_t), z=확장창 z(x, 최소 252관측, ddof=0), f=clip(z,0,2)/2, 보드 거래일 ffill(limit=5), 하루 지연, r*=r_LB1G(1−κf), 비용 0.'}
    data = {"files": ['vix9d_cboe_1d.csv', 'vix_yahoo_1d.csv'], "sha256": {'vix9d_cboe_1d.csv': 'd267141fc571a4fc3c9eeadf7e5e3f9aedea83ef906590c5457b2637fd33a15f', 'vix_yahoo_1d.csv': '08056512e62be431ee8405df58dad1fed61d77ce98dc4b2ad60aac0d157f4f09'}}
    E.run_gate(HERE, f, meta, data, lag=True)
