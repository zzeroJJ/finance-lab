"""d004. 관문별 표본 크기와 검정력 — 플라시보 눈금 계산.

신호를 쓰지 않는다. 시장 월수익만으로 "무작위로 같은 노출을 청산한 규칙"의 분포를 만든다.
자료: data/raw/ff_factors_daily.csv (공유 저장소 심볼릭 링크, 1926-07-01~2026-09-30)
실행: python3 d004_power_and_sample.py
"""
import csv
import math
import random
import statistics
from collections import OrderedDict

from pathlib import Path
DAILY = Path(__file__).resolve().parents[3] / "data/raw/ff_factors_daily.csv"
EXPOSURE_CUT = 0.10   # 청산 비중
DRAWS = 4000
SEED = 7


def monthly_total_returns():
    """일별 Mkt-RF + RF를 월 단위로 합산한다(월 총수익 근사)."""
    months = OrderedDict()
    with open(DAILY, newline="") as f:
        for row in csv.reader(f):
            if len(row) > 4 and len(row[0]) == 8 and row[0].isdigit():
                months.setdefault(row[0][:6], []).append(
                    float(row[1]) / 100 + float(row[4]) / 100
                )
    return [sum(v) for v in months.values()], list(months)


def placebo(mon, block, rng):
    """무작위로 EXPOSURE_CUT만큼 청산했을 때 계속 보유 대비 연율 로그수익 차이."""
    n = len(mon)
    t_years = n / 12
    k = int(round(EXPOSURE_CUT * n))
    out = []
    for _ in range(DRAWS):
        s = 0.0
        if block == 1:
            for i in rng.sample(range(n), k):
                s += mon[i]
        else:
            for _ in range(int(round(k / block))):
                st = rng.randrange(0, n - block)
                s += sum(mon[st:st + block])
        out.append(-s / t_years)      # 청산해서 놓친 수익 = 계속 보유 - 규칙
    return statistics.mean(out), statistics.pstdev(out)


def main():
    mon, keys = monthly_total_returns()
    print(f"months={len(mon)}  {keys[0]} ~ {keys[-1]}  T={len(mon)/12:.1f}yr")

    for block in (1, 3, 6):
        mean, sd = placebo(mon, block, random.Random(SEED))
        print(
            f"block={block}mo  mean={mean*100:+.2f}%p/yr  sd={sd*100:.2f}%p  "
            f"MDE(2.8sd)={2.8*sd*100:.2f}%p  z0={abs(mean)/sd:.1f}"
        )

    # (a-2) 없이 (a)만 쓸 때: 계속 보유와 동일한 성과가 통과하는가
    mean, sd = placebo(mon, 1, random.Random(SEED))
    print(f"buy-and-hold와 동일한 규칙의 위치: z={abs(mean)/sd:.2f}  one-sided p={0.5*math.erfc((abs(mean)/sd)/math.sqrt(2)):.4f}")


if __name__ == "__main__":
    main()
