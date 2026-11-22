"""r026: 이평선10 규칙 대 정적 노출 대조 — 기계적 몫 검사.

사전등록 projects/recession/prereg.md ## r026.
질문: 규칙의 우위가 "덜 들고 있기"의 기계적 몫인가, 시점 정보인가.
대조 1: c* = 표본 평균 노출(규칙과 같은 평균 노출을 상시 유지)
대조 2: c** = 규칙의 최대낙폭과 같은 낙폭을 내는 상시 노출
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "r016"))
import decade as D  # noqa: E402

BLOCK = 120
BLOCK_ALT = (36, 60)
BOOT = 2000
SEED = 261123


def stats(ser, w, idx, cost=D.COST):
    r = D.rseries(ser, w, idx, cost)
    return {"sr": D.sharpe(r), "cagr": D.cagr(r), "mdd": D.mdd(r),
            "vol": float(r.std(ddof=1))}


def cagr_boot(r1, r2, block, reps, seed):
    """짝지은 블록 부트스트랩: CAGR(r1) - CAGR(r2) 분포(%p)."""
    l1 = np.log1p(r1 / 100.0)
    l2 = np.log1p(r2 / 100.0)
    n = len(l1)
    nb = int(np.ceil(n / block))
    s1, s2, cnt = [], [], []
    for k in range(nb):
        lo, hi = k * block, min((k + 1) * block, n)
        s1.append(l1[lo:hi].sum())
        s2.append(l2[lo:hi].sum())
        cnt.append(hi - lo)
    s1, s2, cnt = np.array(s1), np.array(s2), np.array(cnt)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, nb, (reps, nb))
    N = cnt[pick].sum(1).astype(float)
    c1 = 100.0 * (np.exp(12.0 * s1[pick].sum(1) / N) - 1.0)
    c2 = 100.0 * (np.exp(12.0 * s2[pick].sum(1) / N) - 1.0)
    return c1 - c2


def p_one(v):
    return float((1 + int((v <= 0.0).sum())) / (len(v) + 1))


def main():
    ser = D.load_us()
    f = D.signal(ser["price"])
    w = D.weights(f)
    idx = D.seg_idx(ser, 0, 9999 * 12)
    n = len(idx)
    rule = stats(ser, w, idx)

    cstar = float(w[idx].mean())
    wc = np.full(len(w), cstar)
    st_cstar = stats(ser, wc, idx)

    grid = np.round(np.arange(0.0, 1.0001, 0.005), 3)
    best = None
    for c in grid:
        st = stats(ser, np.full(len(w), c), idx, cost=0.0)
        d = abs(st["mdd"] - rule["mdd"])
        if best is None or d < best[0]:
            best = (d, float(c), st)
    _, cstar2, st_cstar2 = best

    # 부트스트랩: 같은 시드·같은 블록 경계라 짝지은 차이가 된다
    out = {}
    for tag, blk in [("b120", BLOCK)] + [("b%d" % b, b) for b in BLOCK_ALT]:
        br = D.block_bootstrap(ser, w, idx, BOOT, blk, seed=SEED)
        b1 = D.block_bootstrap(ser, wc, idx, BOOT, blk, seed=SEED)
        b2 = D.block_bootstrap(ser, np.full(len(w), cstar2), idx, BOOT, blk,
                               seed=SEED, cost=0.0)
        d1 = br - b1
        out[tag] = {
            "dsr_vs_cstar": float(rule["sr"] - st_cstar["sr"]),
            "q05": float(np.percentile(d1, 5)),
            "q95": float(np.percentile(d1, 95)),
            "p": p_one(d1),
            "dsr_vs_cstar2": float(rule["sr"] - st_cstar2["sr"]),
            "q05b": float(np.percentile(br - b2, 5)),
            "q95b": float(np.percentile(br - b2, 95)),
            "pb": p_one(br - b2),
        }

    rr = D.rseries(ser, w, idx)
    r1 = D.rseries(ser, wc, idx)
    r2 = D.rseries(ser, np.full(len(w), cstar2), idx, cost=0.0)
    dc = cagr_boot(rr, r1, BLOCK, BOOT, SEED)
    dc2 = cagr_boot(rr, r2, BLOCK, BOOT, SEED)

    A = (out["b120"]["dsr_vs_cstar"] > 0 and out["b120"]["q05"] > 0
         and out["b120"]["p"] < 0.05)
    B = (rule["cagr"] - st_cstar2["cagr"] > 0 and float(np.percentile(dc2, 5)) > 0)
    C = rule["sr"] > st_cstar2["sr"]

    res = {
        "experiment": "r026",
        "window_start": D.ym_str(ser["month"][idx[0]]),
        "window_end": D.ym_str(ser["month"][idx[-1]]),
        "n_months": int(n),
        "signal_mean": float(np.nanmean(f[idx])),
        "exposure_mean": cstar,
        "turnover_per_year": float(np.abs(np.diff(w[idx])).sum() / (n / 12.0)),
        "rule": rule,
        "c_star": cstar,
        "c_star_stats": st_cstar,
        "c_star2": cstar2,
        "c_star2_stats": st_cstar2,
        "boot": out,
        "dcagr_vs_cstar": {"obs": float(rule["cagr"] - st_cstar["cagr"]),
                           "q05": float(np.percentile(dc, 5)),
                           "q95": float(np.percentile(dc, 95)),
                           "p": p_one(dc)},
        "dcagr_vs_cstar2": {"obs": float(rule["cagr"] - st_cstar2["cagr"]),
                            "q05": float(np.percentile(dc2, 5)),
                            "q95": float(np.percentile(dc2, 95)),
                            "p": p_one(dc2)},
        "conditions": {"A": bool(A), "B": bool(B), "C": bool(C)},
        "verdict_script": "정보 있음" if (A and B and C) else "정보 없음",
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
