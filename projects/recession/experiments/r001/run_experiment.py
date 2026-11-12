#!/usr/bin/env python3
"""역전 이후 12개월 시장 총수익 — 사전등록 실행 코드.

사전등록: projects/recession/prereg.md (커밋 7f51e19 이후 실행)
잠근 값: 사건 정의 다리 0일·병합 없음 68건, 창 = 시작월 +1..+12, δ* 11%p, 단측 MDE 2.487·SE,
유효 n = 군집 16, p_main = max(p_boot, p_null), p_M = 36건 정의의 p_main.

사용: python3 projects/recession/run_experiment.py [--selftest]
출력: projects/recession/results.json (숫자), 표준출력(요약표)
"""
from __future__ import annotations

import datetime as dt
import json
import statistics as st
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from check_power import T_95_15, T_975_15, T_80_15, clusters, cum, load_ff  # noqa: E402
from count_inversions import filter_neg_days, merge, repo_root, runs, spread_series  # noqa: E402

ROOT = repo_root(HERE)
SAMPLE_START = (1954, 7)
HORIZONS = (3, 6, 12, 18)
DELTA_STAR_12 = 11.0
SIGMA_12 = 16.667
SEED_BOOT = 20261112
SEED_NULL = 20261113
SEED_SELFTEST = 20261114
B_BOOT = 10_000
B_NULL = 10_000


def month_ord(y: int, m: int) -> int:
    return y * 12 + (m - 1)


def build_series():
    ff = load_ff()
    ords = [month_ord(*k) for k, _, _ in ff]
    tot = np.array([(mr + rf) for _, mr, rf in ff])  # 월 퍼센트
    exc = np.array([mr for _, mr, _ in ff])
    pos = {o: i for i, o in enumerate(ords)}
    return ff, ords, pos, tot, exc


def window_values(pos, series: np.ndarray, start_ords: list[int], h: int) -> list[float]:
    out = []
    for o in start_ords:
        if o not in pos:
            continue
        i = pos[o]
        if i + h > len(series):
            continue
        acc = 1.0
        for j in range(i, i + h):
            acc *= 1.0 + series[j] / 100.0
        out.append((acc - 1.0) * 100.0)
    return out


def dev_start_ords(ff) -> list[int]:
    out = []
    for (y, m), _, _ in ff:
        if (y, m) >= SAMPLE_START:
            out.append(month_ord(y, m))
    return out


def cluster_groups(start_ords: list[int], months: int = 12) -> list[list[int]]:
    """시작월 순서대로 12개월 이상 떨어진 덩어리로 묶는다. 각 덩어리는 인덱스 목록."""
    order = sorted(range(len(start_ords)), key=lambda i: start_ords[i])
    groups: list[list[int]] = []
    last = None
    for i in order:
        o = start_ords[i]
        if last is None or o - last >= months:
            groups.append([i])
            last = o
        else:
            groups[-1].append(i)
    return groups


def cluster_stats(values: np.ndarray, groups: list[list[int]]):
    means = np.array([values[g].mean() for g in groups])
    sizes = np.array([len(g) for g in groups], dtype=float)
    k = len(groups)
    se = means.std(ddof=1) / np.sqrt(k)
    return means, sizes, se


def boot_t(values: np.ndarray, groups: list[list[int]], mu: float, rng: np.random.Generator, b: int):
    """군집 블록 부트스트랩-t. p_boot = #{t* <= t_obs}/b."""
    means, sizes, se_obs = cluster_stats(values, groups)
    mean_obs = float(values.mean())
    k = len(groups)
    t_obs = (mean_obs - mu) / se_obs
    draw = rng.integers(0, k, size=(b, k))
    drawn = means[draw]                       # (b, k)
    mean_b = drawn.mean(axis=1)
    se_b = drawn.std(axis=1, ddof=1) / np.sqrt(k)
    with np.errstate(divide="ignore", invalid="ignore"):
        t_b = (mean_b - mean_obs) / se_b
    t_b = t_b[np.isfinite(t_b)]
    p = float((t_b <= t_obs).mean())
    return {
        "mean_obs": mean_obs,
        "se_obs": float(se_obs),
        "t_obs": float(t_obs),
        "p_boot": p,
        "k": k,
        "cluster_means": [float(x) for x in means],
        "cluster_sizes": [int(x) for x in sizes],
        "df": k - 1,
    }


def shift_null(obs_values: np.ndarray, pos, series: np.ndarray, start_ords: list[int], h: int,
               rng: np.random.Generator, b: int, dev: set[int]):
    """라벨 이동 귀무. 68개 시작월을 한 번에 같은 개월 수만큼 옮긴다."""
    mean_obs = float(obs_values.mean())
    hits = 0
    used = 0
    tries = 0
    while used < b and tries < b * 50:
        tries += 1
        off = int(rng.integers(24, 241)) * (1 if rng.random() < 0.5 else -1)
        shifted = [o + off for o in start_ords]
        if any(o not in dev for o in shifted):
            continue
        vals = window_values(pos, series, shifted, h)
        if len(vals) != len(start_ords):
            continue
        used += 1
        if float(np.mean(vals)) <= mean_obs:
            hits += 1
    return {"p_null": hits / used if used else float("nan"), "shift_draws": used}


