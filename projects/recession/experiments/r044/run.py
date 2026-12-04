"""r044: r034 규칙의 10년 블록별 성과 분해 (어디서 벌었는가).

사전등록 projects/recession/prereg.md ## r044.
r034와 같은 계좌를 세 블록(1999-2007, 2008-2015, 2016-2026)으로 나눠 ΔSR을 따로 낸다.
판정: 세 블록 중 최소 ΔSR > 0 이면 '전 구간 고름', 한 블록이라도 <= 0 이면 '구간 의존'.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "code"))

import rcore as C  # noqa: E402

BLOCKS = [((1999, 1), (2007, 12), "1999-2007"),
          ((2008, 1), (2015, 12), "2008-2015"),
          ((2016, 1), (2026, 12), "2016-2026")]

month, q = C.q_series(12)
p = C.pct_rank_prev(q)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rd = C.ret_of(os.path.join(C.SECT, "XLP.csv"))

idx, ym, rma, rds = C.window(month, p, rm, [rd])
w = C.linear()(p[idx - 1])
prev = np.concatenate(([w[0]], w[:-1]))
r_rule = w * rds[0] + (1.0 - w) * rma - C.COST * np.abs(w - prev)
wbar = float(w.mean())
r_cs = wbar * rds[0] + (1.0 - wbar) * rma

rows = {}
for lo, hi, name in BLOCKS:
    sel = np.array([lo <= s <= hi for s in ym])
    rows[name] = {
        "n_months": int(sel.sum()),
        "rule_sr": C.sr(r_rule[sel]),
        "c_star_sr": C.sr(r_cs[sel]),
        "dsr": C.sr(r_rule[sel]) - C.sr(r_cs[sel]),
        "rule_cagr": float(np.prod(1.0 + r_rule[sel] / 100.0) ** (12.0 / sel.sum()) * 100.0 - 100.0),
        "mean_w_def": float(w[sel].mean()),
        "spy_sr": C.sr(rma[sel]),
        "xlf_vol": float(rma[sel].std(ddof=1)),
    }

vals = [v["dsr"] for v in rows.values()]
verdict = "전 구간 고름" if min(vals) > 0 else "구간 의존"

out = {
    "experiment": "r044",
    "window_start": "%04d-%02d" % ym[0],
    "window_end": "%04d-%02d" % ym[-1],
    "n_months": int(len(w)),
    "mean_w_def": wbar,
    "full_dsr": C.sr(r_rule) - C.sr(r_cs),
    "blocks": rows,
    "verdict": verdict,
    "grade": "없음 (분해 진단)",
}
C.save("r044", out)
