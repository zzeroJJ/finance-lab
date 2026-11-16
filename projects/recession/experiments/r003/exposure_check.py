"""r003 설계 진단: 청산 마스크의 노출 비중만 센다. 수익률은 계산하지 않는다.

규칙(사전등록 r003 §3-1):
- 월말 t의 낙폭 DD_t = P_t / max(P_{t-11..t}) - 1 (직전 12개월 고점).
- 시장에 있을 때 DD_t <= -X% 이면 t+1월부터 12개월 현금, 그 뒤 자동 재진입(가격 조건 없음).
- 현금 중에는 새 트리거를 세지 않는다. 재진입월 말에 다시 DD <= -X%이면 다음 달 다시 청산.

산출: X별 청산 횟수, 현금 개월 비중, 블록 길이, 왕복 비용(편도 10bp).
"""
import csv
import json
import os
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"
OUT = Path(__file__).resolve().parent / "exposure_check.json"

CASH_MONTHS = 12
THRESHOLDS = [5, 10, 15, 20]


def monthly_closes():
    last = {}
    with open(RAW, newline="") as f:
        for row in csv.DictReader(f):
            d = row["Date"]
            ym = d[:7]
            last[ym] = float(row["Close"])
    keys = sorted(last)
    return [(k, last[k]) for k in keys if k >= "1927-01"]


def drawdown(series):
    dd = {}
    prices = [p for _, p in series]
    keys = [k for k, _ in series]
    for i, k in enumerate(keys):
        lo = max(0, i - 11)
        peak = max(prices[lo : i + 1])
        dd[k] = prices[i] / peak - 1.0
    return keys, dd


def simulate(keys, dd, x, cash_months=CASH_MONTHS):
    start = keys.index("1929-01")
    evalkeys = keys[start:]
    n = len(evalkeys)
    exposure = {k: 1 for k in evalkeys}
    cash_until = None
    exits = []
    for i, k in enumerate(evalkeys):
        if cash_until is not None and i <= cash_until:
            exposure[k] = 0
            continue
        if cash_until is not None and i > cash_until:
            cash_until = None
        if dd[k] <= -x / 100.0:
            exposure[k + "#exit"] = 1
            exits.append(k)
            cash_until = i + cash_months
    cash = sum(1 for k in evalkeys if exposure[k] == 0)
    return {
        "x": x,
        "months": n,
        "exits": len(exits),
        "cash_months": cash,
        "cash_share": round(cash / n, 4),
        "first_exit": exits[0] if exits else None,
        "last_exit": exits[-1] if exits else None,
        "roundtrip_cost_pct_of_capital": round(len(exits) * 0.0020 * 100, 2),
    }


def main():
    series = monthly_closes()
    keys, dd = drawdown(series)
    out = [simulate(keys, dd, x) for x in THRESHOLDS]
    for row in out:
        print(row)
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("wrote", OUT.relative_to(REPO) if OUT.is_relative_to(REPO) else OUT)


if __name__ == "__main__":
    main()
