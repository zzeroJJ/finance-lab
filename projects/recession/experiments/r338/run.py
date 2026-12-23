"""r338: Cb2 대체 지표 아흔네 번째 시험 — Cb2 대체 지표 아흔네 번째 시험: 기간스프레드+Sahm+청구 모형에 컴퓨터하드웨어(Fama-French 49업종 Hardw) 상대강도 12개월 합(R1)·3개월 합(R2)을 더하면 12개월 내 침체 AUC가 오르는가

사전등록 projects/recession/prereg.md ## r338 (실행 전 커밋). 판정은 A·B·C만(2026-12-20 규칙 변경).
공통 엔진 cb2_engine_20261222.run을 쓴다. 시드 338000.
"""
import csv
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


def read_french(col):
    rows = list(csv.DictReader(open(os.path.join(RAW, "french_49_industry_monthly.csv"), encoding="utf-8")))
    d = {}
    for r in rows:
        if r[col].strip() == "":
            continue
        m = E.key(r["month"])
        sec = float(r[col])
        allv = [float(r[c]) for c in r if c != "month" and r[c].strip() != ""]
        d[m] = float(np.log(1 + sec / 100.0) - np.log(1 + np.mean(allv) / 100.0))
    return d


def features():
    dd = read_french("Hardw")
    F1 = {m: float(sum(dd[m - k] for k in range(12))) for m in sorted(dd) if all((m - k) in dd for k in range(12))}
    F2 = {m: float(sum(dd[m - k] for k in range(3))) for m in sorted(dd) if all((m - k) in dd for k in range(3))}
    return F1, F2


def main():
    E.run("r338", 338000, features, HERE)
    p = os.path.join(HERE, "result.json")
    d = json.load(open(p, encoding="utf-8"))
    d["prereg"] = PREREG
    js = json.dumps(d, ensure_ascii=False, indent=1, default=float)
    open(p, "w", encoding="utf-8").write(js)
    print("final md5", hashlib.md5(js.encode()).hexdigest())


if __name__ == "__main__":
    main()
