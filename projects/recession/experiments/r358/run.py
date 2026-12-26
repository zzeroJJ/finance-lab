"""r358: Cb2 대체 지표 — 기간스프레드+Sahm+청구 모형에 시카고 연준 국가활동지수(CFNAI) 특징을 더함.

사전등록 projects/recession/prereg.md ## r358 (커밋 25154cfb). 공통 엔진 cb2_engine_20261222.run. 시드 358000.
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

PREREG = "25154cfb"
SEED = 358000


def features():
    X = E.read_monthly(os.path.join(E.RAW, "fred_cfnai_20261226.csv"), "value")
    M = {}
    for m in X:
        if (m - 1) in X and (m - 2) in X:
            M[m] = float((X[m] + X[m - 1] + X[m - 2]) / 3.0)
    F1 = {m: M[m] for m in M}
    F2 = {m: M[m] - M[m - 12] for m in M if (m - 12) in M}
    return F1, F2


def main():
    E.run("r358", SEED, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
