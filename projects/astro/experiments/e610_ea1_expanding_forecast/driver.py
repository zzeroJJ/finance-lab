"""e610 — Ea1 예측 모형: 기간스프레드(DGS10−DTB3)와 12개월 모멘텀을 확장창 OLS에 넣어
다음 달 S&P 500 가격지수 수익을 예측하면 역사적 평균 예측보다 표본 밖 R²가 양인가.

f = 100·(1 − Σ(y−ŷ)^2 / Σ(y−ȳ)^2)  (OOS R², %/월). 양수 = 모형이 평균보다 낫다.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SE·MDE·행 수·날짜만 출력하고 f 점값은 내지 않는다.
"""
import csv
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.resolve().parents[3]
SP = ROOT / "data/raw/sp500_yahoo_1d_20261022.csv"
DGS10 = ROOT / "data/raw/DGS10.csv"
DTB3 = ROOT / "data/raw/dtb3_fred.csv"

START_SPREAD = "1962-01-01"
MIN_TRAIN = 120
K_MDE = 2.8
BLOCK, B = 12, 2000
SEED = 610001


def load_monthly():
    # S&P daily -> month-end last trading day
    daily_d, daily_c = [], []
    with open(SP) as f:
        for r in csv.DictReader(f):
            daily_d.append(r["Date"])
            daily_c.append(float(r["Close"]))
    last = {}
    order = []
    for d, c in zip(daily_d, daily_c):
        ym = d[:7]
        if ym not in last:
            order.append(ym)
        last[ym] = (d, c)
    order.sort()
    m_dates = np.array([last[ym][0] for ym in order])
    m_close = np.array([last[ym][1] for ym in order], float)

    def asof(path, col):
        ds, vs = [], []
        with open(path) as f:
            for r in csv.DictReader(f):
                v = r[col].strip()
                if v == "":
                    continue
                ds.append(r["observation_date"])
                vs.append(float(v))
        ds, vs = np.array(ds), np.array(vs)
        out = np.full(len(m_dates), np.nan)
        maxgap = 0
        j = -1
        for i, d in enumerate(m_dates):
            while j + 1 < len(ds) and ds[j + 1] <= d:
                j += 1
            if j >= 0:
                gap = (np.datetime64(d) - np.datetime64(ds[j])).astype(int)
                out[i] = vs[j]
                maxgap = max(maxgap, gap)
        return out, maxgap

    g10, gap10 = asof(DGS10, "DGS10")
    tb3, gap3 = asof(DTB3, "DTB3")
    return m_dates, m_close, g10 - tb3, gap10, gap3


def build():
    m_dates, c, spread, gap10, gap3 = load_monthly()
    n = len(c)
    mom = np.full(n, np.nan)
    for i in range(12, n):
        mom[i] = 100.0 * np.log(c[i] / c[i - 12])
    # signal at month i, target = next month return (%/month)
    y_all = np.full(n, np.nan)
    y_all[:-1] = 100.0 * np.log(c[1:] / c[:-1])
    ok = (m_dates >= START_SPREAD) & np.isfinite(spread) & np.isfinite(mom) & np.isfinite(y_all)
    rows = []
    earlier = np.where(np.isfinite(y_all))[0]
    for i in range(1, n - 1):
        if i >= MIN_TRAIN and ok[i] and np.isfinite(spread[i - MIN_TRAIN]):
            pass
    idx = np.where(ok)[0]
    idx = idx[idx + 1 < n]
    # need 12-month momentum and spread; expanding model uses history of signal-target pairs
    X = np.column_stack([spread[idx], mom[idx]])
    y = y_all[idx]
    tgt_dates = m_dates[idx + 1]
    return m_dates, c, X, y, tgt_dates, idx, max(gap10, gap3)


def oos_predictions(X, y):
    n = len(y)
    yhat, ybench = [], []
    for k in range(MIN_TRAIN, n):
        Xt = np.column_stack([np.ones(k), X[:k]])
        beta, *_ = np.linalg.lstsq(Xt, y[:k], rcond=None)
        yhat.append(float(np.r_[1.0, X[k]] @ beta))
        ybench.append(float(y[:k].mean()))
    return np.array(yhat), np.array(ybench), y[MIN_TRAIN:]


def oos_r2(y, yhat, ybench):
    sse = ((y - yhat) ** 2).sum()
    ssb = ((y - ybench) ** 2).sum()
    return 100.0 * (1.0 - sse / ssb)


