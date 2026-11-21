"""r022: 이평선10 규칙의 1871~1929 표본 밖 검증 (Shiller 월별, 배당 없음).

사전등록 projects/recession/prereg.md ## r022.
신호·규칙·계좌 회계는 r019 와 같다. 자료만 Shiller 월평균 가격지수 + GS10.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "code"))
sys.path.insert(0, os.path.join(HERE, "..", "r016"))
import lab3 as L  # noqa: E402
import decade as D  # noqa: E402

BLOCK = 36


def run(ser, label):
    f = D.signal(ser["price"])
    w = D.weights(f)
    res = L.judge(ser, w, BLOCK)
    # 서술: 같은 계정으로 전 구간(1871~2026)을 재서 1929 이전과 이후를 나란히 본다(사후 아님, 사전 선언).
    res["label"] = label
    res["n_events"] = len(D.events(f))
    return res, f, w


def main():
    pre = L.shiller_ser(1871 * 12 + 1, 1930 * 12)          # 1871-02 ~ 1929-12
    allser = L.shiller_ser(1871 * 12 + 1, 2026 * 12 + 9)   # 1871-02 ~ 2026-09
    r_pre, _, _ = run(pre, "1871-02~1929-12")
    r_all, _, _ = run(allser, "1871-02~2026-09")
    n_pre = r_pre["n"]
    res = {"experiment": "r022", "primary": r_pre, "shiller_full": r_all,
           "n_pre": n_pre,
           "conditions": r_pre["conditions"], "verdict_script": r_pre["verdict"]}
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=1, ensure_ascii=False)[:2500])


if __name__ == "__main__":
    main()
