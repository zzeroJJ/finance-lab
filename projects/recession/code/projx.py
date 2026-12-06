"""r093~r102 공통 모듈: 조합 5판본 + 논문 5판본.

사전등록 projects/recession/prereg.md ## r093~r097, ## r098~r102.

계좌 규약(모든 판본 공통)
- x = 자산 총수익(%), cash = 무위험 월수익(%), w = 노출
- 계좌: r_t = w_t*x_t + (1-w_t)*cash_t - 0.1*|w_t - w_{t-1}|
- 대조: B0 = 전액 투자(x), c** = 같은 낙폭의 상시 노출(g*x + (1-g)*cash)
- 판정: ΔSR>0, 블록(120) p<.05, 반쪽 둘 다>0, SR>SR(c**)

이렇게 두면 현금 금리를 넣어도 B0가 부풀지 않는다. r083~r087은 cash=0이라 같은 식이 된다.
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
BUNDLE = os.path.join(RAW, "global_index_bundle_20261022")

sys.path.insert(0, os.path.join(ROOT, "projects", "recession", "experiments", "r016"))
import decade as D  # noqa: E402

COST = 0.1
BLOCK = 120
REPS = 2000
MONTHLY = ["se", "ca", "ch", "fr", "gb", "it", "nl", "jp", "au", "de", "kr"]
ETF5 = {"SPY": "spy_yahoo_1d.csv", "TLT": "tlt_yahoo_1d.csv", "IEF": "ief_yahoo_1d.csv",
        "GLD": "gld_yahoo_1d.csv", "DBC": "dbc_yahoo_1d.csv"}


def mk(ymd):
    return int(ymd[:4]) * 12 + int(ymd[5:7]) - 1


def ym(k):
    return "%04d-%02d" % (k // 12, k % 12 + 1)


def _cols(head):
    h = [c.strip().lower() for c in head]
    ic = h.index("close") if "close" in h else (h.index("value") if "value" in h else (1 if len(h) == 2 else 4))
    ia = h.index("adjclose") if "adjclose" in h else ic
    return ic, ia


def month_end(path, col="close"):
    """일별 파일에서 월별 마지막 종가. 월평균이 아니라 월말을 쓴다(분산 과소평가 방지)."""
    out = {}
    head = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            c = line.strip().split(",")
            if head is None:
                head = c
                ic, ia = _cols(c)
                ci = ic if col == "close" else ia
                continue
            if len(c) <= ci:
                continue
            try:
                out[mk(c[0])] = float(c[ci])
            except ValueError:
                continue
    return out


def cash_monthly():
    by_m = {}
    with open(os.path.join(RAW, "tb3ms_fred.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2:
                continue
            try:
                by_m[mk(c[0])] = float(c[1])
            except ValueError:
                continue
    return {k: v / 12.0 for k, v in by_m.items()}


CMAP = cash_monthly()


def cash_vec(months):
    out = np.zeros(len(months))
    last = 0.0
    for i, m in enumerate(months):
        last = CMAP.get(int(m), last)
        out[i] = last
    return out


def from_px(px, cash=True):
    keys = sorted(px)
    p = np.array([px[k] for k in keys])
    x = np.zeros(len(p))
    x[1:] = 100.0 * (p[1:] / p[:-1] - 1.0)
    return {"month": np.array(keys), "price": p, "x": x,
            "cash": cash_vec(keys) if cash else np.zeros(len(keys))}


def us(cash=True):
    """decade.load_us의 x는 Mkt-RF다. 총수익으로 바꾼다."""
    s = D.load_us()
    out = {"month": s["month"], "price": s["price"],
           "x": s["x"] + s["cash"], "cash": s["cash"] if cash else np.zeros(len(s["month"]))}
    return out


def country(cc):
    return from_px(month_end(os.path.join(BUNDLE, cc + ".csv")))


def ma_f(price, span):
    n = len(price)
    f = np.full(n, np.nan)
    for i in range(span - 1, n):
        f[i] = 100.0 * np.log(price[i] / price[i - span + 1:i + 1].mean())
    return f


def ema_f(price, span=10):
    a = 2.0 / (span + 1.0)
    e = np.empty(len(price))
    e[0] = price[0]
    for i in range(1, len(price)):
        e[i] = a * price[i] + (1 - a) * e[i - 1]
    f = 100.0 * np.log(price / e)
    f[:span] = np.nan
    return f


def weights_ma(f, band=0.0):
    n = len(f)
    w = np.ones(n)
    state = 1
    for t in range(n):
        ft = f[t]
        nxt = min(t + 1, n - 1)
        if np.isnan(ft):
            w[nxt] = state
            continue
        if state == 1 and ft < -abs(band):
            state = 0
        elif state == 0 and ft >= 0.0:
            state = 1
        w[nxt] = state
    return w


def autocorr(r, win=24):
    out = np.full(len(r), np.nan)
    for i in range(win, len(r)):
        v = r[i - win:i]
        if v.std() == 0 or np.isnan(v).any():
            out[i] = 0.0
            continue
        out[i] = float(np.corrcoef(v[:-1], v[1:])[0, 1])
    return out


def sr(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s else 0.0


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def cagr(r):
    n = len(r)
    return float((np.prod(1.0 + r / 100.0) ** (12.0 / n) - 1.0) * 100.0)


def block_p(r, b, block=BLOCK, reps=REPS, seed=343000):
    n = len(r)
    nb = n // block
    if nb < 2:
        return 1.0
    rt = r[: nb * block].reshape(nb, block)
    bt = b[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = sr(rt[pick].ravel()) - sr(bt[pick].ravel())
    return float((out <= 0.0).mean())


def account(ser, w, idx=None):
    if idx is None:
        idx = np.arange(len(ser["month"]))
    x = ser["x"][idx]
    c = ser["cash"][idx]
    ww = w[idx]
    prev = np.concatenate(([ww[0]], ww[:-1]))
    return ww * x + (1.0 - ww) * c - COST * np.abs(ww - prev)


def evaluate(r, ser, w, idx, seed=343000, block=BLOCK):
    x = ser["x"][idx]
    c = ser["cash"][idx]
    b = x
    target = mdd(r)
    grid = np.arange(0.0, 1.2001, 0.005)
    g = float(min(grid, key=lambda gg: abs(mdd(gg * x + (1 - gg) * c) - target)))
    b_dd = g * x + (1 - g) * c
    half = len(idx) // 2
    ww = w[idx]
    return dict(n=int(len(idx)), start=ym(int(ser["month"][idx[0]])),
                end=ym(int(ser["month"][idx[-1]])),
                dsr=sr(r) - sr(b), p=block_p(r, b, block, REPS, seed),
                half1=sr(r[:half]) - sr(b[:half]), half2=sr(r[half:]) - sr(b[half:]),
                sr=sr(r), sr_b0=sr(b), sr_cdd=sr(b_dd), g_dd=g,
                cagr=cagr(r), cagr_b0=cagr(b), mdd=target, mdd_b0=mdd(b),
                expo=float(ww.mean()), cash_share=float((1 - ww).mean()))


def panel_account(pairs):
    """나라별 규칙 계좌를 월별 동일가중으로 합친다. 없는 달은 있는 나라만 평균."""
    allm = sorted(set().union(*[set(p[0]) for p in pairs]))
    acc = {m: [] for m in allm}
    csh = {m: [] for m in allm}
    exc = {m: [] for m in allm}
    wts = {m: [] for m in allm}
    for months, w, ser in pairs:
        r_i = account(ser, w)
        for j, m in enumerate(months):
            acc[int(m)].append(float(r_i[j]))
            csh[int(m)].append(float(ser["cash"][j]))
            exc[int(m)].append(float(ser["x"][j]))
            wts[int(m)].append(float(w[j]))
    mm = np.array([m for m in allm if len(acc[m]) >= 5])
    out = {"month": mm,
           "x": np.array([float(np.mean(exc[m])) for m in mm]),
           "cash": np.array([float(np.mean(csh[m])) for m in mm]),
           "r": np.array([float(np.mean(acc[m])) for m in mm]),
           "w": np.array([float(np.mean(wts[m])) for m in mm])}
    return out


def country_pairs(rule, codes=MONTHLY, cash=True):
    out = []
    for cc in codes:
        ser = country(cc) if cash else from_px(month_end(os.path.join(BUNDLE, cc + ".csv")), cash=False)
        w = rule(ser)
        ok = ~np.isnan(w)
        first = int(np.argmax(ok))
        sl = {k: v[first:] for k, v in ser.items()}
        out.append((sl["month"], w[first:], sl))
    return out


def panel_eval(panel, seed, block=BLOCK, extra=None):
    idx = np.arange(len(panel["month"]))
    w = panel["w"]
    r = panel["r"]
    return evaluate(r, panel, w, idx, seed=seed, block=block)


def holm(ps):
    idx = np.argsort(ps)
    m = len(ps)
    adj = np.empty(m)
    run = 0.0
    for rank, j in enumerate(idx):
        run = max(run, min(1.0, (m - rank) * float(ps[j])))
        adj[j] = run
    return adj


def ess(rs):
    from itertools import combinations
    cs = [float(np.corrcoef(a, b)[0, 1]) for a, b in combinations(rs, 2)]
    m = len(cs)
    rbar = float(np.mean(cs))
    return max(1.0, min(m, m / (1.0 + (m - 1.0) * max(0.0, rbar)))), rbar

def evaluate_raw(r, b, cash, months, seed=343000, block=BLOCK):
    """계좌 수익 r과 대조 수익 b를 직접 받는 판정. c**는 b를 상수 배율로 줄여 낙폭을 맞춘다."""
    target = mdd(r)
    grid = np.arange(0.0, 1.2001, 0.005)
    g = float(min(grid, key=lambda gg: abs(mdd(gg * b + (1 - gg) * cash) - target)))
    b_dd = g * b + (1 - g) * cash
    half = len(r) // 2
    return dict(n=int(len(r)), start=ym(int(months[0])), end=ym(int(months[-1])),
                dsr=sr(r) - sr(b), p=block_p(r, b, block, REPS, seed),
                half1=sr(r[:half]) - sr(b[:half]), half2=sr(r[half:]) - sr(b[half:]),
                sr=sr(r), sr_b0=sr(b), sr_cdd=sr(b_dd), g_dd=g,
                cagr=cagr(r), cagr_b0=cagr(b), mdd=target, mdd_b0=mdd(b))
