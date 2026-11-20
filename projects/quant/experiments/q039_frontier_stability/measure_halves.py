"""q039 — 변형 12종의 두 반쪽 계산(H1·H2).

사전등록: projects/quant/prereg.md §q039_frontier_stability (daa7dfb).

q038 측정기를 그대로 쓰고 창만 바꾼다.
- H1 = 2004-01-31~2015-04-30, H2 = 2015-05-31~2026-08-31
- 원 result.json은 q038 측정기의 write_text 가로채기로 보존된다.
"""
from __future__ import annotations

import importlib.util
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
Q38 = EXP / "q038_variant_frontier" / "measure.py"

spec = importlib.util.spec_from_file_location("q038_measure", Q38)
M = importlib.util.module_from_spec(spec)
sys.modules["q038_measure"] = M
spec.loader.exec_module(M)

HALVES = {"H1": ("2004-01-31", "2015-04-30"), "H2": ("2015-05-31", "2026-08-31")}


def main() -> None:
    for tag, (lo, hi) in HALVES.items():
        M.LO_A, M.HI_A = lo, hi
        M.OUT = HERE / f"measured_{tag}"
        M.OUT.mkdir(exist_ok=True)
        for v in M.VARIANTS:
            r = M.measure(v)
            print(json.dumps({"half": tag, **r}, ensure_ascii=False, default=float), flush=True)


if __name__ == "__main__":
    main()
