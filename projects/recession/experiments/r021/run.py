"""r021: 이평선10 규칙을 S&P 500 총수익 지수로 재검 (자료원·배당 독립성 확인).

사전등록 projects/recession/prereg.md ## r021.
신호: SMA10 on 총수익 지수 월말 종가. 수익: 같은 지수의 월 수익률 - RF.
계좌: r_t = RF_t + w_t*(x_t) - 0.1*|w_t - w_{t-1}|,  x_t = TR 월수익률 - RF_t
"""
import csv
import datetime
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
RAW = os.path.join(REPO, "data", "raw")
MA = 10
COST = 0.1
BLOCK = 36
BOOT = 2000
SEED = 421119


def mk(d):
    return d.year * 12 + d.month - 1


def month_end_close(path, col="close"):
    last = {}
    with open(path, newline="") as fh:
        rdr = csv.DictReader(fh)
        for row in rdr:
            d = (row.get("date") or row.get("Date") or "").strip()
            if len(d) != 10:
                continue
            try:
                day = datetime.date(int(d[:4]), int(d[5:7]), int(d[8:10]))
                v = float(row[col])
            except (ValueError, KeyError, TypeError):
                continue
            last[mk(day)] = v
    return last


def load_rf():
    rf = {}
    with open(os.path.join(RAW, "F-F_Research_Data_Factors.csv"), newline="") as fh:
        for line in fh:
            c = line.split(",")
            if len(c) < 5:
                continue
            k = c[0].strip()
            if k.isdigit() and len(k) == 6:
                rf[int(k[:4]) * 12 + int(k[4:6]) - 1] = float(c[4])
    return rf


def build():
    tr = month_end_close(os.path.join(RAW, "sp500_tr_yahoo_1d.csv"))
    rf = load_rf()
    months = sorted(set(tr) & set(rf))
    months = [m for m in months if tr[m] > 0]
    px = np.array([tr[m] for m in months])
    cash = np.array([rf[m] for m in months])
    x = np.empty(len(months))
    x[0] = np.nan
    x[1:] = 100.0 * (px[1:] / px[:-1] - 1.0) - cash[1:]
    return months, px, x, cash


def signal(px, span=MA):
    n = len(px)
    c = np.cumsum(np.insert(px, 0, 0.0))
    f = np.full(n, np.nan)
    for i in range(span - 1, n):
        f[i] = 100.0 * np.log(px[i] / ((c[i + 1] - c[i + 1 - span]) / span))
    return f


def weights(f):
    n = len(f)
    w = np.ones(n)
    for i in range(1, n):
        if np.isnan(f[i]) or np.isnan(f[i - 1]):
            continue
        if f[i] < 0.0 and f[i - 1] >= 0.0:
            for j in range(i + 1, n):
                w[j] = 0.0
                if not np.isnan(f[j]) and f[j] >= 0.0:
                    break
    return w


def account(w, x, cash, cost=COST):
    prev = np.concatenate([[1.0], w[:-1]])
    turn = np.abs(w - prev)
    r = cash + w * np.nan_to_num(x) - cost * turn
    valid = ~np.isnan(x)
    return r[valid], valid


def sr(r):
    return float(np.sqrt(12.0) * r.mean() / r.std(ddof=1))


def cagr(r):
    return float(100.0 * (np.prod(1.0 + r / 100.0) ** (12.0 / len(r)) - 1.0))


def mdd(r):
    eq = np.cumprod(1.0 + r / 100.0)
    return float(100.0 * (eq / np.maximum.accumulate(eq) - 1.0).min())


def blocks(n, block, rng):
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n, nb)
    idx = np.concatenate([np.arange(s, s + block) % n for s in starts])[:n]
    return idx


def boot_dsr(w, x, cash, reps=BOOT, block=BLOCK, seed=SEED):
    r, valid = account(w, x, cash)
    b = (cash + np.nan_to_num(x))[valid]
    rng = np.random.default_rng(seed)
    n = len(r)
    out = np.empty(reps)
    for i in range(reps):
        idx = blocks(n, block, rng)
        out[i] = sr(r[idx]) - sr(b[idx])
    return out


def main():
    months, px, x, cash = build()
    f = signal(px)
    w = weights(f)
    valid = ~np.isnan(x) & ~np.isnan(f)
    start = int(np.argmax(valid))
    sl = slice(start, len(months))
    w2, x2, c2 = w[sl], x[sl], cash[sl]
    m2 = months[sl]

    r, v = account(w2, x2, c2)
    b0 = (c2 + np.nan_to_num(x2))[v]
    dsr = sr(r) - sr(b0)
    boot = boot_dsr(w2, x2, c2)
    q05 = float(np.percentile(boot, 5))
    q95 = float(np.percentile(boot, 95))
    p = float((1 + int((boot <= 0.0).sum())) / (len(boot) + 1))

    d_mdd = abs(mdd(b0)) - abs(mdd(r))
    cost_cagr = cagr(b0) - cagr(r)

    A = bool(dsr > 0 and q05 > 0 and p < 0.05)
    B = bool(d_mdd >= 10.0)
    C = bool(cost_cagr <= 1.0)
    verdict = "정보 있음" if (A and B and C) else ("정보 없음" if not A else "미확정")

    res = {
        "experiment": "r021",
        "window_start": "%04d-%02d" % (m2[0] // 12, m2[0] % 12 + 1),
        "window_end": "%04d-%02d" % (m2[-1] // 12, m2[-1] % 12 + 1),
        "n_months": int(len(r)),
        "dsr": float(dsr), "sr_rule": sr(r), "sr_b0": sr(b0),
        "boot_q05": q05, "boot_q95": q95, "p_one_sided": p,
        "cagr_rule": cagr(r), "cagr_b0": cagr(b0), "cost_cagr": float(cost_cagr),
        "mdd_rule": mdd(r), "mdd_b0": mdd(b0), "d_mdd": float(d_mdd),
        "cash_share": float(1.0 - w2.mean()),
        "n_events": int(len([i for i in range(1, len(w2)) if w2[i] == 0.0 and w2[i - 1] == 1.0])),
        "conditions": {"A": A, "B": B, "C": C},
        "verdict_script": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False)
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
