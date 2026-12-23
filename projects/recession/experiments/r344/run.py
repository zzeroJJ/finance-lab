"""r344: Cb2 대체 지표 백 번째 시험 — Cb2 대체 지표 백 번째 시험: 기간스프레드+Sahm+청구 모형에 30년 고정 모기지 금리(MORTGAGE30US) 수준(R1)·12개월 차이(R2)를 더하면 12개월 내 침체 AUC가 오르는가

사전등록 projects/recession/prereg.md ## r344 (실행 전 커밋). 판정은 A·B·C만(2026-12-20 규칙 변경).
공통 엔진 cb2_engine_20261222.run을 쓴다. 시드 344000.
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
    mg = E.read_daily_monthly(os.path.join(RAW, "mortgage30us_fred_w.csv"), "MORTGAGE30US")
    F1 = {m: float(v) for m, v in mg.items()}
    F2 = {m: float(mg[m] - mg[m - 12]) for m in sorted(mg) if (m - 12) in mg}
    return F1, F2


def main():
    E.run("r344", 344000, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
