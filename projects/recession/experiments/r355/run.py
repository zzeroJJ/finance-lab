"""r355: Cb2 대체 지표 — 기간스프레드+Sahm+청구 모형에 5년 뒤 5년 선도 기대인플레이션(T5YIFR) 특징을 더함.

사전등록 projects/recession/prereg.md ## r355 (커밋 fec4ec54). 공통 엔진 cb2_engine_20261222.run. 시드 355000.
"""
import hashlib
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))
import cb2_engine_20261222 as E

PREREG = "fec4ec54"
SEED = 355000


def features():
    X = E.read_daily_monthly(os.path.join(E.RAW, "t5yifr_fred_1d.csv"), "value")
    x3 = {}
    for m in X:
        if (m - 1) in X and (m - 2) in X:
            x3[m] = float((X[m] + X[m - 1] + X[m - 2]) / 3.0)
    F1 = {m: x3[m] for m in x3}
    F2 = {m: x3[m] - x3[m - 12] for m in x3 if (m - 12) in x3}
    return F1, F2


def main():
    E.run("r355", SEED, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
