#!/usr/bin/env python3
"""역전 사건 세는 코드 (D-0029 확정용).

입력: data/raw/DGS10.csv, data/raw/DTB3.csv (FRED 그래프 CSV, 커밋하지 않음).
출력: 정의별 사건 수와 시작월. 자산 수익은 읽지 않는다(사전등록 전 금지).

정의
- 관측일: 두 계열 모두 값이 있는 날. 스프레드 = DGS10 - DTB3.
- 구간: 스프레드 < 0 인 관측이 이어지는 구간. 중간에 비음수 관측이 끼면
  '다리(bridge)가 끊긴 것'으로 보고, 끊긴 자리에서 다음 음수 관측까지의
  역일(calendar day) 간격이 bridge_days 이하일 때만 같은 구간으로 잇는다.
  bridge_days=0 이면 비음수 관측이 하나라도 끼는 순간 구간이 끝난다.
- 최소 음수 거래일 수 min_neg_days 미만인 구간은 버린다(0이면 안 버림).
- 병합 merge_months: 앞 구간 종료 뒤 그 개월 안에 다음 구간이 시작하면
  같은 사건으로 묶는다(0이면 병합 없음).

사용: python3 projects/recession/count_inversions.py
"""
from __future__ import annotations

import csv
import datetime as dt
import sys
from pathlib import Path

def repo_root(start: Path) -> Path:
    """`data/manifest.yaml`이 있는 저장소 루트를 위로 거슬러 찾는다.

    실험 코드를 projects/<project>/에서 experiments/<id>/로 옮겨도 자료 경로가 유지된다.
    못 찾으면 이전 배치(projects/<project>/) 기준으로 되돌린다.
    """
    for cand in (start, *start.parents):
        if (cand / "data" / "manifest.yaml").is_file():
            return cand
    return start.parents[2]


ROOT = repo_root(Path(__file__).resolve().parent)
RAW = ROOT / "data" / "raw"


def load_fred(name: str) -> dict[dt.date, float]:
    path = RAW / f"{name}.csv"
    out: dict[dt.date, float] = {}
    with path.open(newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        date_col = reader.fieldnames[0]
        val_col = reader.fieldnames[1]
        for row in reader:
            raw = (row[val_col] or "").strip()
            if raw in {"", "."}:
                continue
            out[dt.date.fromisoformat(row[date_col].strip())] = float(raw)
    return out


def spread_series() -> list[tuple[dt.date, float]]:
    long_ = load_fred("DGS10")
    short = load_fred("DTB3")
    days = sorted(set(long_) & set(short))
    return [(d, long_[d] - short[d]) for d in days]


def runs(obs: list[tuple[dt.date, float]], bridge_days: int) -> list[tuple[dt.date, dt.date, int]]:
    """(start, end, 음수 관측 수) 목록."""
    out: list[tuple[dt.date, dt.date, int]] = []
    cur_start: dt.date | None = None
    cur_end: dt.date | None = None
    last_neg: dt.date | None = None
    neg_days = 0
    saw_nonneg = False
    for day, value in obs:
        if value < 0:
            if cur_start is None:
                cur_start, cur_end, neg_days = day, day, 1
            else:
                gap = (day - last_neg).days
                if saw_nonneg and gap > bridge_days:
                    out.append((cur_start, cur_end, neg_days))
                    cur_start, cur_end, neg_days = day, day, 1
                else:
                    cur_end = day
                    neg_days += 1
            last_neg = day
            saw_nonneg = False
        else:
            if cur_start is not None:
                saw_nonneg = True
    if cur_start is not None:
        out.append((cur_start, cur_end, neg_days))
    return out


def add_months(day: dt.date, months: int) -> dt.date:
    y, m = divmod(day.month - 1 + months, 12)
    return dt.date(day.year + y, m + 1, min(day.day, 28))


def filter_neg_days(items, min_neg_days: int):
    return [r for r in items if r[2] >= min_neg_days]


def merge(items, merge_months: int):
    if not items or merge_months <= 0:
        return items
    merged = [items[0]]
    for start, end, n in items[1:]:
        p_start, p_end, p_n = merged[-1]
        if start <= add_months(p_end, merge_months):
            merged[-1] = (p_start, max(p_end, end), p_n + n)
        else:
            merged.append((start, end, n))
    return merged


def main() -> int:
    obs = spread_series()
    print(f"관측일 교집합: {len(obs)}일, {obs[0][0]} ~ {obs[-1][0]}")
    print()
    header = f"{'bridge':>6} {'min_neg':>7} {'merge_m':>7} {'n':>3}  시작월"
    print(header)
    print("-" * len(header))
    results = {}
    for bridge in (0, 21):
        for min_neg in (0, 3):
            for merge_m in (0, 6):
                items = merge(filter_neg_days(runs(obs, bridge), min_neg), merge_m)
                starts = ", ".join(s.strftime("%Y-%m") for s, _, _ in items)
                print(f"{bridge:>6} {min_neg:>7} {merge_m:>7} {len(items):>3}  {starts}")
                results[(bridge, min_neg, merge_m)] = items
    print()
    for key in [(0, 3, 6), (21, 3, 6), (0, 0, 0)]:
        items = results[key]
        print(f"bridge={key[0]} min_neg={key[1]} merge={key[2]}: {len(items)}건")
        for s, e, n in items:
            print(f"  {s} ~ {e}  음수관측 {n}일")
    return 0


if __name__ == "__main__":
    sys.exit(main())
