#!/usr/bin/env python3
"""계절성 보드 달력이 astro 마스크 정의와 같은지 확인한다.

finance-lab tools/build_seasonality.py가 만든 knowledge/seasonality/episodes.csv를
astro 코드(e354 masks, e336 calendar_masks, e364의 T7 정의)로 다시 만든 구간과 맞춘다.

사용: uv run --with pandas --with numpy --with python-dateutil python check_board_parity.py
"""
from __future__ import annotations

import csv
import datetime as dt
import importlib.util
import sys
from collections import Counter
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
BOARD = ROOT / "tools" / "build_seasonality.py"
EPISODES = ROOT / "knowledge" / "seasonality" / "episodes.csv"


def imp(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def runs(flags) -> list[tuple[int, int]]:
    out, i = [], 0
    while i < len(flags):
        if flags[i]:
            j = i
            while j + 1 < len(flags) and flags[j + 1]:
                j += 1
            out.append((i, j))
            i = j + 1
        else:
            i += 1
    return out


def astro_episodes(B, boards_path: Path) -> list[tuple[str, str, str, int]]:
    e354 = imp("e354", ROOT / "projects/astro/experiments/e354_new_markets_units/run.py")
    e336 = imp("e336", ROOT / "projects/astro/experiments/e336_calendar_astro_space_audit/run.py")

    days = B.trading_days()
    d = np.array([np.datetime64(x, "D").astype("int64") for x in days])
    M = e354.masks(d, np.zeros(len(d)))
    C = {name: flags for name, flags, _ in e336.calendar_masks(d)}

    x = d.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    M["T7"] = (mo == 7) & (dom <= 5)
    M["WOM1xDOWF"] = C["WOM1xDOWF"]
    M["WOM1xDOWW"] = C["WOM1xDOWW"]
    M["WOM5xDOWW"] = C["WOM5xDOWW"]
    M["FOMC"] = np.array([x_ in B.fomc_dates() for x_ in days])

    names = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "FOMC"]
    out = []
    for name in names:
        for a, b in runs(M[name]):
            if days[b] < B.SHOW_FROM or a == 0:
                continue
            out.append((name, days[a - 1].isoformat(), days[b].isoformat(), b - a + 1))
    return sorted(out, key=lambda t: (t[1], t[0]))


def board_episodes() -> list[tuple[str, str, str, int]]:
    with EPISODES.open(encoding="utf-8", newline="") as f:
        return sorted(
            ((r["mask"], r["entry_date"], r["exit_date"], int(r["n_days"])) for r in csv.DictReader(f)),
            key=lambda t: (t[1], t[0]),
        )


def main() -> int:
    B = imp("build_seasonality", BOARD)
    mine = astro_episodes(B, EPISODES)
    theirs = board_episodes()
    only_mine = sorted(set(mine) - set(theirs))
    only_theirs = sorted(set(theirs) - set(mine))

    print(f"astro {len(mine)}건, 보드 {len(theirs)}건")
    print("마스크별 astro", dict(sorted(Counter(t[0] for t in mine).items())))
    print("마스크별 보드  ", dict(sorted(Counter(t[0] for t in theirs).items())))
    for name, a, b, n in only_mine:
        print(f"  astro에만: {name} {a}~{b} ({n}일)")
    for name, a, b, n in only_theirs:
        print(f"  보드에만:  {name} {a}~{b} ({n}일)")

    ok = not only_mine and not only_theirs and len(mine) == len(theirs)
    print("판정:", "일치" if ok else "불일치")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
