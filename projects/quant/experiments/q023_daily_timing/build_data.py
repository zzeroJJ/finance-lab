"""q023 입력 점검 — 일별 SPX(^GSPC)와 월별 캐시의 정합을 확인한다.

일별 파일은 저장소에 복사하지 않는다(data/raw는 커밋 제외). 해시와 겹침만 기록한다.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
RAW = REPO / "data" / "raw" / "sp500_yahoo_1d.csv"
MONTH = HERE.parent / "q022_term_spread_product" / "data_monthly.csv"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main() -> None:
    d = pd.read_csv(RAW, usecols=["date", "close"], parse_dates=["date"]).sort_values("date")
    d = d.set_index("date")["close"].astype(float)
    m = pd.read_csv(MONTH, index_col=0, parse_dates=True)
    close_me = d.resample("ME").last()
    pr = close_me.pct_change()
    both = pd.DataFrame({"pr_yahoo": pr, "r_stock": m["r_stock"]}).dropna()
    chk = {
        "daily_rows": int(len(d)),
        "daily_first": str(d.index[0].date()),
        "daily_last": str(d.index[-1].date()),
        "daily_sha256": sha(RAW),
        "avg_trading_days_per_month": round(float(d.groupby(d.index.to_period("M")).size().mean()), 2),
        "months_overlap": int(len(both)),
        "corr_price_vs_total_monthly": round(float(both["pr_yahoo"].corr(both["r_stock"])), 4),
        "note": "r_stock은 총수익, pr_yahoo는 가격수익이라 수준차는 배당분. 상관 0.98 이상이면 정합. 최종 확인은 run.py의 이탈 없는 복원 검증(최대차 0.0005 이하)이다.",
    }
    (HERE / "data_check.json").write_text(json.dumps(chk, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(chk, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
