#!/usr/bin/env python3
"""사전등록 7절 자기검정 + p_boot 정밀 재계산.

1) 위양성: 사건 시작월을 라벨 이동으로 다시 뽑아 p_main < .05 비율을 잰다. 1,000회, 내부 B=1,000.
2) 검출: 같은 방식에 -11%p를 주입해 p_main < .05 비율(검정력)을 잰다. 1,000회, 내부 B=1,000.
3) 정밀도: h=12 주 검정의 p_boot를 B=100,000으로 다시 낸다(같은 추정량, 더 많은 추출).

사용: python3 projects/recession/selftest.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_power import clusters, load_ff  # noqa: E402
from count_inversions import runs, spread_series  # noqa: E402
from run_experiment import (  # noqa: E402
    SEED_BOOT,
    SEED_NULL,
    SEED_SELFTEST,
    SAMPLE_START,
    build_series,
    cluster_groups,
    cluster_stats,
    month_ord,
    window_values,
)

REPS = 1_000
B_INNER = 1_000


def cum_matrix(series: np.ndarray, h: int) -> np.ndarray:
    n = len(series) - h + 1
    out = np.empty(n)
    for i in range(n):
        acc = 1.0
        for j in range(i, i + h):
            acc *= 1.0 + series[j] / 100.0
        out[i] = (acc - 1.0) * 100.0
    return out


def p_of(values: np.ndarray, groups, mu: float, rng, b: int) -> float:
    means, sizes, se_obs = cluster_stats(values, groups)
    mean_obs = float(values.mean())
    t_obs = (mean_obs - mu) / se_obs
    k = len(groups)
    draw = rng.integers(0, k, size=(b, k))
    drawn = means[draw]
    se_b = drawn.std(axis=1, ddof=1) / np.sqrt(k)
    with np.errstate(divide="ignore", invalid="ignore"):
        t_b = (drawn.mean(axis=1) - mean_obs) / se_b
    t_b = t_b[np.isfinite(t_b)]
    return float((t_b <= t_obs).mean())


def main() -> int:
    ff, ords, pos, tot, exc = build_series()
    dev_ords = [month_ord(y, m) for (y, m), _, _ in ff if (y, m) >= SAMPLE_START]
    dev_valid = [o for o in dev_ords if o in pos and pos[o] + 12 <= len(tot)]
    dev_set = set(dev_valid)
    mu = float(np.mean([window_values(pos, tot, [o], 12)[0] for o in dev_valid]))
    v12 = cum_matrix(tot, 12)
    rng = np.random.default_rng(SEED_SELFTEST)

    ev = runs(spread_series(), 0)
    # 창은 사건 시작월 +1부터 12개월(prereg 3-2). 라벨 이동도 창 시작월 기준으로 센다.
    base_starts = [month_ord(s.year, s.month) + 1 for s, _, _ in ev]

    def shifted_values(offset: int) -> np.ndarray | None:
        starts = [o + offset for o in base_starts]
        if any(o not in dev_set for o in starts):
            return None
        return v12[[pos[o] for o in starts]]

    false_pos = 0
    power = 0
    used = 0
    tries = 0
    while used < REPS and tries < REPS * 60:
        tries += 1
        off = int(rng.integers(24, 241)) * (1 if rng.random() < 0.5 else -1)
        vals = shifted_values(off)
        if vals is None:
            continue
        used += 1
        groups = cluster_groups([o + off for o in base_starts])
        se_rng_b = np.random.default_rng(SEED_SELFTEST + used)
        se_rng_n = np.random.default_rng(SEED_SELFTEST + 100_000 + used)
        p_b = p_of(vals, groups, mu, se_rng_b, B_INNER)
        # 라벨 이동 귀무도 내부 B로 근사: 이동값을 다시 뽑아 평균 비교
        hits = 0
        draws = 0
        for _ in range(B_INNER):
            off2 = int(se_rng_n.integers(24, 241)) * (1 if se_rng_n.random() < 0.5 else -1)
            v2 = shifted_values(off2)
            if v2 is None:
                continue
            draws += 1
            if float(v2.mean()) <= float(vals.mean()):
                hits += 1
        p_n = hits / draws if draws else float("nan")
        p_main = max(p_b, p_n)
        false_pos += p_main < .05
        inj = vals - 11.0
        p_b_inj = p_of(inj, groups, mu, np.random.default_rng(SEED_SELFTEST + 2 * used), B_INNER)
        rng_n2 = np.random.default_rng(SEED_SELFTEST + 300_000 + used)
        hits2 = 0
        draws2 = 0
        for _ in range(B_INNER):
            off2 = int(rng_n2.integers(24, 241)) * (1 if rng_n2.random() < 0.5 else -1)
            v2 = shifted_values(off2)
            if v2 is None:
                continue
            draws2 += 1
            if float(v2.mean()) <= float(inj.mean()):
                hits2 += 1
        p_n_inj = hits2 / draws2 if draws2 else float("nan")
        power += max(p_b_inj, p_n_inj) < .05

    print(f"위양성 비율: {false_pos}/{used} = {false_pos / used:.3f} (기준 0.05 ± 0.015)")
    print(f"주입(-11%p) 검출률: {power}/{used} = {power / used:.3f} (기준 ≥ 0.75)")

    # 정밀도: h=12 p_boot, B=100,000
    vals = v12[[pos[o] for o in base_starts]]
    groups = cluster_groups(base_starts)
    means, sizes, se_obs = cluster_stats(vals, groups)
    k = len(groups)
    mean_obs = float(vals.mean())
    t_obs = (mean_obs - mu) / se_obs
    rng_big = np.random.default_rng(SEED_BOOT)
    draw = rng_big.integers(0, k, size=(100_000, k))
    drawn = means[draw]
    se_b = drawn.std(axis=1, ddof=1) / np.sqrt(k)
    t_b = (drawn.mean(axis=1) - mean_obs) / se_b
    t_b = t_b[np.isfinite(t_b)]
    p_boot_big = float((t_b <= t_obs).mean())
    print(f"p_boot(B=100,000) = {p_boot_big:.5f} (Holm 첫 문턱 .01250)")

    out = {
        "reps": used,
        "b_inner": B_INNER,
        "false_positive_rate": false_pos / used,
        "power_minus11": power / used,
        "p_boot_b100k": p_boot_big,
        "seeds": {"selftest": SEED_SELFTEST},
        "mu_dev": mu,
    }
    (HERE / "selftest.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print("selftest.json 기록")
    return 0


if __name__ == "__main__":
    sys.exit(main())