def analyze(series, pos, dev, start_ords, h, rng_boot, rng_null, b_boot=B_BOOT, b_null=B_NULL):
    vals = np.array(window_values(pos, series, start_ords, h))
    if len(vals) != len(start_ords):
        raise SystemExit(f"창 결측: h={h}, {len(vals)}/{len(start_ords)}")
    dev_vals = np.array(window_values(pos, series, sorted(dev), h))
    mu = float(dev_vals.mean())
    groups = cluster_groups(start_ords)
    boot = boot_t(vals, groups, mu, rng_boot, b_boot)
    null = shift_null(vals, pos, series, start_ords, h, rng_null, b_null, dev)
    return {
        "h": h,
        "n_events": len(start_ords),
        "n_clusters": len(groups),
        "mean_uncond": mu,
        "mean_event": boot["mean_obs"],
        "diff": boot["mean_obs"] - mu,
        "se": boot["se_obs"],
        "t": boot["t_obs"],
        "p_boot": boot["p_boot"],
        "p_null": null["p_null"],
        "p_main": max(boot["p_boot"], null["p_null"]),
        "sigma_dev": float(dev_vals.std(ddof=1)),
        "n_dev_windows": len(dev_vals),
        "cluster_means": boot["cluster_means"],
        "cluster_sizes": boot["cluster_sizes"],
        "shift_draws": null["shift_draws"],
    }


def holm(pvals: list[float], alpha: float = 0.05):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    m = len(pvals)
    res = []
    for rank, i in enumerate(order):
        thr = alpha / (m - rank)
        res.append((i, pvals[i], thr, pvals[i] <= thr))
    return res


def grade(main, p_m, mde, delta, holm_ok):
    if mde > delta:
        return "미확정", "MDE > δ*"
    if main["diff"] >= 0:
        return "미확정" if main["p_main"] > .10 else "미확정", "부호 불일치"
    if main["p_main"] < .05 and p_m < .10:
        if holm_ok:
            return "WATCH(강) 상한", "PASS 불가(HOLD 0건), WATCH(강) 조건 충족"
        return "WATCH 상한", "PASS 불가(HOLD 0건), WATCH 조건 충족"
    if main["p_main"] > .10:
        return "FAIL", "p_main > .10, MDE ≤ δ*"
    return "미확정", "p_main이 .05~.10 사이 또는 p_M ≥ .10"


