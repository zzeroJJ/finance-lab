"""q021 입력 구성 — Shiller GS10과 FRED TB3MS로 장단기 금리차를 만든다.

원자료:
- projects/quant/experiments/q013_long_sample_trend/data_monthly.csv (Shiller 월별 + FF 시장 수익)
- data/raw/tb3ms_fred.csv (FRED TB3MS, 3개월 국채 할인율 월평균, 1934-01~2026-10)

FF 자료는 이미 q013 캐시에 들어 있는 시장 수익 계열(Mkt-RF + RF) 하나만 쓴다.
업종·팩터 파일은 쓰지 않는다(YJK 2026-11-17).
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SRC = HERE.parent / "q013_long_sample_trend" / "data_monthly.csv"
TB3 = REPO / "data" / "raw" / "tb3ms_fred.csv"
DGS10 = REPO / "data" / "raw" / "DGS10.csv"
DTB3 = REPO / "data" / "raw" / "DTB3.csv"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def monthly_mean_daily(p: Path, col: str) -> pd.Series:
    d = pd.read_csv(p)
    d["observation_date"] = pd.to_datetime(d["observation_date"])
    s = pd.to_numeric(d.set_index("observation_date")[col], errors="coerce")
    return s.resample("ME").mean().dropna()


def build() -> tuple[pd.DataFrame, dict]:
    base = pd.read_csv(SRC, index_col=0, parse_dates=True).sort_index()
    tb = pd.read_csv(TB3)
    tb["observation_date"] = pd.to_datetime(tb["observation_date"])
    tb["observation_date"] = tb["observation_date"] + pd.offsets.MonthEnd(0)
    tb = tb.set_index("observation_date")["TB3MS"].astype(float)
    # C0의 12개월 SMA 워밍업이 1926-07부터 서도록 1920-01부터 남긴다(금리차는 1934-01부터).
    # 워밍업을 q020과 똑같이 맞춰야 C0 재현이 소수 셋째 자리까지 맞는다.
    d = base.join(tb.rename("tb3ms"), how="left")
    d = d.loc["1920-01-31":]
    d["spread"] = d["gs10"] - d["tb3ms"]

    chk: dict = {
        "rows": int(len(d)),
        "first": str(d.index[0].date()),
        "last": str(d.index[-1].date()),
        "spread_first": str(d["spread"].dropna().index[0].date()),
        "spread_months": int(d["spread"].notna().sum()),
        "spread_min": round(float(d["spread"].min()), 2),
        "spread_max": round(float(d["spread"].max()), 2),
        "tb3ms_sha256": sha(TB3),
        "tb3ms_months": int(tb.notna().sum()),
        "tb3ms_missing_months": int((tb.index[-1].year - tb.index[0].year) * 12
                                     + (tb.index[-1].month - tb.index[0].month) + 1 - len(tb)),
        "src_q013_sha256": sha(SRC),
    }
    # 교차 확인 1: Shiller GS10 대 FRED DGS10 월평균
    g10 = monthly_mean_daily(DGS10, "DGS10")
    a = g10.index.intersection(d.index)
    chk["dgs10_vs_gs10"] = {
        "months": int(len(a)),
        "corr": round(float(g10.loc[a].corr(d["gs10"].loc[a])), 4),
        "mad_pp": round(float((g10.loc[a] - d["gs10"].loc[a]).abs().mean()), 3),
    }
    # 교차 확인 2: TB3MS 대 FRED DTB3 월평균
    b3 = monthly_mean_daily(DTB3, "DTB3")
    b = b3.index.intersection(d.index)
    chk["dtb3_vs_tb3ms"] = {
        "months": int(len(b)),
        "corr": round(float(b3.loc[b].corr(d["tb3ms"].loc[b])), 4),
        "mad_pp": round(float((b3.loc[b] - d["tb3ms"].loc[b]).abs().mean()), 3),
    }
    # 판정 구간
    w = d.loc["1953-01-31":"2026-09-30"]
    chk["judge_window"] = {
        "months": int(len(w)),
        "start": str(w.index[0].date()),
        "end": str(w.index[-1].date()),
        "spread_mean": round(float(w["spread"].mean()), 2),
        "spread_sd": round(float(w["spread"].std(ddof=1)), 2),
        "neg_share": round(float((w["spread"] < 0).mean()), 3),
        "stock_missing": int(w["r_stock"].isna().sum()),
    }
    return d, chk


def main() -> None:
    d, chk = build()
    d.to_csv(HERE / "data_monthly.csv", float_format="%.8f")
    chk["out_sha256"] = sha(HERE / "data_monthly.csv")
    (HERE / "data_check.json").write_text(json.dumps(chk, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(chk, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
