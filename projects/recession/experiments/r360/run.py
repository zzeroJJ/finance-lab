"""r360: Cb2 대체 지표 — 기간스프레드+Sahm+청구 모형에 내구재 신규주문(DGORDER) 특징을 더함.

사전등록 projects/recession/prereg.md ## r360 (커밋 25154cfb). 공통 엔진 cb2_engine_20261222.run. 시드 360000.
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
SEED = 360000


def features():
    X = E.read_monthly(os.path.join(E.RAW, "fred_dgorder_20261226.csv"), "value")
    F1 = {m: 100.0 * float(np.log(X[m] / X[m - 12])) for m in X if (m - 12) in X and X[m] > 0 and X[m - 12] > 0}
    F2 = {}
    for m in X:
        win = [X[m - k] for k in range(0, 13) if (m - k) in X]
        if len(win) == 13 and max(win) > 0 and X[m] > 0:
            F2[m] = 100.0 * float(np.log(X[m] / max(win)))
    return F1, F2


def main():
    E.run("r360", SEED, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
