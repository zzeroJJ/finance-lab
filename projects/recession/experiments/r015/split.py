"""r015 공통 모듈: 시기 분할 검증(1990 이전 보정, 1990 이후 판정), 거래비용 포함.

사전등록 projects/recession/prereg.md ## r015 §2 참조.
- f_t = 100 * ln(P_t / SMA_k,t)
- 청산: f_{t-1} >= 0, f_t < 0 인 달 t 의 다음 달부터 w=0
- 재진입: MA(f>=0 첫 달), FIX12(t+12), FLIP(f>=5 첫 달)
- r_t = cash_t + w_t x_t - c*|w_t - w_{t-1}|,  c = 0.1 (=10bp, 퍼센트 단위)
- Delta = 12 * mean((w - wbar) x - c*|dw|)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

INTL = ["au", "ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se"]
SPANS = [6, 10, 12]
MODES = ["MA", "FIX12", "FLIP"]
FLIP = 5.0
COST = 0.1          # 편도 10bp, 퍼센트 단위
CAL_END = 1990 * 12  # 1990-01 (보정 구간은 이 앞까지)
JUDGE_START = 1990 * 12
JUDGE_END = 2026 * 12 + 9  # 2026-10 미만


def mk(s):
    s = s.strip()
    if "-" in s:
        y, m = s.split("-")[0], s.split("-")[1]
        return int(y) * 12 + int(m) - 1
    d = "".join(ch for ch in s if ch.isdigit())
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def ym_str(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def load_us():
    px = {}
    with open(os.path.join(BUNDLE, "gspc.csv")) as fh:
        next(fh)
        for line in fh:
            c = line.split(",")
            if len(c) < 5:
                continue
            try:
                px[mk(c[0])] = float(c[4])
            except ValueError:
                continue
    ret, rf = {}, {}
    with open(os.path.join(RAW, "F-F_Research_Data_Factors.csv")) as fh:
        for line in fh:
            c = line.split(",")
            k0 = c[0].strip()
            if len(c) < 5 or not (k0.isdigit() and len(k0) == 6):
                continue
            ret[mk(k0)] = float(c[1])
            rf[mk(k0)] = float(c[4])
    keys = sorted(set(px) & set(ret))
    return {"name": "us", "month": np.array(keys),
            "price": np.array([px[k] for k in keys]),
            "x": np.array([ret[k] for k in keys]),
            "cash": np.array([rf[k] for k in keys])}


def load_country(nm):
    keys, vals = [], []
    with open(os.path.join(BUNDLE, nm + ".csv")) as fh:
        next(fh)
        for line in fh:
            c = line.split(",")
            if len(c) < 2:
                continue
            try:
                keys.append(mk(c[0]))
                vals.append(float(c[1]))
            except ValueError:
                continue
    p = np.array(vals)
    keys = np.array(keys)
    keep = np.ones(len(p), bool)
    keep[:-1] = (keys[1:] - keys[:-1]) == 1
    keys, p = keys[keep], p[keep]
    r = 100.0 * np.log(p[1:] / p[:-1])
    return {"name": nm, "month": keys[1:], "price": p[1:], "x": r,
            "cash": np.zeros(len(r))}


def signal(price, span):
    n = len(price)
    ma = np.full(n, np.nan)
    c = np.cumsum(np.insert(price, 0, 0.0))
    for i in range(span - 1, n):
        ma[i] = (c[i + 1] - c[i + 1 - span]) / span
    f = np.full(n, np.nan)
    ok = ~np.isnan(ma)
    f[ok] = 100.0 * np.log(price[ok] / ma[ok])
    return f


def events(f):
    out = []
    for i in range(1, len(f)):
        if np.isnan(f[i]) or np.isnan(f[i - 1]):
            continue
        if f[i] < 0.0 and f[i - 1] >= 0.0:
            out.append(i)
    return out


def weights(f, mode):
    n = len(f)
    w = np.ones(n)
    for i in events(f):
        if w[i] != 1.0:
            continue
        if mode == "FIX12":
            k = min(i + 13, n)
        else:
            thr = 0.0 if mode == "MA" else FLIP
            k = n
            for j in range(i + 1, n):
                if not np.isnan(f[j]) and f[j] >= thr:
                    k = j + 1
                    break
        w[i + 1:k] = 0.0
    return w


def dw(w):
    out = np.zeros(len(w))
    out[0] = abs(w[0] - 1.0)
    out[1:] = np.abs(np.diff(w))
    return out


def delta(ser, w, idx, cost=COST):
    x = ser["x"][idx]
    ws = w[idx]
    dc = dw(w)[idx]
    wbar = ws.mean()
    return 12.0 * float(np.mean((ws - wbar) * x - cost * dc))


def rseries(ser, w, idx, cost=COST):
    return ser["cash"][idx] + w[idx] * ser["x"][idx] - cost * dw(w)[idx]


def cagr(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c[-1] ** (12.0 / len(r)) - 1.0) * 100.0)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def window_idx(ser, lo, hi):
    m = ser["month"]
    return np.flatnonzero((m >= lo) & (m < hi))


def pval(null, obs):
    ok = null[~np.isnan(null)]
    return float((1 + int((ok >= obs).sum())) / (len(ok) + 1))
