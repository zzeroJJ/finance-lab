"""r014 공통 모듈: 표본 밖 6개국에서 MA 재진입 우위.

사전등록 projects/recession/prereg.md ## r014 §2 참조.
- 일별 종가 -> 각 달 마지막 거래일 종가 -> 월별
- f_t = 100 * ln(P_t / SMA10_t)
- 사건: f_{t-1} >= 0 이고 f_t < 0. t+1월부터 현금.
- 재진입: MA(f>=0 첫 달), FIX12(사건월 +12개월까지)
- Delta = 12 * mean((w - wbar) * x),  D = Delta(MA) - Delta(FIX12)
"""
import os

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.abspath(__file__))))))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

NAMES = {"hsi": "홍콩", "sti": "싱가포르", "bvsp": "브라질",
         "ibex": "스페인", "twii": "대만", "bsesn": "인도"}
MARKETS = ["hsi", "sti", "bvsp", "ibex", "twii", "bsesn"]
MA = 10
START = 12
MODES = ["MA", "FIX12"]


def ym_str(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def load_monthly(code):
    """일별 csv -> 월말 종가. (keys, prices)"""
    last = {}
    path = os.path.join(BUNDLE, code + ".csv")
    with open(path) as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 5:
                continue
            d = c[0]
            if len(d) < 7 or not d[:4].isdigit():
                continue
            k = int(d[:4]) * 12 + int(d[5:7]) - 1
            try:
                px = float(c[4])
            except ValueError:
                continue
            if px <= 0:
                continue
            last[k] = px          # 파일이 날짜 오름차순이라 마지막 값이 월말
    keys = sorted(last)
    return np.array(keys), np.array([last[k] for k in keys])


def series(code):
    keys, px = load_monthly(code)
    x = np.full(len(px), np.nan)
    x[1:] = 100.0 * np.log(px[1:] / px[:-1])
    return {"code": code, "name": NAMES[code], "month": keys, "price": px, "x": x}


def load_all():
    return [series(c) for c in MARKETS]


def signal(price):
    n = len(price)
    ma = np.full(n, np.nan)
    for i in range(MA - 1, n):
        ma[i] = price[i - MA + 1:i + 1].mean()
    f = np.full(n, np.nan)
    ok = ~np.isnan(ma)
    f[ok] = 100.0 * np.log(price[ok] / ma[ok])
    return f


def events(f):
    out = []
    for i in range(1, len(f)):
        if np.isnan(f[i]) or np.isnan(f[i - 1]):
            continue
        if f[i - 1] >= 0.0 and f[i] < 0.0:
            out.append(i)
    return out


def weights(f, mode):
    n = len(f)
    w = np.ones(n)
    for i in events(f):
        if w[i] != 1.0:
            continue
        if mode == "FIX12":
            w[i + 1:i + 13] = 0.0
        else:  # MA
            for j in range(i + 1, n):
                if not np.isnan(f[j]) and f[j] >= 0.0:
                    break
                w[j] = 0.0
    return w


def start_index(ser):
    ok = np.flatnonzero(~np.isnan(ser["x"]))
    return int(max(START, ok[0] + 1)) if len(ok) else START


def delta(ser, w, idx):
    x = ser["x"][idx]
    ws = w[idx]
    wbar = ws.mean()
    return 12.0 * float(np.mean((ws - wbar) * x))


def cum(r):
    return np.cumprod(1.0 + r / 100.0)


def cagr(r):
    c = cum(r)[-1]
    return 100.0 * (c ** (12.0 / len(r)) - 1.0)


def mdd(r):
    c = cum(r)
    dd = c / np.maximum.accumulate(c) - 1.0
    return 100.0 * float(dd.min())


def sharpe(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def pval(null, obs, side):
    ok = null[~np.isnan(null)]
    if side == "<":
        return float((1 + int((ok <= obs).sum())) / (len(ok) + 1))
    return float((1 + int((ok >= obs).sum())) / (len(ok) + 1))