def main() -> int:
    ff, ords, pos, tot, exc = build_series()
    dev = set(dev_start_ords(ff))
    obs = spread_series()
    ev = runs(obs, 0)
    starts = [month_ord(s.year, s.month) for s, _, _ in ev]
    starts36 = [month_ord(s.year, s.month) for s, e, n in ev if n >= 3]

    print(f"사건 {len(starts)}건, 36건 정의 {len(starts36)}건, DEV 창 {len(dev)}개")

    rng = np.random.default_rng(SEED_BOOT)
    rng_null = np.random.default_rng(SEED_NULL)

    def win_start(ords: list[int]) -> list[int]:
        return [o + 1 for o in ords]

    def usable(ords: list[int], h: int) -> list[int]:
        return [o for o in ords if o in pos and pos[o] + h <= len(tot)]

    main_res = {}
    for h in HORIZONS:
        r = analyze(tot, pos, dev, usable(win_start(starts), h), h, rng, rng_null)
        main_res[h] = r
        print(f"h={h:>2}: n={r['n_events']}, k={r['n_clusters']}, "
              f"평균={r['mean_event']:.2f}, 무조건부={r['mean_uncond']:.2f}, 차={r['diff']:.2f}, "
              f"SE={r['se']:.2f}, t={r['t']:.2f}, p_boot={r['p_boot']:.4f}, "
              f"p_null={r['p_null']:.4f}, p_main={r['p_main']:.4f}")

    # p_M: 36건 정의의 p_main (h=12)
    r36 = analyze(tot, pos, dev, usable(win_start(starts36), 12), 12, np.random.default_rng(SEED_BOOT + 1),
                  np.random.default_rng(SEED_NULL + 1))
    p_m = r36["p_main"]
    print(f"p_M(36건 정의, h=12) = {p_m:.4f} (n={r36['n_events']}, k={r36['n_clusters']})")

    main12 = main_res[12]
    mde = 2.4866 * main12["se"]
    delta = DELTA_STAR_12
    holm_rows = holm([main_res[h]["p_main"] for h in HORIZONS])
    h12_idx = HORIZONS.index(12)
    holm_ok = next(r[3] for r in holm_rows if r[0] == h12_idx) and main12["p_main"] < .05
    gr, why = grade(main12, p_m, mde, delta, holm_ok)
    print(f"MDE={mde:.2f}%p, δ*={delta}%p, Holm(h=12 유의)={holm_ok} → {gr} ({why})")

    # 강건성 (Holm 밖, 서술용)
    rob = {}
    variants = {
        "bridge21_22": [month_ord(s.year, s.month) for s, _, _ in runs(obs, 21)],
        "bridge21_3d_19": [month_ord(s.year, s.month) for s, e, n in runs(obs, 21) if n >= 3],
        "min3_merge6_10": [
            month_ord(s.year, s.month) for s, e, n in merge(filter_neg_days(runs(obs, 0), 3), 6)
        ],
    }
    for name, st_list in variants.items():
        if st_list is None:
            continue
        rr = analyze(tot, pos, dev, usable(win_start(st_list), 12), 12, np.random.default_rng(SEED_BOOT + 2),
                     np.random.default_rng(SEED_NULL + 2))
        rob[name] = rr
        print(f"  강건성 {name}: n={rr['n_events']}, k={rr['n_clusters']}, "
              f"차={rr['diff']:.2f}, p_main={rr['p_main']:.4f}")
    r_exc = analyze(exc, pos, dev, usable(win_start(starts), 12), 12, np.random.default_rng(SEED_BOOT + 3),
                    np.random.default_rng(SEED_NULL + 3))
    rob["excess_12"] = r_exc
    print(f"  강건성 초과수익(Mkt-RF): 차={r_exc['diff']:.2f}, p_main={r_exc['p_main']:.4f}")

    # 부착 규칙 민감도 (prereg 5절): 사건 시작월 포함, +2개월부터
    for name, off in (("start_included", 0), ("plus2", 2)):
        ords = usable([o + off for o in starts], 12)
        rr = analyze(tot, pos, dev, ords, 12, np.random.default_rng(SEED_BOOT + 4),
                     np.random.default_rng(SEED_NULL + 4))
        rob[name] = rr
        print(f"  강건성 {name}: n={rr['n_events']}, 차={rr['diff']:.2f}, p_main={rr['p_main']:.4f}")

    # 하위 기간 (prereg 5절): 1985-01 이후, 1990-01 이후 사건만
    for name, since in (("since1985", month_ord(1985, 1)), ("since1990", month_ord(1990, 1))):
        ords = usable(win_start([o for o in starts if o >= since]), 12)
        rr = analyze(tot, pos, dev, ords, 12, np.random.default_rng(SEED_BOOT + 5),
                     np.random.default_rng(SEED_NULL + 5))
        rob[name] = rr
        print(f"  강건성 {name}: n={rr['n_events']}, k={rr['n_clusters']}, "
              f"차={rr['diff']:.2f}, p_main={rr['p_main']:.4f}")

    # 표본 1926-07부터 (무조건부 평균도 그 구간에서 다시 계산)
    dev26 = {month_ord(y, m) for (y, m), _, _ in ff if (y, m) >= (1926, 7)}
    rr = analyze(tot, pos, dev26, usable(win_start(starts), 12), 12, np.random.default_rng(SEED_BOOT + 6),
                 np.random.default_rng(SEED_NULL + 6))
    rob["dev1926"] = rr
    print(f"  강건성 dev1926: 창={rr['n_dev_windows']}, 차={rr['diff']:.2f}, p_main={rr['p_main']:.4f}")

    hashes = {}
    for line in (ROOT / "data" / "manifest.yaml").read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line.startswith("- id: "):
            cur = line.split(": ", 1)[1]
        elif line.startswith("sha256: ") and cur in ("fred_dgs10", "dtb3_fred_graphcsv", "ff_factors_monthly"):
            hashes[cur] = "sha256:" + line.split('"')[1]

    out = {
        "experiment": "recession reveal 1 (실험 ID 미발급)",
        "data_hashes": hashes,
        "prereg": "projects/recession/prereg.md",
        "code": "projects/recession/run_experiment.py",
        "seeds": {"boot": SEED_BOOT, "null": SEED_NULL, "selftest": SEED_SELFTEST},
        "definition": "DGS10-DTB3 < 0, bridge 0d, no merge, 68 events",
        "sample": {"dev_start": "1954-07", "dev_windows_h12": main12["n_dev_windows"]},
        "delta_star": delta,
        "mde_one_sided": mde,
        "main_h12": main12,
        "horizons": {str(h): main_res[h] for h in HORIZONS},
        "p_M": p_m,
        "p_M_def": "36건(음수 거래일 3일 이상), h=12, 같은 추정량",
        "holm": [{"h": HORIZONS[i], "p": p, "thr": t, "sig": s} for i, p, t, s in holm_rows],
        "grade": gr,
        "grade_reason": why,
        "robustness": rob,
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print("result.json 기록")
    return 0


if __name__ == "__main__":
    sys.exit(main())
