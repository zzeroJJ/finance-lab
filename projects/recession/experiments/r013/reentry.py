"""r013 공통 모듈: 같은 청산 사건에 네 가지 재진입 시점.

사전등록 projects/recession/prereg.md ## r013 §2 참조.
- f_t = 100 * ln(P_t / SMA10_t)  (플러스 = 이평선 위, r010 규약)
- 사건: f_{t-1} >= 0 이고 f_t < 0 인 달 t. t+1월부터 현금.
- 재진입: MA(f>=0), FIX12(12개월), FIX6(6개월), FLIP(f>=5)
- Delta = 12 * mean((w - wbar) * x)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

INTL = ["au", "ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se"]
MA = 10
START = 12
FLIP = 5.0
MODES = ["MA", "FIX12", "FIX6", "FLIP"]


def mk(ymd):
    s = ymd.strip()
    if "-" in s:
        y, m = s.split("-")[0], s.split("-")[1]
        return int(y) * 12 + int(m) - 1
    d = "".join(ch for ch in s if ch.isdigit())
    if len(d) < 6:
        raise ValueError(s)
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


def load_all():
    return [load_us()] + [load_country(n) for n in INTL]


def signal(price):
    n = len(price)
    ma = np.full(n, np.nan)
    c = np.cumsum(np.insert(price, 0, 0.0))
    for i in range(MA - 1, n):
        ma[i] = (c[i + 1] - c[i + 1 - MA]) / MA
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


def weights(f, mode, restart=False):
    """restart=True 는 r010 규약: 현금 중에 다시 이탈하면 12개월 시계를 재시작한다.

    False(사전등록 §2)는 현금 중 이탈을 무시한다. 두 규약의 차이는 r013 §5 민감도에 적는다.
    """
    n = len(f)
    w = np.ones(n)
    if mode == "FIX12":
        hold = 12
    elif mode == "FIX6":
        hold = 6
    else:
        hold = None
    for i in events(f):
        if not restart and w[i] != 1.0:
            continue
        if hold is not None:
            k = i + 1 + hold
        else:
            thr = 0.0 if mode == "MA" else FLIP
            k = n
            for j in range(i + 1, n):
                if not np.isnan(f[j]) and f[j] >= thr:
                    k = j + 1
                    break
        k = min(k, n)
        w[i + 1:k] = 0.0
    return w


def delta(ser, w, idx):
    x = ser["x"][idx]
    ws = w[idx]
    wbar = ws.mean()
    return 12.0 * float(np.mean((ws - wbar) * x))


def cagr(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c[-1] ** (12.0 / len(r)) - 1.0) * 100.0)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def cash_month(ser):
    return ser["cash"]


def pval(null, obs, side):
    ok = null[~np.isnan(null)]
    if side == "<":
        return float((1 + int((ok <= obs).sum())) / (len(ok) + 1))
    return float((1 + int((ok >= obs).sum())) / (len(ok) + 1))
