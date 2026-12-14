"""r235: r231 강건성 — 다른 산업 분류(12산업 VW, k=3)와 다른 순위 지평(49산업 6개월, k=10)에서도
청산 계좌 + 롱온리 산업 모멘텀 20%가 청산 단독보다 초과 샤프가 높은가.

사전등록 projects/recession/prereg.md ## r235.
기준 B : r = w*x + (1-w)*rf - 0.001*|dw|
결합 S : r = 0.80*w*x + 0.20*ILM + (1-0.80*w-0.20)*rf - 0.001*(|dw_m|+|dw_i|)
f      = SR_ex(S) - SR_ex(B), 1927-12~2026-09, 1,186개월, 창 끝 2026-09
판정: A 두 행 f>0, B p_boot<.025(Holm m=2), C 두 행 반쪽 다>0, D 두 행 MDE80<=0.10
"""
import hashlib
import json
import os
import sys
import zipfile

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
RAW = os.path.join(ROOT, "data", "raw")
OUT = HERE
sys.path.insert(0, os.path.join(ROOT, "pro
… [11247 characters not kept] …
ta_hashes"], ensure_ascii=False))
    print("md5", hashlib.md5(js.encode("utf-8")).hexdigest())
    for k in ("R1", "R2"):
        r = out["rows"][k]
        print(k, "f %.4f p %.4f mde %.4f sr %.4f/%.4f halves %.4f %.4f" % (
            r["f"], r["p"], r["mde80"], r["sr_ex"], r["sr_ex_base"], r["half1"], r["half2"]))


if __name__ == "__main__":
    main()
