"""r003 설계 진단 2: 노출 대조 귀무의 눈금(SD, MDE)만 잰다.

관측 마스크의 Δ는 출력하지 않는다. 원형 이동한 마스크의 Δ 분포만 만든다.
- 수익률: data/raw/F-F_Research_Data_Factors.csv 월별, 총수익 = (Mkt-RF + RF)/100.
- 마스크: exposure_check.py와 같은 규칙으로 만든 X별 청산 마스크(0/1).
- 원형 이동: 관측 마스크를 L ∈ {1..n-1}개월 민다. 청산 블록 수·길이가 보존된다.
- Δ = 연율 로그수익(전략) - 연율 로그수익(계속 보유), %p. 비용 편도 10bp.
"""
import json
import math
import statistics
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RAW_DIR = REPO / "data" / "raw"
OUT = Path(__file__).resolve().parent / "placebo_power.json"
CASH_MONTHS = 12
THRESHOLDS = [10, 15, 20]
END = "2026-09"


def monthly_excess_returns():
    """F-F 월별 파일은 머리말이 자유 형식이라 줄 단위로 읽는다.

    각 데이터 줄: yyyymm, Mkt-RF, SMB, HML, RF (단위 %).
    """
    out = {}
    text = (RAW_DIR / "F-F_Research_Data_Factors.csv").read_text(errors="ignore")
    for line in text.splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) != 5 or not parts[0].isdigit() or len(parts[0]) != 6:
            continue
        try:
            mkt = float(parts[1])
            rf = float(parts[4])
        except ValueError:
            continue
        ym = f"{parts[0][:4]}-{parts[0][4:]}"
        out[ym] = ((mkt + rf) / 100.0, rf / 100.0)
    return out


def read_prices():
    import csv as _csv

    last = {}
    with open(RAW_DIR / "sp500_yahoo_1d_20261022.csv", newline="") as f:
        for row in _csv.DictReader(f):
            last[row["Date"][:7]] = float(row["Close"])
    return last


def drawdowns(prices):
    keys = sorted(k for k in prices if k >= "1927-01")
    vals = [prices[k] for k in keys]
    dd = {}
    for i, k in enumerate(keys):
        lo = max(0, i - 11)
        dd[k] = vals[i] / max(vals[lo : i + 1]) - 1.0
    return keys, dd


def mask_for(keys, dd, x, start="1929-01"):
    evalkeys = [k for k in keys if start <= k <= END]
    mask = {k: 1 for k in evalkeys}
    cash_until = None
    for i, k in enumerate(evalkeys):
        if cash_until is not None and i <= cash_until:
            mask[k] = 0
            continue
        if cash_until is not None and i > cash_until:
            cash_until = None
        if dd[k] <= -x / 100.0:
            cash_until = i + CASH_MONTHS
    return evalkeys, mask


def delta(evalkeys, mask, rets, cost=0.0010):
    ls = 0.0
    lb = 0.0
    prev = mask[evalkeys[0]]
    for k in evalkeys:
        m, rf = rets[k]
        e = mask[k]
        r = m if e == 1 else rf
        if e != prev:
            r -= cost
        prev = e
        ls += math.log(1.0 + r)
        lb += math.log(1.0 + m)
    n = len(evalkeys)
    return (ls - lb) / n * 12.0 * 100.0


def main():
    rets = monthly_excess_returns()
    prices = read_prices()
    keys, dd = drawdowns(prices)
    out = []
    for x in THRESHOLDS:
        evalkeys, mask = mask_for(keys, dd, x)
        base = [mask[k] for k in evalkeys]
        n = len(base)
        missing = [k for k in evalkeys if k not in rets]
        if missing:
            raise SystemExit(f"수익률 결측 {len(missing)}개월: {missing[:3]}")
        deltas = []
        for shift in range(1, n):
            shifted = [base[(i + shift) % n] for i in range(n)]
            m2 = dict(zip(evalkeys, shifted))
            deltas.append(delta(evalkeys, m2, rets))
        sd = statistics.stdev(deltas)
        out.append(
            {
                "x": x,
                "n_months": n,
                "shifts": len(deltas),
                "cash_share": round(1 - sum(base) / n, 4),
                "null_mean": round(statistics.mean(deltas), 3),
                "null_sd": round(sd, 3),
                "mde_onesided": round(2.487 * sd, 2),
            }
        )
        print(out[-1])
    OUT.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print("wrote", OUT.name)


if __name__ == "__main__":
    main()
