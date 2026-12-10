"""r177: 미국 계좌의 샤프 우위는 현금 금리 몫인가.

사전등록 projects/recession/prereg.md ## r177.
계좌: r_t = κ/12 + w_t*(x_t - κ/12) - 0.1*|w_t - w_{t-1}|  (%p/월, κ는 연 % 고정)
대조: c** = κ/12 + g*(x_t - κ/12), g는 규칙 MDD에 맞춤(0.005 격자, 전표본 고정)
주 통계량: f(κ) = SR(규칙) - SR(c**)
판정: f(κ̄)>0, 블록(120) 짝 p<.025, 반쪽 둘 다>0, κ 격자 0~8% 비증가, f(4.05)>0
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

COST = 0.1
BLOCK = 120
REPS = 2000
KGRID = [round(0.5 * i, 1) for i in range(17)]      # 0.0 ~ 8.0
KBAR_DIGITS = 3


def sr_ex(acc, rf):
    e = acc - rf
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def fit_g(r, x, k, target=None):
    """c**의 MDD를 규칙 MDD에 맞추는 g (0.005 격자)."""
    if target is None:
        target = P.mdd(r)
    grid = np.arange(0.0, 1.2001, 0.005)
    return float(min(grid, key=lambda gg: abs(P.mdd(k + gg * (x - k)) - target)))


def account_k(w, x, k, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return k + w * (x - k) - cost * np.abs(w - prev)


def f_at(w, x, k, seed=177300):
    r = account_k(w, x, k)
    g = fit_g(r, x, k)
    c = k + g * (x - k)
    return dict(f=P.sr(r) - P.sr(c), sr=P.sr(r), sr_c=P.sr(c), g=g,
                mdd=P.mdd(r), mdd_c=P.mdd(c), cagr=P.cagr(r), cagr_c=P.cagr(c),
                expo=float(w.mean()))


def boot_k(w, x, k, seed=177300, reps=REPS, block=BLOCK):
    """120개월 블록 짝 부트스트랩. g는 전표본 고정."""
    r = account_k(w, x, k)
    g = fit_g(r, x, k)
    c = k + g * (x - k)
    n = len(r)
    nb = n // block
    rt = r[:nb * block].reshape(nb, block)
    ct = c[:nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = P.sr(rt[pick].ravel()) - P.sr(ct[pick].ravel())
    p = float((out <= 0.0).mean())
    return p, float(out.std(ddof=1)), out


def halves(w, x, k):
    r = account_k(w, x, k)
    g = fit_g(r, x, k)
    c = k + g * (x - k)
    h = len(r) // 2
    return P.sr(r[:h]) - P.sr(c[:h]), P.sr(r[h:]) - P.sr(c[h:])


def rule_w(ser, span, band, partial=1.0):
    return M.weights_long(ser, span=span, band=band, hold=1, delay=1, partial=partial)


RULES = {
    "r019": dict(span=10, band=0.0, seed=177100),
    "r152": dict(span=10, band=0.02, seed=177200),
}
EXTRA = {
    "MA6": dict(span=6, band=0.0),
    "MA8": dict(span=8, band=0.0),
    "partial50": dict(span=10, band=0.0, partial=0.5),
}


def build():
    ser = P.us()
    x = ser["x"]
    rf = ser["cash"]
    kbar = round(float(np.mean(rf) * 12.0), KBAR_DIGITS)
    return ser, x, rf, kbar


def reproduction(ser, x, rf):
    """κ를 시계열 F-F RF로 둔 판본이 r152 수치를 내는지."""
    w = rule_w(ser, 10, 0.02)
    r = w * x + (1.0 - w) * rf - COST * np.abs(w - np.concatenate(([w[0]], w[:-1])))
    g = fit_g(r, x, rf)
    c = rf + g * (x - rf)
    dots = {"sr": P.sr(r), "sr_c": P.sr(c), "g": g, "mdd": P.mdd(r),
            "dsr_b0": P.sr(r) - P.sr(x), "p_b0": P.block_p(r, x, BLOCK, REPS, 177201)}
    h = len(r) // 2
    dots["half1_b0"] = P.sr(r[:h]) - P.sr(x[:h])
    dots["half2_b0"] = P.sr(r[h:]) - P.sr(x[h:])
    return dots


def selftest_pos(w, x, kbar, seed=177400):
    rng = np.random.default_rng(seed)
    hits = 0
    fs = []
    for j in range(40):
        wp = rng.permutation(w)
        p, _, _ = boot_k(wp, x, kbar, seed=177400 + j, reps=400)
        f = f_at(wp, x, kbar)["f"]
        fs.append(f)
        if f > 0 and p < .025:
            hits += 1
    return hits / 40.0, float(np.mean(fs))


def selftest_oracle(x, kbar):
    k = kbar / 12.0
    w = (x > k).astype(float)
    return f_at(w, x, kbar)["f"]