def boot(y, yhat, ybench, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for k in range(b):
        starts = rng.integers(0, n - block + 1, size=nb)
        sel = (starts[:, None] + np.arange(block)[None, :]).ravel()[:n]
        out[k] = oos_r2(y[sel], yhat[sel], ybench[sel])
    return out


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    m_dates, c, X, y, tgt_dates, idx, maxgap = build()
    yhat, ybench, yo = oos_predictions(X, y)
    n = len(yo)
    d0, d1 = tgt_dates[MIN_TRAIN], tgt_dates[-1]
    if mode == "power":
        vals = boot(yo, yhat, ybench, BLOCK, 400, SEED)
        se = float(vals.std(ddof=1))
        mde = K_MDE * se
        out = {"rows": n, "start": str(d0), "end": str(d1), "se400": round(se, 4),
               "mde": round(mde, 4), "seed": SEED, "max_asof_gap_days": int(maxgap),
               "monthly_obs": int(len(y))}
        print(json.dumps(out, ensure_ascii=False))
        return
    f = float(oos_r2(yo, yhat, ybench))
    if mode == "selftest":
        # (a) normal equations OLS matches lstsq
        k = 200
        Xt = np.column_stack([np.ones(k), X[:k]])
        b1, *_ = np.linalg.lstsq(Xt, y[:k], rcond=None)
        b2 = np.linalg.solve(Xt.T @ Xt, Xt.T @ y[:k])
        (a) = float(np.max(np.abs(b1 - b2)))
        # (b) counts, dates, finite
        dup = len(set(tgt_dates)) - len(set(tgt_dates))
        finite = bool(np.isfinite(yo).all() and np.isfinite(yhat).all())
        # (c) toy: perfect forecast -> f = 100
        toy = float(oos_r2(yo, yo, ybench))
        print(json.dumps({"a_ols_maxdiff": a, "b_rows": n, "b_first": str(d0), "b_last": str(d1),
                          "b_dup": dup, "b_finite": finite, "c_toy_f": round(toy, 4),
                          "f_main": round(f, 4)}, ensure_ascii=False))
        return
    if mode == "sens":
        half = n // 2
        sp = [float(oos_r2(yo[:half], yhat[:half], ybench[:half])),
              float(oos_r2(yo[half:], yhat[half:], ybench[half:]))]
        bl = {}
        for bb in (6, 24, 36):
            v = boot(yo, yhat, ybench, bb, 1000, SEED + bb)
            bl[str(bb)] = [round(float(v.std(ddof=1)), 4), round(float((np.abs(v - f) >= abs(f)).mean()), 4)]
        seeds = {}
        for s in (SEED + 2, SEED + 3):
            v = boot(yo, yhat, ybench, BLOCK, 1000, s)
            seeds[str(s)] = [round(float(v.std(ddof=1)), 4), round(float((np.abs(v - f) >= abs(f)).mean()), 4)]
        # subperiods
        yrs = tgt_dates[MIN_TRAIN:]
        subs = {}
        for a, b in (("1973", "1989"), ("1990", "2009"), ("2010", "2026")):
            m = (yrs >= a) & (yrs <= b + "-12-31")
            subs[a + "~" + b] = [int(m.sum()), round(float(oos_r2(yo[m], yhat[m], ybench[m])), 4)]
        # crisis excluded
        ex = ~(((yrs >= "2008-09-01") & (yrs <= "2009-06-30")) | ((yrs >= "2020-02-01") & (yrs <= "2020-06-30")))
        subs["위기제외"] = [int(ex.sum()), round(float(oos_r2(yo[ex], yhat[ex], ybench[ex])), 4)]
        # single predictors
        single = {}
        for j, nm in ((0, "spread"), (1, "mom")):
            Xs = X[:, [j]]
            yh, yb, y_o = oos_predictions(Xs, y)
            single[nm] = round(float(oos_r2(y_o, yh, yb)), 4)
        # buy and hold price index over same window
        i0 = int(np.where(m_dates <= d0)[0][-1])
        i1 = int(np.where(m_dates <= d1)[0][-1])
        sub_c = c[i0:i1 + 1]
        mult = float(sub_c[-1] / sub_c[0])
        yrs_n = (np.datetime64(d1) - np.datetime64(d0)).astype(int) / 365.25
        cagr = 100.0 * (mult ** (1.0 / yrs_n) - 1.0)
        dd = 1.0 - sub_c / np.maximum.accumulate(sub_c)
        mdd = 100.0 * float(dd.max())
        out = {"f": round(f, 4), "halves": [round(x, 4) for x in sp], "blocks": bl, "seeds": seeds,
               "subs": subs, "single": single,
               "bh": {"window": [str(m_dates[i0]), str(m_dates[i1])], "mult": round(mult, 4),
                      "cagr": round(cagr, 4), "mdd": round(mdd, 4), "years": round(yrs_n, 2)}}
        print(json.dumps(out, ensure_ascii=False))
        return
    # main
    vals = boot(yo, yhat, ybench, BLOCK, B, SEED)
    se = float(vals.std(ddof=1))
    p = float((np.abs(vals - f) >= abs(f)).mean())
    lo, hi = [round(float(x), 4) for x in np.percentile(vals, [2.5, 97.5])]
    half = n // 2
    sp = [round(float(oos_r2(yo[:half], yhat[:half], ybench[:half])), 4),
          round(float(oos_r2(yo[half:], yhat[half:], ybench[half:])), 4)]
    # same-window buy and hold
    i0 = int(np.where(m_dates <= d0)[0][-1])
    i1 = int(np.where(m_dates <= d1)[0][-1])
    sub_c = c[i0:i1 + 1]
    mult = float(sub_c[-1] / sub_c[0])
    yrs_n = (np.datetime64(d1) - np.datetime64(d0)).astype(int) / 365.25
    cagr = 100.0 * (mult ** (1.0 / yrs_n) - 1.0)
    mdd = 100.0 * float((1.0 - sub_c / np.maximum.accumulate(sub_c)).max())
    out = {"f": round(f, 4), "se": round(se, 4), "p": round(p, 4), "ci95": [lo, hi],
           "halves": sp, "rows": n, "start": str(d0), "end": str(d1),
           "seed": SEED, "block": BLOCK, "B": B,
           "bh": {"window": [str(m_dates[i0]), str(m_dates[i1])], "mult": round(mult, 4),
                  "cagr": round(cagr, 4), "mdd": round(mdd, 4), "years": round(yrs_n, 2)}}
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
