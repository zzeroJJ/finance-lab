"""r018: VIX 기간구조 역전에 비례한 노출 축소 — 월별 계좌 판정.

사전등록 projects/recession/prereg.md ## r018 §2~§4.
f_t = VIX_t / VXV_t (월말). w_{t+1} = clip(1 - 2*(f_t - 1), 0, 1).
r_t = RF_t + w_t*(Mkt-RF)_t - 0.1*|w_t - w_{t-1}|
"""
import csv
import datetime
import json
import math
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
RAW = os.path.join(REPO, "data", "raw")
COST = 0.1
SLOPE = 2.0
BOOT = 2000
NULL = 1000
BLOCK = 12
SEED = 20261119


def pdate(s):
    s = s.strip()
    for fmt in ("%Y-%m-%d", "%m/%d/%Y"):
        try:
            return datetime.datetime.strptime(s, fmt).date()
        except ValueError:
            pass
    return None


def month_end_series(path, col):
    """일별 파일 -> {ym: 마지막 관측 종가}. col: 'close' 또는 1(인덱스)."""
    out = {}
    with open(path, newline="") as fh:
        rdr = csv.reader(fh)
        head = [h.strip().upper() for h in next(rdr)]
        idx = head.index(col.upper()) if isinstance(col, str) else col
        for row in rdr:
            if not row:
                continue
            d = pdate(row[0])
            if d is None:
                continue
            try:
                v = float(row[idx])
            except (ValueError, IndexError):
                continue
            if v <= 0:
                continue
            out[(d.year, d.month)] = v
    return out


def load_factors():
    """F-F 월별 -> {ym: (Mkt-RF, RF)}."""
    out = {}
    with open(os.path.join(RAW, "F-F_Research_Data_Factors.csv"), newline="") as fh:
        for row in csv.reader(fh):
            if not row or len(row) < 5:
                continue
            k = row[0].strip()
            if len(k) != 6 or not k.isdigit():
                continue
            try:
                out[(int(k[:4]), int(k[4:]))] = (float(row[1]), float(row[4]))
            except ValueError:
                continue
    return out


def build():
    vix = month_end_series(os.path.join(RAW, "cboe_vix_history.csv"), "close")
    vxv = month_end_series(os.path.join(RAW, "vxvcls_fred_1d.csv"), 1)
    fac = load_factors()
    months = sorted(set(fac) & set(vix) & set(vxv))
    x = np.array([fac[m][0] for m in months])
    rf = np.array([fac[m][1] for m in months])
    f = np.array([vix[m] / vxv[m] for m in months])
    return months, f, x, rf


def weights(f):
    """w_{t} = clip(1 - 2*(f_{t-1} - 1), 0, 1). 첫 달은 1(현금 없음)."""
    w = np.ones(len(f))
    w[1:] = np.clip(1.0 - SLOPE * (f[:-1] - 1.0), 0.0, 1.0)
    return w


def account(w, x, rf, cost=COST):
    d = np.abs(np.diff(np.concatenate([[1.0], w])))
    return rf + w * x - cost * d


def sr(r):
    return math.sqrt(12.0) * float(np.mean(r)) / float(np.std(r, ddof=1))


def cagr(r):
    n = len(r)
    return 100.0 * (float(np.prod(1.0 + r / 100.0)) ** (12.0 / n) - 1.0)


def mdd(r):
    cum = np.cumprod(1.0 + r / 100.0)
    peak = np.maximum.accumulate(cum)
    return float(np.min(cum / peak - 1.0) * 100.0)


def blocks(n, k, rng):
    """길이 k 블록으로 n개월 순서를 재구성한 인덱스(순환)."""
    nb = int(np.ceil(n / k))
    starts = rng.integers(0, n, size=nb)
    idx = np.concatenate([(s + np.arange(k)) % n for s in starts])[:n]
    return idx


def rearrangement_null(w, x, rf, k=NULL, block=BLOCK, seed=SEED):
    rng = np.random.default_rng(seed)
    obs = sr(account(w, x, rf)) - sr(x + rf)
    vals = []
    for _ in range(k):
        perm = blocks(len(w), block, rng)
        vals.append(sr(account(w[perm], x, rf)) - sr(x + rf))
    return obs, np.array(vals)


def bootstrap_ci(w, x, rf, k=BOOT, block=BLOCK, seed=SEED + 1):
    rng = np.random.default_rng(seed)
    vals = []
    n = len(w)
    for _ in range(k):
        idx = blocks(n, block, rng)
        vals.append(sr(account(w[idx], x[idx], rf[idx])) - sr(x[idx] + rf[idx]))
    v = np.array(vals)
    return float(np.percentile(v, 5)), float(np.percentile(v, 95))


def main():
    months, f, x, rf = build()
    w = weights(f)
    rule = account(w, x, rf)
    b0 = x + rf
    obs_sr = sr(rule) - sr(b0)

    obs, null = rearrangement_null(w, x, rf)
    p_null = float((1 + int(np.sum(null >= obs))) / (1 + len(null)))
    mde80 = 2.802 * float(np.std(null, ddof=1))
    lo, hi = bootstrap_ci(w, x, rf)

    halves = []
    cuts = [(0, len(w) // 2), (len(w) // 2, len(w))]
    for a, b in cuts:
        halves.append({
            "from": "%04d-%02d" % months[a], "to": "%04d-%02d" % months[b - 1],
            "delta_sr": sr(account(w[a:b], x[a:b], rf[a:b])) - sr(b0[a:b]),
        })

    res = {
        "window": {"first": "%04d-%02d" % months[0], "last": "%04d-%02d" % months[-1],
                   "n": len(w)},
        "exposure": {"mean": float(np.mean(w)), "min": float(np.min(w)),
                     "share_below_1": float(np.mean(w < 0.999)),
                     "share_zero": float(np.mean(w <= 1e-9))},
        "f": {"min": float(f.min()), "median": float(np.median(f)),
              "max": float(f.max()), "share_above_1": float(np.mean(f > 1.0))},
        "rule": {"sr": sr(rule), "cagr": cagr(rule), "mdd": mdd(rule)},
        "b0": {"sr": sr(b0), "cagr": cagr(b0), "mdd": mdd(b0)},
        "delta_sr": obs_sr,
        "boot_ci90": [lo, hi],
        "null": {"p": p_null, "mean": float(np.mean(null)),
                 "sd": float(np.std(null, ddof=1)), "q95": float(np.percentile(null, 95))},
        "mde80": mde80,
        "halves": halves,
        "cost_sens": {str(c): sr(account(w, x, rf, c)) - sr(b0) for c in (0.0, 0.05, 0.1, 0.2)},
    }
    res["conditions"] = {
        "A": bool(obs_sr > 0 and lo > 0 and p_null < 0.05),
        "B": bool(p_null < 0.05 and obs_sr > 0),
        "C_sacrifice": float(cagr(b0) - cagr(rule)),
        "C_mdd_gain": float(mdd(rule) - mdd(b0)),
        "power_ok": bool(mde80 <= 0.25),
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
