"""q038 — 변형 12개를 2004-01~2026-08 공통 창에서 재계산한다(측정).

사전등록: projects/quant/prereg.md §q038_variant_frontier (4ab4dd9).

각 실험의 run.py를 그대로 불러 창만 바꾼다.
- 모듈 전역 LO·HI 교체 + 함수 기본인자(lo=LO, hi=HI) 재바인딩
- 반쪽·부분기간(SPLIT_A·SPLIT_B·SUBS)은 창 A 안으로 재설정(진단값에만 영향)
- 부트스트랩 반복만 100회로 축소(지표에는 안 들어간다)
- 원 result.json은 덮어쓰지 않는다(Path.write_text 가로채기)
"""
from __future__ import annotations

import importlib.util
import json
import pathlib
import sys
import time
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = HERE / "measured"
OUT.mkdir(exist_ok=True)

LO_A, HI_A = "2004-01-31", "2026-08-31"
HALF_A = ("2004-01-31", "2015-04-30")
HALF_B = ("2015-05-31", "2026-08-31")
VARIANTS = [
    "q019_live_overlay", "q020_continuous_trend", "q021_term_spread", "q022_term_spread_product",
    "q023_daily_timing", "q024_ey_leverage", "q025_bond_duration", "q026_real_price_trend",
    "q027_total_return_trend", "q028_partial_exit", "q029_hysteresis", "q030_vol_budget",
]

CAP: dict = {}
_WT = pathlib.Path.write_text


def _wt(self, data, *a, **kw):
    if self.name == "result.json":
        try:
            CAP["obj"] = json.loads(data)
        except Exception:
            CAP["raw"] = str(data)[:500]
        return len(data)
    return _WT(self, data, *a, **kw)


pathlib.Path.write_text = _wt


def patch_defaults(mod, old_lo: str, old_hi: str) -> list:
    changed = []
    for nm, fn in list(vars(mod).items()):
        d = getattr(fn, "__defaults__", None)
        if not d:
            continue
        if getattr(fn, "__module__", None) != mod.__name__:
            continue
        nd = tuple(LO_A if x == old_lo else (HI_A if x == old_hi else x) for x in d)
        if nd != d:
            fn.__defaults__ = nd
            changed.append(nm)
    return changed


def load_module(path: Path, key: str):
    spec = importlib.util.spec_from_file_location(key, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[key] = mod
    spec.loader.exec_module(mod)
    return mod


def measure(name: str) -> dict:
    path = EXP / name / "run.py"
    t0 = time.time()
    CAP.clear()
    mod = None
    changed = []
    try:
        mod = load_module(path, "q038_" + name)
        old_lo, old_hi = getattr(mod, "LO", None), getattr(mod, "HI", None)
        if old_lo and old_hi:
            changed = patch_defaults(mod, old_lo, old_hi)
            mod.LO, mod.HI = LO_A, HI_A
        if hasattr(mod, "SPLIT_A"):
            mod.SPLIT_A = HALF_A
        if hasattr(mod, "SPLIT_B"):
            mod.SPLIT_B = HALF_B
        if hasattr(mod, "SUBS"):
            mod.SUBS = ()
        for attr in ("BOOT", "BOOT_REPS"):
            if hasattr(mod, attr):
                setattr(mod, attr, 100)
        fn = getattr(mod, "main", None) or getattr(mod, "run", None)
        err = None
        try:
            fn()
        except SystemExit:
            pass
        except Exception:
            err = traceback.format_exc(limit=4)
    except Exception:
        err = traceback.format_exc(limit=4)
    obj = CAP.get("obj")
    if obj is None:
        rec = {"variant": name, "error": err or "no result captured", "raw": CAP.get("raw"),
               "seconds": round(time.time() - t0, 1)}
        (OUT / f"{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=float))
        return rec
    judge = getattr(mod, "JUDGE", None) if mod else None
    cells = obj.get("cells") or {}
    books = obj.get("books") or {}
    cell = cells.get(judge) if judge else None
    if cell is None and judge:
        cell = books.get(judge)
    rec = {"variant": name, "judge_cell": judge, "seconds": round(time.time() - t0, 1),
           "window": [LO_A, HI_A], "patched_defaults": changed, "cells": list(cells),
           "books_all": list(books), "error": err,
           "cell": cell, "c0": books.get("C0"), "c0l": books.get("C0L"),
           "books": {k: v for k, v in books.items() if k in ("B0", "B1", "C0", "C0L")}}
    (OUT / f"{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=float))
    return {k: rec.get(k) for k in ("variant", "judge_cell", "seconds", "error")}


if __name__ == "__main__":
    only = sys.argv[1:] or VARIANTS
    for v in only:
        print(json.dumps(measure(v), ensure_ascii=False, default=float), flush=True)
