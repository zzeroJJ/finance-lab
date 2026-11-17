"""q019 — 라이브 신호 오버레이 입력 조립.

사전등록: projects/quant/prereg.md §q019_live_overlay (커밋 먼저, 실행 나중).
원자료: sector_spdr_1d_20261113(섹터 SPDR 9종 일별 조정종가), cboe_vix_history(VIX 일별),
sp500_yahoo_1d(^GSPC 일별), q015 캐시 data_monthly.csv.
산출: data_monthly.csv (월별 통합 패널).
실행: /home/rakazo/venv/bin/python build_data.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAW = REPO / "data" / "raw"
SRC = REPO / "projects" / "quant" / "experiments" / "q015_valuation_regression" / "data_monthly.csv"
SECTORS = ("XLB", "XLE", "XLF", "XLI", "XLK", "XLP", "XLU", "XLV", "XLY")


def sector_daily() -> pd.DataFrame:
    out = {}
    for s in SECTORS:
        f = RAW / "sector_spdr_1d_20261113" / f"{s}.csv"
        d = pd.read_csv(f, parse_dates=["date"]).set_index("date")["adjclose"]
        out[s] = d[~d.index.duplicated()].sort_index()
    return pd.DataFrame(out).sort_index()


def vix_daily() -> pd.Series:
    v = pd.read_csv(RAW / "cboe_vix_history.csv")
    v["DATE"] = pd.to_datetime(v["DATE"], format="%m/%d/%Y")
    s = v.set_index("DATE")["CLOSE"].sort_index()
    return s[~s.index.duplicated()]


def main() -> int:
    px = sector_daily()
    r = px.pct_change()
    m = r.copy()
    m["ym"] = m.index.to_period("M")
    rs = (1.0 + m.drop(columns="ym")).groupby(m["ym"]).prod() - 1.0
    rs.index = rs.index.to_timestamp(how="end").normalize()
    rs.columns = [f"r_{c}" for c in rs.columns]

    v = vix_daily()
    spx = pd.read_csv(RAW / "sp500_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"]
    spx = spx[~spx.index.duplicated()].sort_index()
    lr = np.log(spx).diff()
    rv = lr.pow(2).rolling(21, min_periods=21).sum() * (252.0 / 21)
    vd = pd.DataFrame({"vix": v, "rv21": rv}).dropna()
    vd["vrp"] = (vd["vix"] / 100.0) ** 2 - vd["rv21"]
    vm = vd.resample("ME").last()
    vm.index = vm.index.normalize()

    base = pd.read_csv(SRC, index_col=0, parse_dates=True)
    d = base.join(rs, how="left").join(vm[["vrp", "rv21"]], how="left")
    d.index.name = "D"
    d.to_csv(HERE / "data_monthly.csv")
    print("rows", len(d), d.index[0].date(), d.index[-1].date())
    sec = d[[f"r_{c}" for c in SECTORS]]
    print("sector valid", sec.dropna(how="any").index[0].date(), int(sec.dropna(how="any").shape[0]),
          sec.dropna(how="any").index[-1].date())
    print("vrp valid", d["vrp"].dropna().index[0].date(), int(d["vrp"].notna().sum()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
