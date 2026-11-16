"""r004 자기검정 (사전등록 §7, 커밋 b8f132a).

1) 위양성: 신호와 같은 발동 횟수를 가진 무작위 월 마스크 1,000개. 각 마스크를 12개월 현금
   블록으로 놓고, 원형 이동 199개로 p_a1을 낸다. p_a1 < .05 비율이 .10 이하여야 한다.
2) 오라클: NBER 고점월의 다음 달부터 12개월 현금. p_a1 < .001이어야 검정력을 인정한다.
"""
import json
from pathlib import Path

import numpy as np

import run_batch as rb

HERE = Path(__file__).resolve().parent
SEED = 20261116
DRAWS = 1000
SHIFTS = 199


def random_mask(n, blocks, rng):
    m = np.ones(n, dtype=np.int8)
    if blocks <= 0:
        return m
    starts = rng.choice(max(1, n - rb.CASH - 1), size=blocks, replace=False)
    for s in starts:
        m[s + 1 : s + 1 + rb.CASH] = 0
    return m


def main():
    months, mi, r_mkt_all, r_rf_all, sig = rb.build_signals()
    rec = rb.usrec()
    out = {"experiment": "r004", "seed": SEED, "draws": DRAWS, "shifts": SHIFTS,
           "false_positive": {}, "oracle": {}}

    for name, f, trig, _ in sig:
        if name not in ("sahm", "t3m"):
            continue
        ok = np.where(~np.isnan(f))[0]
        i0 = int(ok[0])
        n = len(months) - i0
        blocks = int(trig[i0:].sum())
        rng = np.random.default_rng(SEED)
        ps = []
        for k in range(DRAWS):
            m = random_mask(n, blocks, rng)
            _, p = rb.p_circ_sub(m, r_mkt_all[i0:], r_rf_all[i0:], k=SHIFTS, seed=SEED + k)
            ps.append(p)
        out["false_positive"][name] = {
            "n": n,
            "blocks": blocks,
            "rate_p05": round(float(np.mean([p < 0.05 for p in ps])), 4),
            "mean_p": round(float(np.mean(ps)), 4),
        }

    keys = [k for k in months if k >= "1929-01"]
    i0 = mi[keys[0]]
    r_mkt, r_rf = r_mkt_all[i0:], r_rf_all[i0:]
    n = len(r_mkt)
    peaks, prev = [], 0
    for i, k in enumerate(keys):
        cur = rec.get(k, 0)
        if cur == 1 and prev == 0:
            peaks.append(i)
        prev = cur
    mask = np.ones(n, dtype=np.int8)
    for i in peaks:
        mask[i + 1 : i + 1 + rb.CASH] = 0
    obs, nm, nsd, p = rb.p_circ(mask, r_mkt, r_rf)
    out["oracle"] = {
        "first": keys[0],
        "months": n,
        "peaks": len(peaks),
        "cash_share": round(float(1 - mask.mean()), 4),
        "delta_pct": round(obs, 4),
        "null_mean_pct": round(nm, 4),
        "p_a1": round(p, 6),
        "pass": bool(p < 0.001),
    }

    (HERE / "selftest.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
