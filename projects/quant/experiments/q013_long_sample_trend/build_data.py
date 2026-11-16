"""q013 입력 구성 — 1926~2026 월별 합성 자료.

원자료(저장소에 넣지 않음):
- Shiller 월별: data/raw/shiller_ie_data_monthly.csv (sp_price, cpi, gs10, cape)
- FF 월별 팩터: /home/rakazo/.cache/quant/q013/ffe/F-F_Research_Data_Factors.csv (2026-09까지)

만드는 것(수익은 모두 소수, 금리는 %)
- sp_price : Shiller S&P 복합 주가(신호용)
- r_stock  : FF Mkt-RF + RF (CRSP 가치가중 총수익, 1926-07~2026-09)
- y10      : 10년물 금리(Shiller GS10, 1871-01~)
- r_bond   : y_{t-1}/12 - Dmod*(Δy),  Dmod = (1-(1+y)^-10)/y   (소수)
- cape     : Shiller CAPE
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
FF = Path("/home/rakazo/.cache/quant/q013/ffe/F-F_Research_Data_Factors.csv")


def load_shiller() -> pd.DataFrame:
    d = pd.read_csv(REPO / "data/raw/shiller_ie_data_monthly.csv")
    d["D"] = pd.to_datetime(d["month"] + "-01") + pd.offsets.MonthEnd(0)
    d = d.set_index("D").sort_index()
    d = d[~d.index.duplicated(keep="last")]
    return d[["sp_price", "cpi", "gs10", "cape"]].astype(float)


def load_ff() -> pd.DataFrame:
    raw = pd.read_csv(FF, skiprows=3, engine="python")
    raw.columns = ["ym", "mkt_rf", "smb", "hml", "rf"]
    raw["ym"] = raw["ym"].astype(str).str.strip()
    raw = raw[raw["ym"].str.fullmatch(r"\d{6}")]
    out = raw[["mkt_rf", "rf"]].astype(float)
    out.index = pd.DatetimeIndex(pd.to_datetime(raw["ym"], format="%Y%m") + pd.offsets.MonthEnd(0))
    return out[~out.index.duplicated(keep="last")]


def build() -> pd.DataFrame:
    s = load_shiller()
    s["r_stock"] = np.nan
    y = s["gs10"]
    dmod = (1.0 - (1.0 + y / 100.0) ** -10) / (y / 100.0)
    s["dmod"] = dmod
    s["dy10"] = y.diff()
    s["r_bond"] = y.shift(1) / 1200.0 - dmod.shift(1) * s["dy10"] / 100.0
    s = s.join(load_ff(), how="left")
    s["r_stock"] = (s["mkt_rf"] + s["rf"]) / 100.0
    s["r_cash"] = s["rf"] / 100.0
    s["pr"] = s["sp_price"].pct_change()
    return s


def cagr(r: pd.Series) -> float:
    r = r.dropna()
    return float((1 + r).prod() ** (12 / len(r)) - 1) * 100


def main() -> None:
    s = build()
    s.to_csv(HERE / "data_monthly.csv", float_format="%.8f")
    chk = {
        "rows": int(len(s)),
        "first": str(s.index[0].date()),
        "last": str(s.index[-1].date()),
        "stock_months": int(s["r_stock"].notna().sum()),
        "stock_first": str(s["r_stock"].dropna().index[0].date()),
        "stock_last": str(s["r_stock"].dropna().index[-1].date()),
        "bond_first": str(s["r_bond"].dropna().index[0].date()),
        "stock_cagr_1926_07_2026_09": round(cagr(s.loc["1926-07":"2026-09", "r_stock"]), 2),
        "bond_cagr_1926_07_2026_09": round(cagr(s.loc["1926-07":"2026-09", "r_bond"]), 2),
        "stock_cagr_pre1990": round(cagr(s.loc["1926-07":"1989-12", "r_stock"]), 2),
        "bond_cagr_pre1990": round(cagr(s.loc["1926-07":"1989-12", "r_bond"]), 2),
        "stock_cagr_post1990": round(cagr(s.loc["1990-01":"2026-08", "r_stock"]), 2),
        "bond_cagr_post1990": round(cagr(s.loc["1990-01":"2026-08", "r_bond"]), 2),
        "y10_min": round(float(s["gs10"].min()), 2),
        "y10_max": round(float(s["gs10"].max()), 2),
        "y10_first": str(s["gs10"].dropna().index[0].date()),
    }
    # FRED DGS10 교차 확인(1962-01~): Shiller GS10과 월평균 비교
    fr = Path("/home/rakazo/.cache/finance-lab/c0-live/raw/fred_dgs10_20261113.csv")
    if fr.exists():
        f = pd.read_csv(fr)
        col = [c for c in f.columns if c.lower() in ("dgs10", "value")][0]
        dt = [c for c in f.columns if "date" in c.lower()][0]
        f[dt] = pd.to_datetime(f[dt])
        fm = f.set_index(dt)[col].apply(pd.to_numeric, errors="coerce").resample("ME").mean()
        a = fm.loc["1962-01":"2026-08"].dropna()
        b = s["gs10"].reindex(a.index)
        chk["dgs10_vs_gs10_corr"] = round(float(a.corr(b)), 4)
        chk["dgs10_vs_gs10_mean_abs_diff_pp"] = round(float((a - b).abs().mean()), 3)
    print(json.dumps(chk, ensure_ascii=False, indent=1))
    (HERE / "data_check.json").write_text(json.dumps(chk, ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
