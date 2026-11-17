"""r012 공통 모듈: 같은 청산 시점(θ=10)에 실현 단기금리를 붙인 계좌 회계.

사전등록 projects/recession/prereg.md ## r012 §3 참조.
- 신호·규칙은 r011과 동일: f_t = -100 ln(P_t/SMA10_t) x (vol_t/volbar_t), θ=10
- 전략 r_s = cash_t + w_t x_t, 계속 보유 r_b0 = cash_t + x_t
- 판정: G = CAGR(r_s) - CAGR(r_b0), G_hi = 12 x mean((w_t - 1) x_t | cash_t >= 4/12)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

INTL = ["au", "ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se"]
MA, HOLD, VOLW = 10, 12, 12
START = 13
THETA = 10.0
HI_RATE = 4.0 / 12.0  # 월 %p 단위, 연 4%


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
    r = np.full(n, np.nan)
    r[1:] = 100.0 * np.log(price[1:] / price[:-1])
    ma = np.full(n, np.nan)
    for i in range(MA - 1, n):
        ma[i] = price[i - MA + 1:i + 1].mean()
    vol = np.full(n, np.nan)
    for i in range(VOLW, n):
        vol[i] = float(np.std(r[i - VOLW + 1:i + 1], ddof=1))
    volbar = np.full(n, np.nan)
    for i in range(VOLW, n):
        past = vol[VOLW:i]
        past = past[~np.isnan(past)]
        if len(past) >= 24:
            volbar[i] = float(np.median(past[-60:]))
        elif len(past) >= 6:
            volbar[i] = float(np.mean(past))
    f = np.full(n, np.nan)
    for i in range(VOLW, n):
        if np.isnan(ma[i]) or np.isnan(volbar[i]) or volbar[i] <= 0:
            continue
        f[i] = -100.0 * np.log(price[i] / ma[i]) * (vol[i] / volbar[i])
    return f


def weights(f, theta=THETA, hold=HOLD):
    n = len(f)
    w = np.ones(n)
    events = []
    for i in range(1, n):
        if np.isnan(f[i]) or np.isnan(f[i - 1]):
            continue
        if f[i] >= theta and f[i - 1] < theta:
            events.append(i)
            for s in range(i + 1, min(i + 1 + hold, n)):
                w[s] = 0.0
    return w, events


def cagr(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c[-1] ** (12.0 / len(r)) - 1.0) * 100.0)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def acct(ser, w, idx):
    """계좌 회계. cash 포함."""
    cash, x, ws = ser["cash"][idx], ser["x"][idx], w[idx]
    r_s = cash + ws * x
    r_b = cash + x
    mask = cash >= HI_RATE
    g_hi = 12.0 * float(((ws - 1.0) * x)[mask].mean()) if mask.sum() >= 24 else float("nan")
    return {"n": int(len(idx)),
            "cagr_s": cagr(r_s), "cagr_b0": cagr(r_b),
            "mdd_s": mdd(r_s), "mdd_b0": mdd(r_b),
            "sr_s": sharpe(r_s), "sr_b0": sharpe(r_b),
            "G": cagr(r_s) - cagr(r_b),
            "G_hi": g_hi,
            "mdd_improve": mdd(r_s) - mdd(r_b),
            "cashshare": float(1.0 - ws.mean()),
            "hi_n": int(mask.sum()),
            "hi_rate_mean": float(cash[mask].mean()) if mask.sum() else 0.0,
            "lo_rate_mean": float(cash[~mask].mean())}


def acct_nointerest(ser, w, idx):
    """현금 이자 0 회계(판정 밖 대조)."""
    x, ws = ser["x"][idx], w[idx]
    r_s = ws * x
    r_b = x
    return {"cagr_s": cagr(r_s), "cagr_b0": cagr(r_b),
            "G": cagr(r_s) - cagr(r_b),
            "mdd_s": mdd(r_s), "mdd_b0": mdd(r_b),
            "mdd_improve": mdd(r_s) - mdd(r_b)}


def null_shifts(ser, w, idx, shifts):
    """w 를 원형 이동해 G 와 G_hi 의 귀무 분포를 만든다."""
    cash, x = ser["cash"][idx], ser["x"][idx]
    mask = cash >= HI_RATE
    base_b = cagr(cash + x)
    out_g, out_hi = [], []
    n = len(w)
    for sh in shifts:
        wr = np.roll(w, sh)[idx]
        out_g.append(cagr(cash + wr * x) - base_b)
        out_hi.append(12.0 * float(((wr - 1.0) * x)[mask].mean()) if mask.sum() >= 24
                      else float("nan"))
    return np.array(out_g), np.array(out_hi)


def pval(null, obs):
    ok = null[~np.isnan(null)]
    return float((1 + int((ok >= obs).sum())) / (len(ok) + 1))
