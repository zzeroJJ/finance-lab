"""r343: Cb2 대체 지표 아흔아홉 번째 시험 — Cb2 대체 지표 아흔아홉 번째 시험: 기간스프레드+Sahm+청구 모형에 통화량(M2) 12개월 로그 변화(R1)·3개월 평균 12개월 로그 변화(R2)를 더하면 12개월 내 침체 AUC가 오르는가

사전등록 projects/recession/prereg.md ## r343 (실행 전 커밋). 판정은 A·B·C만(2026-12-20 규칙 변경).
공통 엔진 cb2_engine_20261222.run을 쓴다. 시드 343000.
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

PREREG = "e463c5ec"
RAW = E.RAW


def features():
    m2 = E.read_monthly(os.path.join(RAW, "m2sl_fred_m.csv"), "M2SL")
    F1 = {m: 100.0 * float(np.log(m2[m] / m2[m - 12])) for m in sorted(m2) if (m - 12) in m2}
    ks = sorted(m2)
    avg3 = {}
    for i, k in enumerate(ks):
        if i >= 2 and ks[i - 1] == k - 1 and ks[i - 2] == k - 2:
            avg3[k] = float(np.mean([m2[ks[i - 2]], m2[ks[i - 1]], m2[k]]))
    F2 = {m: 100.0 * float(np.log(avg3[m] / avg3[m - 12])) for m in sorted(avg3) if (m - 12) in avg3}
    return F1, F2


def main():
    E.run("r343", 343000, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
