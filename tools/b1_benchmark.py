#!/usr/bin/env python3
"""바이앤홀드 기준선 B0·B1 계산기 (D-0054, D-0055).

정본 규칙은 AGENTS.md §7과 protocol/prereg-template.md §3에 있다. 이 파일은 그 규칙을
한 가지 구현으로 고정해 봇마다 다른 숫자가 나오는 것을 막는다.

규칙
  B0 = sp500_tr_yahoo_1d 100%
  B1 = sp500_tr_yahoo_1d 60% + ief_yahoo_1d 40%, 월간 리밸런스
  - 두 계열 모두 adjclose(총수익)
  - 리밸런스일은 그 달에 두 계열이 모두 있는 첫 거래일
  - 거래비용 5bp를 회전분에 한 번만 문다: cost = 0.0005 * (|w_s-0.6| + |w_b-0.4|)
    시작 매수도 같은 규칙으로 100% 회전에 5bp를 문다
  - 연율화는 거래일 252일 기준: years = (n-1)/252
  - MDD는 일별 경로의 고점 대비 최대 낙폭

사용
  /home/rakazo/venv/bin/python tools/b1_benchmark.py
  /home/rakazo/venv/bin/python tools/b1_benchmark.py --start 2004-01-02 --json
"""
import argparse
import csv
import json
import os
import sys

RAW = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "raw")
SPX = "sp500_tr_yahoo_1d.csv"
IEF = "ief_yahoo_1d.csv"
COST = 0.0005
W = 0.6


def load(name, end=None):
    rows = {}
    path = os.path.join(RAW, name)
    with open(path, newline="", encoding="utf-8") as handle:
        for rec in csv.DictReader(handle):
            day = rec["date"]
            if end and day > end:
                continue
            try:
                rows[day] = float(rec["adjclose"])
            except (TypeError, ValueError):
                continue
    return rows


def stats(values):
    years = (len(values) - 1) / 252.0
    cagr = values[-1] ** (1.0 / years) - 1.0
    peak = values[0]
    mdd = 0.0
    for v in values:
        if v > peak:
            peak = v
        mdd = min(mdd, v / peak - 1.0)
    return {
        "days": len(values),
        "years": years,
        "cagr_pct": cagr * 100.0,
        "mdd_pct": mdd * 100.0,
        "total_return_pct": (values[-1] - 1.0) * 100.0,
    }


def run_b0(days, spx):
    values = [1.0]
    prev = days[0]
    for day in days[1:]:
        values.append(values[-1] * spx[day] / spx[prev])
        prev = day
    return stats(values)


def run_b1(days, spx, ief, rebalance="first"):
    by_month = {}
    for day in days:
        by_month.setdefault(day[:7], []).append(day)
    reb = set()
    for chunk in by_month.values():
        reb.add(chunk[0] if rebalance == "first" else chunk[-1])

    value = 1.0 * (1.0 - COST)
    values = [value]
    weight = W
    prev = days[0]
    if days[0] in reb:
        weight = W
    for day in days[1:]:
        ws_val = value * weight * spx[day] / spx[prev]
        wb_val = value * (1.0 - weight) * ief[day] / ief[prev]
        value = ws_val + wb_val
        weight = ws_val / value
        if day in reb:
            turnover = abs(weight - W) + abs((1.0 - weight) - (1.0 - W))
            value *= 1.0 - COST * turnover
            weight = W
        values.append(value)
        prev = day
    return stats(values)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", default=None)
    ap.add_argument("--end", default=None)
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    spx = load(SPX, args.end)
    ief = load(IEF, args.end)
    days = sorted(set(spx) & set(ief))
    if args.start:
        days = [d for d in days if d >= args.start]
    if len(days) < 300:
        sys.exit("공통 거래일이 %d일뿐이다. 구간을 확인하라." % len(days))

    out = {
        "window": [days[0], days[-1]],
        "cost_bp_per_unit_turnover": COST * 1e4,
        "b0": run_b0(days, spx),
        "b1_first_trading_day": run_b1(days, spx, ief, "first"),
        "b1_last_trading_day": run_b1(days, spx, ief, "last"),
    }
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    print("구간 %s ~ %s (%d거래일)" % (days[0], days[-1], len(days)))
    print("B0  SPX TR 100%%              CAGR %.2f%%  MDD %.2f%%" % (out["b0"]["cagr_pct"], out["b0"]["mdd_pct"]))
    a = out["b1_first_trading_day"]
    b = out["b1_last_trading_day"]
    print("B1  60/40 월초 리밸런스(정본) CAGR %.2f%%  MDD %.2f%%" % (a["cagr_pct"], a["mdd_pct"]))
    print("B1  60/40 월말 리밸런스(참고) CAGR %.2f%%  MDD %.2f%%" % (b["cagr_pct"], b["mdd_pct"]))
    print("월말은 정본이 아니다. 두 값의 폭이 규칙이 정하지 않은 부분의 크기다.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
