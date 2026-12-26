"""r352: Cb2 대체 지표 — 기간스프레드+Sahm+청구 모형에 캐나다달러·달러(DEXCAUS) 특징을 더함.

사전등록 projects/recession/prereg.md ## r352 (커밋 fec4ec54). 공통 엔진 cb2_engine_20261222.run. 시드 352000.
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
SEED = 352000


def features():
    P = E.read_daily_monthly(os.path.join(E.RAW, "dexcaus_fred_1d.csv"), "DEXCAUS")
    F1 = {m: 100.0 * float(np.log(P[m] / P[m - 12])) for m in P if (m - 12) in P and P[m] > 0 and P[m - 12] > 0}
    F2 = {}
    for m in P:
        win = [P[m - k] for k in range(0, 13) if (m - k) in P]
        if len(win) == 13 and max(win) > 0 and P[m] > 0:
            F2[m] = 100.0 * float(np.log(P[m] / max(win)))
    return F1, F2


def main():
    E.run("r352", SEED, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
