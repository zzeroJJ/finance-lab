"""r035: 방어 다리 4종 교체 (XLP XLV XLU XLB, Holm).

사전등록 projects/recession/prereg.md ## r035.
공통 규약은 projects/recession/code/rcore.py (r034와 같은 계좌·대조·판정).
주 결과는 XLP 다리이고, 네 다리에 Holm을 걸어 가족 수 4를 처리한다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402

LEGS = ["XLP", "XLV", "XLU", "XLB"]

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))

res = {}
for lg in LEGS:
    rdl = C.ret_of(os.path.join(C.SECT, lg + ".csv"))
    ii, yymm, mm, dd = C.window(month, p, rm, [rdl])
    res[lg] = C.evaluate(ii, yymm, mm, dd, p, C.linear(), seed=350000 + len(lg))

ps = sorted((res[lg]["boot"]["p"], lg) for lg in LEGS)
m = len(LEGS)
holm = {}
for k, (pv, lg) in enumerate(ps, start=1):
    holm[lg] = (m - k + 1) * pv

out = {
    "experiment": "r035",
    "window_start": res["XLP"]["window_start"],
    "window_end": res["XLP"]["window_end"],
    "n_months": res["XLP"]["n_months"],
    "primary_leg": "XLP",
    "dsr": res["XLP"]["dsr"],
    "boot": res["XLP"]["boot"],
    "halves_dsr": res["XLP"]["halves_dsr"],
    "conditions": res["XLP"]["conditions"],
    "verdict": res["XLP"]["verdict"],
    "family": {
        "size": m,
        "legs": {lg: {"dsr": res[lg]["dsr"], "boot_p": res[lg]["boot"]["p"],
                      "halves": res[lg]["halves_dsr"], "verdict": res[lg]["verdict"],
                      "sr": res[lg]["rule"]["sr"], "cagr": res[lg]["rule"]["cagr"],
                      "mdd": res[lg]["rule"]["mdd"],
                      "c_star_sr": res[lg]["c_star"]["sr"]} for lg in LEGS},
        "holm": holm,
        "holm_pass": sorted(lg for lg, v in holm.items() if v < .05),
    },
}
C.save("r035", out)
