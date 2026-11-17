"""r010 공통 모듈: 자료 적재와 규칙 계산.

사전등록 projects/recession/prereg.md ## r010 §3 참조.
- 시그널: f = 100 * ln(P / SMA10)
- 사건: f_t < 0 이고 f_{t-1} >= 0 (위에서 아래로 내려온 달 하나)
- 노출: 사건월 t 의 다음 달부터 12개월 w=0, 그 외 w=1
- 통계량: d_t = (w_t - wbar) * x_t, Delta = 12 * mean(d), wbar = mean(w) (노출 대조)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

COUNTRIES = ["au", "ca", "ch", "de", "fr", "gb", "it", "jp", "kr", "nl", "se"]
MA = 10
HOLD = 12
START = 10  # f 와 f_{t-1} 이 모두 정의되는 첫 인덱스


def mk(ymd):
    """'YYYY-MM-DD' 또는 'YYYYMM' -> 연속 월 정수."""
    s = ymd.strip()
    if "-" in s:
        y, m = s.split("-")[0], s.split("-")[1]
        return int(y) * 12 + int(m) - 1
    d = "".join(ch for ch in s if ch.isdigit())
    if len(d) < 6:
        raise ValueError(s)
    return int(d[:4]) * 12 + int(d[4:6]) - 1


def load_us():
    """미국: 신호는 S&P 500 가격지수 월말(일별 gspc.csv), 손익은 FF 총수익 초과분."""
    px = {}
    with open(os.path.join(BUNDLE, "gspc.csv")) as fh:
        next(fh)
        for line in fh:
            c = line.split(",")
            if len(c) < 5:
                continue
            try:
                k = mk(c[0])
                px[k] = float(c[4])
            except ValueError:
                continue
    ret = {}
    rf = {}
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
    """해외: 종가 월별, 배당 없는 가격지수, 현지통화. 현금수익 0."""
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
    keep[:-1] = (keys[1:] - keys[:-1]) == 1  # 월 연속만
    keep[-1] = keep[-1] and True
    keys, p = keys[keep], p[keep]
    r = 100.0 * np.log(p[1:] / p[:-1])
    return {"name": nm, "month": keys[1:], "price": p[1:], "x": r,
            "cash": np.zeros(len(r))}


def signal_w(price, ma=MA, hold=HOLD, gap=0.0):
    """f, 사건 인덱스, 노출 w."""
    n = len(price)
    f = np.full(n, np.nan)
    for i in range(ma - 1, n):
        f[i] = 100.0 * np.log(price[i] / price[i - ma + 1:i + 1].mean())
    w = np.ones(n)
    events = []
    for i in range(ma, n):
        if f[i] < gap and f[i - 1] >= gap:
            events.append(i)
            for s in range(i + 1, min(i + 1 + hold, n)):
                w[s] = 0.0
    return f, events, w


def stats(ser, ma=MA, hold=HOLD, gap=0.0, w_override=None, idx=None):
    """한 표본의 Delta(%p/년, 노출 대조), 평균노출, 사건수, 그리고 서술용 CAGR/MDD."""
    f, events, w = signal_w(ser["price"], ma, hold, gap)
    if w_override is not None:
        w = w_override
    n = len(w)
    if idx is None:
        idx = np.arange(START, n)
    ws, xs, cs = w[idx], ser["x"][idx], ser["cash"][idx]
    wbar = ws.mean()
    d = (ws - wbar) * xs
    delta = 12.0 * d.mean()

    def curve(wt):
        rr = (wt * xs + (1.0 - wt) * cs) / 100.0
        cum = np.cumprod(1.0 + rr)
        peak = np.maximum.accumulate(cum)
        mdd = float((cum / peak - 1.0).min() * 100.0)
        yrs = len(rr) / 12.0
        cagr = float((cum[-1] ** (1.0 / yrs) - 1.0) * 100.0)
        return cagr, mdd

    cg_s, mdd_s = curve(ws)
    cg_b, mdd_b = curve(np.full(len(ws), wbar))
    return {"name": ser["name"], "delta": float(delta), "wbar": float(wbar),
            "events": len(events), "months": int(len(ws)),
            "cagr_strat": cg_s, "cagr_bench": cg_b,
            "mdd_strat": mdd_s, "mdd_bench": mdd_b,
            "start": int(ser["month"][idx[0]]), "end": int(ser["month"][idx[-1]])}


def pooled(sers, **kw):
    out = [stats(s, **kw) for s in sers]
    return float(np.mean([o["delta"] for o in out])), out


def null_pooled(sers, shifts, **kw):
    """공통 원형 이동 귀무: 모든 나라의 w 를 같은 s 만큼 함께 굴린다."""
    pre = []
    for s in sers:
        f, ev, w = signal_w(s["price"], kw.get("ma", MA), kw.get("hold", HOLD), kw.get("gap", 0.0))
        idx = np.arange(START, len(w))
        pre.append((w[idx], s["x"][idx]))
    out = []
    for sh in shifts:
        ds = []
        for w, x in pre:
            ws = np.roll(w, sh)
            ds.append(12.0 * ((ws - ws.mean()) * x).mean())
        out.append(float(np.mean(ds)))
    return np.array(out)


def halves(ser):
    n = len(ser["price"])
    mid = START + (n - START) // 2
    return np.arange(START, mid), np.arange(mid, n)


def load_all():
    return [load_us()] + [load_country(c) for c in COUNTRIES]
