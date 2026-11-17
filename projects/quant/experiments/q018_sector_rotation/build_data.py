"""q018 — 섹터 로테이션 입력 조립.

FF 12업종 일별 가치가중 수익(1926-07~2026-09)을 월별로 복리 집계하고,
q015 캐시(주식·채권·현금 월별 수익, Shiller GS10·CAPE·주가)에 붙인다.
보조 패널: 섹터 SPDR 11종 일별 조정종가(1998-12~).
실행: /home/rakazo/venv/bin/python build_data.py
"""
from __future__ import annotations

import io
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAW = REPO / "data" / "raw"
SRC = REPO / "projects" / "quant" / "experiments" / "q015_valuation_regression" / "data_monthly.csv"
IND = ("NoDur", "Durbl", "Manuf", "Enrgy", "Chems", "BusEq", "Telcm", "Utils", "Shops", "Hlth", "Money", "Other")


def ff_industry_daily() -> pd.DataFrame:
    """가치가중 블록만 읽는다. 결측 표시(-99.99, -999)는 NaN."""
    with zipfile.ZipFile(RAW / "french_12_industry_daily.zip") as z:
        raw = z.read("12_Industry_Portfolios_Daily.csv").decode("utf-8", "replace")
    lines = raw.replace("\r", "").split("\n")
    start = None
    for i, ln in enumerate(lines):
        if "Average Value Weighted Returns" in ln:
            start = i + 2  # 다음 줄이 헤더
            break
    if start is None:
        raise RuntimeError("가치가중 블록 머리를 못 찾음")
    head = lines[start - 1].split(",")
    cols = [c.strip() for c in head[1:13]]
    rows = []
    for ln in lines[start:]:
        parts = [p.strip() for p in ln.split(",")]
        if len(parts) < 13 or not parts[0].isdigit():
            break
        rows.append(parts[:13])
    df = pd.DataFrame(rows, columns=["D"] + cols)
    df["D"] = pd.to_datetime(df["D"], format="%Y%m%d")
    df = df.set_index("D").apply(pd.to_numeric, errors="coerce")
    return df.replace([-99.99, -999.0], np.nan) / 100.0


def monthly_from_daily(d: pd.DataFrame) -> pd.DataFrame:
    """일별 단순수익을 월말 기준으로 복리 집계. 월 안의 일별 수익을 모두 곱한다."""
    m = d.copy()
    m["ym"] = m.index.to_period("M")
    out = {}
    for c in d.columns:
        out[c] = (1.0 + m[c]).groupby(m["ym"]).prod() - 1.0
    res = pd.DataFrame(out)
    res.index = res.index.to_timestamp(how="end").normalize()
    return res


def sector_etf_monthly() -> pd.DataFrame:
    """섹터 SPDR 11종 일별 조정종가 → 월별 단순수익."""
    cols = {}
    for f in sorted((RAW / "sector_spdr_1d_20261113").glob("XL*.csv")):
        df = pd.read_csv(f)
        dcol = "date" if "date" in df.columns else df.columns[0]
        adj = "adjclose" if "adjclose" in df.columns else "close"
        s = pd.Series(df[adj].to_numpy(), index=pd.to_datetime(df[dcol]))
        s = s[~s.index.duplicated()].sort_index()
        cols[f.stem] = s
    px = pd.DataFrame(cols)
    monthly = px.resample("ME").last()
    return monthly.pct_change().dropna(how="all")


def main() -> None:
    ind = monthly_from_daily(ff_industry_daily())
    keep = [c for c in IND if c in ind.columns]
    print("industry monthly", ind.shape, ind.index[0].date(), ind.index[-1].date())
    print("missing months per industry:", ind[keep].isna().sum().sum())

    d = pd.read_csv(SRC, index_col=0, parse_dates=True)
    d.index = (d.index + pd.offsets.MonthEnd(0)).normalize()
    d = d[~d.index.duplicated()].sort_index()
    ren = {c: f"r_{c.lower()}" for c in keep}
    out = d.join(ind[keep].rename(columns=ren), how="left")
    out.to_csv(HERE / "data_monthly.csv", float_format="%.8f")
    print("wrote", out.shape, out.index[0].date(), out.index[-1].date())
    print("industry first valid:", out[ren[keep[0]]].first_valid_index().date(),
          "last:", out[ren[keep[0]]].last_valid_index().date())

    # 겹침 점검: 업종 ETF 11종과 FF 12업종의 상관(공통 구간). 판정 미사용.
    etf = sector_etf_monthly()
    ew_ind = out[[ren[c] for c in keep]].mean(axis=1)
    ew_etf = etf.mean(axis=1)
    j = pd.concat([ew_ind.rename("ff12_ew"), ew_etf.rename("etf11_ew")], axis=1).dropna()
    print("overlap EW n=%d %s..%s corr=%.4f mean %.4f vs %.4f"
          % (len(j), j.index[0].date(), j.index[-1].date(), j.corr().iloc[0, 1],
             j["ff12_ew"].mean(), j["etf11_ew"].mean()))
    etf.to_csv(HERE / "data_etf.csv", float_format="%.8f")
    print("etf monthly", etf.shape, etf.index[0].date(), etf.index[-1].date())


if __name__ == "__main__":
    main()
