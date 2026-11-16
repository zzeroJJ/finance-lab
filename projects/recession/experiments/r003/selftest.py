"""r003 자기검정.

1) 위양성: 월별 수익률을 3년 블록으로 복원추출한 합성 경로 200개. 시점 구조가 없으므로
   같은 규칙·같은 원형 이동 전수 귀무에서 p_a1 < .05 비율이 명목 5% 근처여야 한다.
   통과 구간 0.02~0.09 (200회 이항 95% 구간).
2) 검출: 실제 표본에서 청산 블록을 12개월 시장 로그수익이 가장 낮은 창들에 놓은 오라클
   규칙. p_a1 < .001이어야 한다.

사전등록 §7 (커밋 dc63d29). 시드 20261116은 합성 경로와 오라클 배치에만 쓴다.
"""
import json
from pathlib import Path

import numpy as np

from run_ident import (
    CASH_MONTHS,
    PRIMARY_X,
    build_mask,
    delta_matrix,
    drawdown,
    universe,
)

HERE = Path(__file__).resolve().parent
SEED = 20261116
B_PATHS = 200


def p_value_for_mask(mask, r_mkt, r_rf):
    n = len(mask)
    mats = np.empty((n, n), dtype=np.int8)
    mats[0] = mask
    for s in range(1, n):
        mats[s] = np.roll(mask, s)
    deltas = delta_matrix(mats, r_mkt, r_rf)
    obs = deltas[0]
    null = deltas[1:]
    return (1 + int((null >= obs).sum())) / (1 + len(null))


def synthetic_path(rng, r_mkt, r_rf, length):
    n = len(r_mkt)
    blocks = int(np.ceil(length / 36))
    starts = rng.integers(0, n - 36, size=blocks)
    idx = np.concatenate([np.arange(s, s + 36) for s in starts])[:length]
    return r_mkt[idx], r_rf[idx]


def main():
    keys, prices, rets = universe()
    dd = drawdown(keys, prices)
    r_mkt = np.array([rets[k][0] for k in keys])
    r_rf = np.array([rets[k][1] for k in keys])
    n = len(keys)

    # 1) 위양성
    rng = np.random.default_rng(SEED)
    hits = 0
    for _ in range(B_PATHS):
        m, rf = synthetic_path(rng, r_mkt, r_rf, n)
        px = np.cumprod(1.0 + m)
        dd_s = np.empty(n)
        for i in range(n):
            dd_s[i] = px[i] / px[max(0, i - 11) : i + 1].max() - 1.0
        mask = build_mask(dd_s, PRIMARY_X)
        p = p_value_for_mask(mask, m, rf)
        hits += p < 0.05
    fp_rate = hits / B_PATHS

    # 2) 검출: 오라클
    mask_obs = build_mask(dd, PRIMARY_X)
    n_blocks = int((mask_obs == 0).sum() // CASH_MONTHS)
    roll = np.array(
        [np.log1p(r_mkt[i : i + CASH_MONTHS]).sum() for i in range(n - CASH_MONTHS + 1)]
    )
    order = np.argsort(roll)
    chosen = []
    used = np.zeros(n, dtype=bool)
    for i in order:
        if len(chosen) >= n_blocks:
            break
        if used[i : i + CASH_MONTHS].any():
            continue
        chosen.append(int(i))
        used[i : i + CASH_MONTHS] = True
    oracle = np.ones(n, dtype=np.int8)
    for i in chosen:
        oracle[i : i + CASH_MONTHS] = 0
    p_oracle = p_value_for_mask(oracle, r_mkt, r_rf)

    out = {
        "experiment": "r003",
        "prereg_commit": "dc63d29",
        "seed": SEED,
        "false_positive": {
            "paths": B_PATHS,
            "x": PRIMARY_X,
            "rate": round(fp_rate, 4),
            "pass_band": [0.02, 0.09],
            "passed": bool(0.02 <= fp_rate <= 0.09),
        },
        "detection": {
            "oracle_blocks": n_blocks,
            "p_a1": round(p_oracle, 6),
            "threshold": 0.001,
            "passed": bool(p_oracle < 0.001),
        },
    }
    (HERE / "selftest.json").write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
