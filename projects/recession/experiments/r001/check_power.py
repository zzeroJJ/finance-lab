#!/usr/bin/env python3
"""D-0029 δ* 11%p 설계 입력 확인 (사전등록 전).

계산하는 것: 12개월 누적 시장 총수익의 표준편차, 사건 시작일 군집 수(유효 n),
정규·t 근사 MDE, 경험분포 복원추출 몬테카를로 검정력.
계산하지 않는 것: 역전 이후 수익률의 평균·부호(사전등록 커밋 뒤 몫).

검정력 계산의 귀무: 사건 창의 기대값 = 무조건부 평균. 그래서 복원추출 표본의
t는 (표본평균 - 무조건부 평균) / (표본표준편차 / √n) 으로 만든다.

입력: data/raw/F-F_Research_Data_Factors.csv, data/raw/DGS10.csv, data/raw/DTB3.csv
사용: python3 projects/recession/check_power.py
"""
from __future__ import annotations

import csv
import datetime as dt
import random
import statistics as st
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from count_inversions import repo_root, runs, spread_series  # noqa: E402

ROOT = repo_root(HERE)
RAW = ROOT / "data" / "raw"

T_975_15 = 2.131
T_80_15 = 0.866
T_95_15 = 1.753


def load_ff() -> list[tuple[tuple[int, int], float, float]]:
    """(연,월), Mkt-RF, RF (월 퍼센트)."""
    path = RAW / "F-F_Research_Data_Factors.csv"
    rows: list[tuple[tuple[int, int], float, float]] = []
    with path.open(newline="", encoding="utf-8", errors="replace") as fh:
        for row in csv.reader(fh):
            if not row or len(row) < 5:
                continue
            head = row[0].strip()
            if len(head) != 6 or not head.isdigit():
                if rows:
                    break  # 연간 섹션 시작
                continue
            rows.append(((int(head[:4]), int(head[4:])), float(row[1]), float(row[4])))
    return rows


def cum(rows, h: int, mode: str) -> list[tuple[tuple[int, int], float]]:
    """h개월 누적 수익(퍼센트). mode='tot' 총수익(Mkt-RF+RF), 'ex' 초과수익(Mkt-RF)."""
    out = []
    for i in range(len(rows) - h + 1):
        acc = 1.0
        for j in range(i, i + h):
            r = (rows[j][1] + rows[j][2]) if mode == "tot" else rows[j][1]
            acc *= 1.0 + r / 100.0
        out.append((rows[i][0], (acc - 1.0) * 100.0))
    return out


def clusters(starts: list[dt.date], months: int = 12) -> list[dt.date]:
    out: list[dt.date] = []
    for s in sorted(starts):
        if not out:
            out.append(s)
            continue
        prev = out[-1]
        if (s.year - prev.year) * 12 + (s.month - prev.month) >= months:
            out.append(s)
    return out


def power_mc(pool: list[float], n: int, delta: float, reps: int = 6000, seed: int = 20261112) -> float:
    """pool에서 n개 복원추출 + delta, 단측 5% t(15) 검정. 귀무는 pool 평균."""
    rng = random.Random(seed)
    mu0 = st.mean(pool)
    hits = 0
    for _ in range(reps):
        draw = [rng.choice(pool) + delta for _ in range(n)]
        t = (st.mean(draw) - mu0) / (st.stdev(draw) / n ** 0.5)
        if t > T_95_15:
            hits += 1
    return hits / reps


def main() -> int:
    ff = load_ff()
    print(f"French 월별: {len(ff)}행, {ff[0][0]} ~ {ff[-1][0]}")
    for h in (3, 6, 12, 18, 24):
        vals = [v for k, v in cum(ff, h, "tot") if k >= (1954, 7)]
        print(f"  h={h:>2} 총수익 창 n={len(vals)}, σ={st.stdev(vals):.3f}%p, "
              f"단측 MDE(√16)={2.4866 * st.stdev(vals) / 4:.2f}%p")
    for label, since in [("1926-07", (1926, 7)), ("1954-07", (1954, 7))]:
        vals = [v for k, v in cum(ff, 12, "tot") if k >= since]
        print(f"  h=12 창 {label} 이후: n={len(vals)}, σ={st.stdev(vals):.3f}%p")
    vals_ex = [v for k, v in cum(ff, 12, "ex") if k >= (1954, 7)]
    print(f"  h=12 초과수익(Mkt-RF) 1954-07 이후: n={len(vals_ex)}, σ={st.stdev(vals_ex):.3f}%p")

    vals54 = [v for k, v in cum(ff, 12, "tot") if k >= (1954, 7)]
    sigma = st.stdev(vals54)
    obs = spread_series()
    ev = runs(obs, 0)
    starts = [s for s, _, _ in ev]
    cl = clusters(starts)
    print(f"사건(bridge0, 병합 없음): {len(ev)}건, 시작일 12개월 이상 군집: {len(cl)}개")
    print("  군집 시작:", ", ".join(c.strftime("%Y-%m") for c in cl))

    n = len(cl)
    se = sigma / n ** 0.5
    print(f"SE = {sigma:.3f} / √{n} = {se:.3f}%p")
    print(f"MDE 양측(2.802·SE) = {2.802 * se:.2f}%p, 단측(2.487·SE) = {2.4866 * se:.2f}%p")
    print(f"MDE t(15) 양측(2.997·SE) = {2.997 * se:.2f}%p")
    for d in (8.0, 10.0, 11.0, 12.0, 13.0):
        print(f"  MC 검정력 δ={d:.0f}%p: {power_mc(vals54, n, d):.3f}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
