"""q039 — 변형 12종의 두 반쪽 계산(H1·H2).

사전등록: projects/quant/prereg.md §q039_frontier_stability (daa7dfb).

q038 측정기와 같은 방식(각 실험 run.py를 불러 창만 교체, result.json 보존)에
반쪽 창 안에서 다시 반쪽(HALF_A·HALF_B)·부분기간(SUBS)을 잡는 손질을 더한다.
q019는 HALF_A·HALF_B를, q023은 SPLIT_A·SPLIT_B를 쓰기 때문이다.

반쪽 창
- H1 = 2004-01-31~2015-04-30, 그 안의 A·B = 2004-01~2009-08 / 2009-09~2015-04
- H2 = 2015-05-31~2026-08-31, 그 안의 A·B = 2015-05~2020-12 / 2021-01~2026-08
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
Q38 = EXP / "q038_variant_frontier" / "measure.py"

spec = importlib.util.spec_from_file_location("q038_measure", Q38)
M = importlib.util.module_from_spec(spec)
sys.modules["q038_measure"] = M
spec.loader.exec_module(M)

HALVES = {
    "H1": ("2004-01-31", "2015-04-30", ("2004-01-31", "2009-08-31"), ("2009-09-30", "2015-04-30")),
    "H2": ("2015-05-31", "2026-08-31", ("2015-05-31", "2020-12-31"), ("2021-01-31", "2026-08-31")),
}


def measure(name: str, lo: str, hi: str, sub_a: tuple, sub_b: tuple, out: Path) -> dict:
    path = EXP / name / "run.py"
    t0 = time.time()
    M.CAP.clear()
    mod = None
    changed = []
    err = None
    try:
        mod = M.load_module(path, "q039_" + name)
        old_lo, old_hi = getattr(mod, "LO", None), getattr(mod, "HI", None)
        if old_lo and old_hi:
            changed = M.patch_defaults(mod, old_lo, old_hi)
            mod.LO, mod.HI = lo, hi
        for a, b in (("SPLIT_A", "SPLIT_B"), ("HALF_A", "HALF_B")):
            if hasattr(mod, a) and hasattr(mod, b):
                setattr(mod, a, sub_a)
                setattr(mod, b, sub_b)
        if hasattr(mod, "SUBS"):
            mod.SUBS = ()
        for attr in ("BOOT", "BOOT_REPS"):
            if hasattr(mod, attr):
                setattr(mod, attr, 100)
        fn = getattr(mod, "main", None) or getattr(mod, "run", None)
        try:
            fn()
        except SystemExit:
            pass
        except Exception:
            err = traceback.format_exc(limit=4)
    except Exception:
        err = traceback.format_exc(limit=4)

    obj = M.CAP.get("obj")
    judge = getattr(mod, "JUDGE", None) if mod else None
    cells = (obj or {}).get("cells") or {}
    books = (obj or {}).get("books") or {}
    cell = cells.get(judge) if judge else None
    if cell is None and judge:
        cell = books.get(judge)
    rec = {"variant": name, "judge_cell": judge, "seconds": round(time.time() - t0, 1),
           "window": [lo, hi], "patched_defaults": changed, "error": err,
           "cell": cell, "c0": books.get("C0"), "c0l": books.get("C0L"),
           "books": {k: v for k, v in books.items() if k in ("B0", "B1", "C0", "C0L")}}
    out.mkdir(exist_ok=True)
    (out / f"{name}.json").write_text(json.dumps(rec, ensure_ascii=False, indent=1, default=float),
                                      encoding="utf-8")
    return {"variant": name, "judge_cell": judge, "months": (cell or {}).get("months"),
            "error": bool(err), "seconds": rec["seconds"]}


def main() -> None:
    for tag, (lo, hi, a, b) in HALVES.items():
        out = HERE / f"measured_{tag}"
        for v in M.VARIANTS:
            print(json.dumps({"half": tag, **measure(v, lo, hi, a, b, out)},
                             ensure_ascii=False, default=float), flush=True)


if __name__ == "__main__":
    main()
