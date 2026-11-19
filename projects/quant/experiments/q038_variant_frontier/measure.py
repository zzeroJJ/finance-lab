"""q038 — 변형 12개를 2004-01~2026-08 공통 창에서 재계산한다(측정).

사전등록: projects/quant/prereg.md §q038_variant_frontier (4ab4dd9).

각 실험의 run.py를 그대로 불러 LO·HI만 바꾸고, 부트스트랩 반복만 100회로 줄인다.
원 result.json은 덮어쓰지 않는다(json.dump를 가로채 객체만 받는다).
"""
from __future__ import annotations

import importlib.util
import json
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = HERE / "measured"
OUT.mkdir(exist_ok=True)

LO_A, HI_A = "2004-01-31", "2026-08-31"
VARIANTS = [
    "q019_live_overlay", "q020_continuous_trend", "q021_term_spread", "q022_term_spread_product",
    "q023_daily_timing", "q024_ey_leverage", "q025_bond_duration", "q026_real_price_trend",
    "q027_total_return_trend", "q028_partial_exit", "q029_hysteresis", "q030_vol_budget",
]


class Capture:
    """json 모듈 대역: dump는 가로채고 나머지는 원래 모듈로 넘긴다."""

    def __init__(self, real):
        self._real = real
        self.obj = None

    def dump(self, obj, fp=None, **kw):
        self.obj = obj

    def __getattr__(self, name):
        return getattr(self._real, name)


def load_module(path: Path, key: str):
    spec = importlib.util.spec_from_file_location(key, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    spec.loader.exec_module(mod)
    return mod


def measure(name: str) -> dict:
    path = EXP / name / "run.py"
    t0 = time.time()
    mod = load_module(path, "q038_" + name)
    cap = Capture(json)
    mod.json = cap
    mod.LO, mod.HI = LO_A, HI_A
    if hasattr(mod, "BOOT"):
        mod.BOOT = 100
    if hasattr(mod, "BOOT_REPS"):
        mod.BOOT_REPS = 100
    fn = getattr(mod, "main", None) or getattr(mod, "run", None)
    err = None
    try:
        fn()
    except SystemExit:
        pass
    except Exception:
        err = traceback.format_exc(limit=4)
    obj = cap.obj
    if obj is None:
        return {"variant": name, "error": err or "no json.dump captured", "seconds": round(time.time() - t0, 1)}
    judge = getattr(mod, "JUDGE", None)
    cells = obj.get("cells") or {}
    books = obj.get("books") or {}
    rec = {"variant": name, "judge_cell": judge, "seconds": round(time.time() - t0, 1),
           "window": [LO_A, HI_A], "cells": list(cells), "error": err}
    rec["cell"] = cells.get(judge) if judge else None
    rec["c0"] = books.get("C0")
    rec["c0l"] = books.get("C0L")
    rec["books"] = {k: v for k, v in books.items() if k in ("B0", "B1", "C0", "C0L")}
    (OUT / f"{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=float))
    return {k: rec.get(k) for k in ("variant", "judge_cell", "seconds", "error")}


if __name__ == "__main__":
    only = sys.argv[1:] or VARIANTS
    for v in only:
        r = measure(v)
        print(json.dumps(r, ensure_ascii=False, default=float), flush=True)
