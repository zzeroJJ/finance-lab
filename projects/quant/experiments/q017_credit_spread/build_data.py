"""q017 — 신용 스프레드 코어 입력 조립.

q015 캐시(주식·채권·현금 월별 수익)에 무디스 Baa 수익률(FRED BAA, 1919-01~)을 붙이고
신용 스프레드 = BAA − Shiller GS10(par 10년 근사)를 만든다.
실행: /home/rakazo/venv/bin/python build_data.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAW = REPO / "data" / "raw"
SRC = REPO / "projects" / "quant" / "experiments" / "q015_valuation_regression" / "data_monthly.csv"


def main() -> None:
    d = pd.read_csv(SRC, index_col=0, parse_dates=True)

    baa = pd.read_csv(RAW / "baa_fred.csv", parse_dates=["observation_date"])
    baa = baa.set_index("observation_date")["BAA"]
    baa.index = (baa.index + pd.offsets.MonthEnd(0)).normalize()
    baa = baa[~baa.index.duplicated()].sort_index()

    d = d.join(baa.rename("baa"), how="left")
    d["cspread"] = d["baa"] - d["gs10"]

    # 겹침 점검: 1986-01~ FRED BAA10Y 와 비교
    b10 = pd.read_csv(RAW / "baa10y_fred.csv", parse_dates=["observation_date"])
    b10 = b10.set_index("observation_date")["BAA10Y"].resample("ME").last()
    j = pd.concat([d["cspread"].rename("built"), b10.rename("fred")], axis=1).dropna()
    print("overlap n=%d %s..%s corr=%.4f mean_diff=%.3f mad=%.3f"
          % (len(j), j.index[0].date(), j.index[-1].date(), j.corr().iloc[0, 1],
             (j["built"] - j["fred"]).mean(), (j["built"] - j["fred"]).abs().mean()))

    out = d[["sp_price", "gs10", "cape", "r_stock", "r_bond", "rf", "r_cash", "baa", "cspread"]]
    out.to_csv(HERE / "data_monthly.csv", float_format="%.8f")
    print("wrote", out.shape, out.index[0].date(), out.index[-1].date())
    print("cspread first", out["cspread"].first_valid_index().date(), "n", int(out["cspread"].notna().sum()))
    print("r_stock n", int(out["r_stock"].notna().sum()), "first", out["r_stock"].first_valid_index().date())


if __name__ == "__main__":
    main()
