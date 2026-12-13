#!/usr/bin/env python3
"""C113 자료 준비: 2020년 이전 BTC 가격 계열 이어붙이기(bitstamp -> coinbase).

성과 수치는 여기서 내지 않는다. 겹침 구간 비율만 확인한다.
"""
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RAW = ROOT / "data" / "raw"


def load():
    bs = pd.read_csv(RAW / "btc_spot_bitstamp_1d.csv", parse_dates=["date"],
                     index_col="date")["close"].astype(float).sort_index()
    cb = pd.read_csv(RAW / "btcusd_coinbase_1d.csv", parse_dates=["date"],
                     index_col="date")["close"].astype(float).sort_index()
    return bs, cb


def main():
    bs, cb = load()
    print(f"bitstamp {bs.index[0].date()}~{bs.index[-1].date()} {len(bs)}행  빈값 {bs.isna().sum()}")
    print(f"coinbase {cb.index[0].date()}~{cb.index[-1].date()} {len(cb)}행  빈값 {cb.isna().sum()}")
    bs = bs[~bs.index.duplicated()]
    cb = cb[~cb.index.duplicated()]
    grid = pd.date_range(bs.index[0], cb.index[-1], freq="D")
    bs = bs.reindex(grid)
    cb = cb.reindex(grid)
    # 일별 간격 확인(주말 구멍)
    bs_obs = bs.dropna()
    gap = bs_obs.index.to_series().diff().dt.days
    print(f"bitstamp 관측 간격 중앙 {gap.median()} 최대 {gap.max()} 3일 초과 {int((gap > 3).sum())}건")
    ov = bs.dropna().index.intersection(cb.dropna().index)
    ratio = (cb.loc[ov] / bs.loc[ov]).dropna()
    print(f"겹침 {ov[0].date()}~{ov[-1].date()} {len(ov)}일  비율 중앙 {ratio.median():.6f} "
          f"SD {ratio.std():.6f}  p1 {ratio.quantile(.01):.6f}  p99 {ratio.quantile(.99):.6f}")
    print(f"  최대 편차 {float((ratio / ratio.median() - 1).abs().max()):.4%}")
    ext = bs * ratio.median()
    ext = ext.combine_first(cb)
    ext = ext.dropna()
    print(f"이어붙인 계열 {ext.index[0].date()}~{ext.index[-1].date()} {len(ext)}행 "
          f"(달력 {(ext.index[-1] - ext.index[0]).days}일)")
    print(f"  빈 날 {int((grid.isin(ext.index) == False).sum())}  "
          f"1일 수익 |r|>50% {int((ext.pct_change().abs() > 0.5).sum())}건")
    out = ext.rename("close").to_frame()
    out.index.name = "date"
    out.to_csv(ROOT / "projects/coin/code/v8/cache/raw/btc_usd_ext_1d.csv",
               float_format="%.8f")
    print("저장 cache/raw/btc_usd_ext_1d.csv")


if __name__ == "__main__":
    main()
