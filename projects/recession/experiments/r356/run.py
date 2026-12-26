"""r356: Cb2 대체 지표 — 기간스프레드+Sahm+청구 모형에 개발국 주식(EFA)÷미국 주식(SPY) 상대강도 특징을 더함.

사전등록 projects/recession/prereg.md ## r356 (커밋 fec4ec54). 공통 엔진 cb2_engine_20261222.run. 시드 356000.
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
SEED = 356000


def features():
    efa = E.read_daily_monthly(os.path.join(E.RAW, "intl_equity_etf_20261204", "EFA.csv"), "adjclose")
    spy = E.read_daily_monthly(os.path.join(E.RAW, "spy_yahoo_1d.csv"), "adjclose")
    R = {m: 100.0 * float(np.log(efa[m]) - np.log(spy[m])) for m in efa if m in spy and efa[m] > 0 and spy[m] > 0}
    F1 = {m: R[m] - R[m - 12] for m in R if (m - 12) in R}
    F2 = {}
    for m in R:
        win = [R[m - k] for k in range(0, 12) if (m - k) in R]
        if len(win) == 12:
            F2[m] = R[m] - max(win)
    return F1, F2


def main():
    E.run("r356", SEED, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
