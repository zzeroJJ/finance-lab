"""r011 공통 모듈: 조건부 청산 규칙 (이평선 이탈 x 변동성).

사전등록 projects/recession/prereg.md ## r011 §3 참조.
- f_t = -100 * ln(P_t / SMA10_t) * (vol_t / volbar_t)
    vol_t = 직전 12개월 월 로그수익 표준편차(%), volbar_t = 직전 60개월 중앙값(최소 24개월)
- 사건: f_t >= theta 이고 f_{t-1} < theta (아래에서 위로 올라온 달 하나)
- 노출: 사건월 t 의 다음 달부터 12개월 w=0, 그 외 w=1
- 통계량: d_t = (w_t - wbar) * x_t, Delta = 12 * mean(d) (연율 %p, 노출 대조)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

INTL = ["au", "ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se"]
MA, HOLD, VOLW = 10, 12, 12
START = 13  # f 와 f_{t-1} 이 모두 정의되는 첫 인덱스


def mk(ymd):
    s = ymd.strip()
    if "-" in s:
        y, m = s.split("-")[0], s.split("-")[1]
        return int(y) * 12 + int(m) - 1
    d = "".join(ch for ch in s if ch.isdigit())
    if len(d) < 6:
        raise ValueError(s)
    return int(d[:4]) * 12 + int(d[4:6]) - 1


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
    p = np.array([px[k] for k in keys])
    x = np.array([ret[k] for k in keys])
    cash = np.array([rf[k] for k in keys])
    return {"name": "us", "month": keys, "price": p, "x": x, "cash": cash}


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
    """f, vol, volbar. 모두 해당 국가 표본 안에서만 계산한다."""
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
    return f, vol, volbar


def weights(f, theta, hold=HOLD):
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


def stats(ser, theta, hold=HOLD, idx=None, barcap=False):
    f, _, _ = signal(ser["price"])
    w, events = weights(f, theta, hold)
    n = len(w)
    if idx is None:
        idx = np.arange(START, n)
    ws, xs, cs = w[idx], ser["x"][idx], ser["cash"][idx]
    wbar = ws.mean()
    delta = 12.0 * ((ws - wbar) * xs).mean()
    # 총수익: 현금 이자 + 노출 x 초과수익. x 가 이미 초과수익(미국)이고
    # 해외는 현금수익 0 이라 w*x 와 같아진다.
    r_s = cs + ws * xs
    r_b = cs + wbar * xs
    return {"name": ser["name"], "delta": float(delta), "wbar": float(wbar),
            "events": len(events), "n": int(len(idx)),
            "mdd_s": mdd(r_s), "mdd_b": mdd(r_b),
            "sr_s": sharpe(r_s), "sr_b": sharpe(r_b),
            "cagr_s": cagr(r_s), "cagr_b": cagr(r_b),
            "mdd_full": mdd(xs + cs)}


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def cagr(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c[-1] ** (12.0 / len(r)) - 1.0) * 100.0)


def pooled(sers, theta, hold=HOLD):
    rows = [stats(s, theta, hold) for s in sers]
    return float(np.mean([r["delta"] for r in rows])), rows


def null_pooled(sers, theta, shifts, hold=HOLD):
    """공통 원형 이동: 12개국의 w 를 같은 s 만큼 함께 돌린다."""
    sig = []
    for s in sers:
        f, _, _ = signal(s["price"])
        w, _ = weights(f, theta, hold)
        sig.append((s, w))
    out = []
    for sh in shifts:
        ds = []
        for ser, w in sig:
            n = len(w)
            idx = np.arange(START, n)
            if sh >= n:
                ds.append(0.0)
                continue
            wr = np.roll(w, sh)
            ws, xs = wr[idx], ser["x"][idx]
            ds.append(12.0 * ((ws - ws.mean()) * xs).mean())
        out.append(float(np.mean(ds)))
    return np.array(out)


def halves(ser, theta, hold=HOLD):
    f, _, _ = signal(ser["price"])
    n = len(f)
    idx = np.arange(START, n)
    h = len(idx) // 2
    return (stats(ser, theta, hold, idx=idx[:h])["delta"],
            stats(ser, theta, hold, idx=idx[h:])["delta"])
