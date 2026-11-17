"""q016 입력 구성 — 월별 VRP 신호 + 월별 수익 캐시.

원자료(저장소에 넣지 않음, data/raw/):
- shiller_ie_data_monthly.csv : sp_price, cpi, gs10, cape (월별)
- F-F_Research_Data_Factors.csv : Mkt-RF, RF (월별, 202609까지)
- cboe_vix_history.csv : VIX 일별 종가 (1990-01-02~)
- sp500_yahoo_1d.csv : ^GSPC 일별 종가 (실현분산용)

만드는 것: data_signal.csv (월별)
- r_stock, r_bond, r_cash, rf, sp_price, gs10, cape : q013 build_data.py와 같은 식
- vix : 월 마지막 S&P500 거래일의 VIX 종가
- rv21, rv63 : 직전 21·63거래일 연율 실현분산 (Σr² × 252/창)
- vrp21 = (vix/100)² − rv21, vrp63 = (vix/100)² − rv63
- rv_next : 다음 달 실현분산 (예측력 진단용)
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAW = REPO / "data/raw"


def load_shiller() -> pd.DataFrame:
    d = pd.read_csv(RAW / "shiller_ie_data_monthly.csv")
    d["D"] = pd.to_datetime(d["month"] + "-01") + pd.offsets.MonthEnd(0)
    d = d.set_index("D").sort_index()
    d = d[~d.index.duplicated(keep="last")]
    return d[["sp_price", "cpi", "gs10", "cape"]].astype(float)


def load_ff() -> pd.DataFrame:
    raw = pd.read_csv(RAW / "F-F_Research_Data_Factors.csv", skiprows=3, engine="python")
    raw.columns = ["ym", "mkt_rf", "smb", "hml", "rf"]
    raw["ym"] = raw["ym"].astype(str).str.strip()
    raw = raw[raw["ym"].str.fullmatch(r"\d{6}")]
    out = raw[["mkt_rf", "rf"]].astype(float)
    out.index = pd.DatetimeIndex(pd.to_datetime(raw["ym"], format="%Y%m") + pd.offsets.MonthEnd(0))
    return out[~out.index.duplicated(keep="last")]


def load_daily() -> tuple[pd.Series, pd.Series]:
    sp = pd.read_csv(RAW / "sp500_yahoo_1d.csv", parse_dates=["date"]).set_index("date").sort_index()
    sp = sp[~sp.index.duplicated(keep="last")]["close"].astype(float)
    vx = pd.read_csv(RAW / "cboe_vix_history.csv")
    vx["DATE"] = pd.to_datetime(vx["DATE"], format="%m/%d/%Y")
    vx = vx.set_index("DATE")["CLOSE"].astype(float).sort_index()
    vx = vx[~vx.index.duplicated(keep="last")]
    return sp, vx


def main() -> None:
    sh = load_shiller()
    ff = load_ff()
    s = sh.join(ff, how="left")
    y = s["gs10"]
    dmod = (1.0 - (1.0 + y / 100.0) ** -10) / (y / 100.0)
    s["dmod"] = dmod
    s["dy10"] = y.diff()
    s["r_bond"] = y.shift(1) / 1200.0 - dmod.shift(1) * s["dy10"] / 100.0
    s["r_stock"] = (s["mkt_rf"] + s["rf"]) / 100.0
    s["r_cash"] = s["rf"] / 100.0

    sp, vx = load_daily()
    sp = sp.loc["1989-12-01":]
    r = np.log(sp).diff()
    # VIX를 S&P500 거래일 달력으로 절단하고 결측은 직전 값
    vix_on_spx = vx.reindex(sp.index).ffill()
    filled = int((vx.reindex(sp.index).isna()).sum())
    rv = {}
    for w in (21, 63):
        rv[w] = r.pow(2).rolling(w).sum() / (w / 252.0)
    daily = pd.DataFrame({"vix": vix_on_spx, "rv21": rv[21], "rv63": rv[63]})
    # 월 마지막 S&P500 거래일
    key = daily.index.to_period("M")
    me = daily.groupby(key).tail(1)
    me.index = me.index.to_period("M")
    me = me[~me.index.duplicated(keep="last")]
    me["rv_next"] = r.pow(2).groupby(r.index.to_period("M")).sum().div(
        r.pow(2).groupby(r.index.to_period("M")).count()).mul(252.0).shift(-1).reindex(me.index).values
    me["vix_p"] = me["vix"] / 100.0
    me["vrp21"] = me["vix_p"] ** 2 - me["rv21"]
    me["vrp63"] = me["vix_p"] ** 2 - me["rv63"]
    me = me[["vix", "rv21", "rv63", "vrp21", "vrp63", "rv_next"]]

    s.index = s.index.to_period("M")
    s = s.join(me, how="left")
    s.index = s.index.to_timestamp(how="end").normalize()
    s.to_csv(HERE / "data_signal.csv", float_format="%.10f")

    v = s["vrp21"].dropna()
    chk = {
        "rows": int(len(s)),
        "first": str(s.index[0].date()),
        "last": str(s.index[-1].date()),
        "stock_first": str(s["r_stock"].dropna().index[0].date()),
        "stock_last": str(s["r_stock"].dropna().index[-1].date()),
        "vix_first": str(s["vix"].dropna().index[0].date()),
        "vix_last": str(s["vix"].dropna().index[-1].date()),
        "vix_months": int(s["vix"].notna().sum()),
        "vix_days_filled_on_spx_calendar": filled,
        "vix_extra_dates_dropped": int((~vx.index.isin(sp.index)).sum()),
        "vrp21_mean": round(float(v.mean()), 5),
        "vrp21_sd": round(float(v.std(ddof=1)), 5),
        "vrp21_first": str(v.index[0].date()),
        "vrp21_q05": round(float(v.quantile(0.05)), 5),
        "vrp21_q95": round(float(v.quantile(0.95)), 5),
        "vrp21_corr_vix": round(float(s["vix"].corr(s["rv21"])), 4),
        "stock_cagr_1992_2026_08": round(float(((1 + s.loc["1992-01":"2026-08", "r_stock"]).prod()
                                                 ** (12 / len(s.loc["1992-01":"2026-08", "r_stock"])) - 1) * 100), 2),
    }
    (HERE / "data_check.json").write_text(json.dumps(chk, ensure_ascii=False, indent=2))
    print(json.dumps(chk, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
