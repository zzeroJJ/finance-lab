"""r020: 섹터 breadth(10개월선 위 비중)에 비례한 노출 — 월별 계좌 판정.

사전등록 projects/recession/prereg.md ## r020.
b_t = (종가 > SMA10 인 섹터 수) / (그 달 자료 있는 섹터 수)
w_{t+1} = b_t (연속값, 문턱 없음)
r_t = RF_t + w_t*(Mkt-RF)_t - 0.1*|w_t - w_{t-1}|
"""
import csv
import datetime
import json
import os
from glob import glob

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
RAW = os.path.join(REPO, "data", "raw")
SECT = os.path.join(RAW, "sector_spdr_1d_20261113")
COST = 0.1
BLOCK = 36
BOOT = 2000
BLOCK_ALT = [24, 60, 12]
MIN_SECTORS = 8


def mk(d):
    return d.year * 12 + d.month - 1


def load_month_end(path):
    out = {}
    with open(path, newline="") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            try:
                d = datetime.date.fromisoformat(row["date"])
                out[mk(d)] = float(row["adjclose"])
            except (ValueError, KeyError):
                continue
    return out


def load_factors():
    ret, rf = {}, {}
    with open(os.path.join(RAW, "F-F_Research_Data_Factors.csv")) as fh:
        for line in fh:
            c = line.split(",")
            k = c[0].strip()
            if len(c) < 5 or not (k.isdigit() and len(k) == 6):
                continue
            ret[int(k[:4]) * 12 + int(k[4:]) - 1] = float(c[1])
            rf[int(k[:4]) * 12 + int(k[4:]) - 1] = float(c[4])
    return ret, rf


def breadth(months, series):
    """월별 breadth. 10개월 단순평균 위에 있는 섹터 비중."""
    b = {}
    counts = {}
    for k in months:
        up = 0
        have = 0
        for s, px in series.items():
            hist = [px.get(k - i) for i in range(10)]
            if any(v is None for v in hist) or k not in px:
                continue
            have += 1
            if px[k] > sum(hist) / 10.0:
                up += 1
        if have >= MIN_SECTORS:
            b[k] = up / have
            counts[k] = have
    return b, counts


def build():
    files = sorted(glob(os.path.join(SECT, "X*.csv")))
    series = {os.path.basename(f)[:3]: load_month_end(f) for f in files}
    ret, rf = load_factors()
    allk = set()
    for px in series.values():
        allk |= set(px)
    months = sorted(allk)
    b, counts = breadth(months, series)
    keys = sorted(k for k in b if k in ret and k in rf)
    # 신호는 t월, 수익은 t+1월: 정렬된 연속 구간만 쓴다.
    rows = []
    for i in range(len(keys) - 1):
        k = keys[i]
        if keys[i + 1] != k + 1:
            continue
        rows.append((k, keys[i + 1]))
    if not rows:
        raise SystemExit("paired months empty")
    sig = np.array([b[k] for k, _ in rows])
    nxt = np.array([kn for _, kn in rows])
    w = np.empty(len(rows))
    w[0] = 1.0
    w[1:] = sig[:-1]
    x = np.array([ret[k] for k in nxt])
    cash = np.array([rf[k] for k in nxt])
    return nxt, sig, w, x, cash, counts


def sr(r):
    return float(np.sqrt(12) * r.mean() / r.std(ddof=1))


def account(w, x, cash, cost=COST):
    dw = np.abs(np.diff(np.insert(w, 0, 1.0)))
    return cash + w * x - cost * dw


def mdd(r):
    p = np.cumprod(1.0 + r / 100.0)
    peak = np.maximum.accumulate(p)
    return float((p / peak - 1.0).min() * 100.0)


def cagr(r):
    n = len(r)
    return float((np.prod(1.0 + r / 100.0) ** (12.0 / n) - 1.0) * 100.0)


def blocks(n, block, rng):
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, nb)
    return np.concatenate([np.arange(s, s + block) % n for s in starts])[:n]


def boot_dsr(w, x, cash, reps=BOOT, block=BLOCK, seed=20261119):
    rng = np.random.default_rng(seed)
    n = len(w)
    out = np.empty(reps)
    for i in range(reps):
        idx = np.sort(blocks(n, block, rng))
        rr = account(w[idx], x[idx], cash[idx])
        bb = cash[idx] + x[idx]
        out[i] = sr(rr) - sr(bb)
    return out


def main():
    months, sig, w, x, cash, counts = build()
    r = account(w, x, cash)
    b0 = cash + x
    dsr = sr(r) - sr(b0)
    boot = boot_dsr(w, x, cash)
    q05 = float(np.percentile(boot, 5))
    p = (1 + int((boot <= 0.0).sum())) / (len(boot) + 1)
    alt = {}
    for blk in BLOCK_ALT:
        bb = boot_dsr(w, x, cash, reps=800, block=blk, seed=20261119 + blk)
        alt[str(blk)] = {"q05": float(np.percentile(bb, 5)),
                         "p": (1 + int((bb <= 0.0).sum())) / (len(bb) + 1)}

    d_mdd = abs(mdd(b0)) - abs(mdd(r))
    cost_cagr = cagr(b0) - cagr(r)
    A = bool(dsr > 0 and q05 > 0 and p < 0.05)
    Bc = bool(d_mdd >= 10.0)
    C = bool(cost_cagr <= 1.0)
    if not A:
        verdict = "정보 없음"
    elif Bc and C:
        verdict = "정보 있음"
    else:
        verdict = "미확정"

    res = {
        "experiment": "r020",
        "window_end": "%04d-%02d" % (months[-1] // 12, months[-1] % 12 + 1),
        "window_start": "%04d-%02d" % (months[0] // 12, months[0] % 12 + 1),
        "n_months": int(len(r)),
        "sector_count_min": int(min(counts.values())),
        "sector_count_max": int(max(counts.values())),
        "signal_mean": float(sig.mean()), "signal_sd": float(sig.std(ddof=1)),
        "exposure_mean": float(w.mean()),
        "sr": sr(r), "sr_b0": sr(b0), "dsr": dsr,
        "cagr": cagr(r), "cagr_b0": cagr(b0),
        "mdd": mdd(r), "mdd_b0": mdd(b0),
        "bootstrap": {"reps": BOOT, "block": BLOCK, "q05": q05,
                      "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                      "p_one_sided_le0": p, "mean": float(boot.mean()),
                      "sd": float(boot.std(ddof=1)), "alt_blocks": alt},
        "mdd_gain_pp": d_mdd, "cagr_cost_pp": cost_cagr,
        "conditions": {"A": A, "B": Bc, "C": C},
        "verdict_script": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
