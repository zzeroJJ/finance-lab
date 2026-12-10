"""r178: 낙폭만 제한하는 래칭 규칙(CPPI형) 대 낙폭 맞춤 상시, 미국 계좌.

사전등록 projects/recession/prereg.md ## r178.
- 계좌: r_t = k/12 + w_t*(x_t - k/12) - 0.1*|w_t - w_{t-1}|  (%p/월)
- 래칭: V_0=1, F_t = (1-d)*max_{s<=t} V_s, w_t = clip(lam*(V_t-F_t)/V_t, 0, 1)
- 대조: c** = 낙폭 맞춤 상시 g, g는 0.005 격자 전표본 고정
- 주 통계량: f = SR(래칭) - SR(c**), f_vs_MA = SR(래칭) - SR(r019)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import rf_leg as R  # noqa: E402

COST = 0.1
BLOCK = 120
REPS = 2000
GRID_D = [0.15, 0.20, 0.25]
GRID_LAM = [2, 3, 4]


def latch_weights(x, k, d, lam, cost=COST, cap=1.0):
    """래칭 낙폭 한도 규칙. 노출은 t월 말 가치로 정해 t+1월에 적용.

    k는 상수(%p/월) 또는 월별 현금 수익 배열.
    """
    n = len(x)
    kk = np.full(n, float(k)) if np.isscalar(k) else np.asarray(k, dtype=float)
    w = np.zeros(n)
    val = np.zeros(n + 1)
    val[0] = 1.0
    peak = 1.0
    for t in range(n):
        floor = (1.0 - d) * peak
        cush = max(val[t] - floor, 0.0)
        w[t] = float(np.clip(lam * cush / val[t], 0.0, cap)) if val[t] > 0 else 0.0
        prev = w[t - 1] if t > 0 else w[t]
        r = kk[t] + w[t] * (x[t] - kk[t]) - cost * abs(w[t] - prev)
        val[t + 1] = val[t] * (1.0 + r / 100.0)
        peak = max(peak, val[t + 1])
    return w


def account(w, x, k, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return k + w * (x - k) - cost * np.abs(w - prev)


def account_var(w, x, c, cost=COST):
    """시변 현금 수익 c(%p/월) 판본."""
    prev = np.concatenate(([w[0]], w[:-1]))
    return c + w * (x - c) - cost * np.abs(w - prev)


def bench(r_rule, x, k):
    g = R.fit_g(r_rule, x, k)
    return g, k + g * (x - k)


def boot_f(r, b, seed, reps=REPS, block=BLOCK):
    n = len(r)
    nb = n // block
    rt = r[: nb * block].reshape(nb, block)
    bt = b[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = P.sr(rt[pick].ravel()) - P.sr(bt[pick].ravel())
    return float((out <= 0.0).mean()), float(out.std(ddof=1))


def halves(r, b):
    h = len(r) // 2
    return P.sr(r[:h]) - P.sr(b[:h]), P.sr(r[h:]) - P.sr(b[h:])


def uw_months(r):
    v = np.cumprod(1.0 + r / 100.0)
    peak = np.maximum.accumulate(v)
    under = v < peak
    best = cur = 0
    for u in under:
        cur = cur + 1 if u else 0
        best = max(best, cur)
    return best


def main_rule(ser, x, k, seed=178100):
    w = latch_weights(x, k, 0.20, 3)
    r = account(w, x, k)
    g, b = bench(r, x, k)
    p, sd = boot_f(r, b, seed)
    h1, h2 = halves(r, b)
    out = dict(sr=P.sr(r), sr_c=P.sr(b), f=P.sr(r) - P.sr(b), g=g,
               p=p, mde=2.8 * sd, half1=h1, half2=h2,
               mdd=P.mdd(r), mdd_c=P.mdd(b), cagr=P.cagr(r), cagr_c=P.cagr(b),
               expo=float(w.mean()), zero_months=int((w <= 1e-12).sum()),
               turnover=float(np.abs(w - np.concatenate(([w[0]], w[:-1]))).mean()),
               uw=uw_months(r), uw_c=uw_months(b), uw_b0=uw_months(x))
    return out, w, r, b


def ma_rule(ser, x, k, span=10, band=0.0, seed=178150):
    w = R.rule_w(ser, span, band)
    r = account(w, x, k)
    g, b = bench(r, x, k)
    p, sd = boot_f(r, b, seed)
    h1, h2 = halves(r, b)
    return dict(sr=P.sr(r), sr_c=P.sr(b), f=P.sr(r) - P.sr(b), g=g, p=p,
                mde=2.8 * sd, half1=h1, half2=h2, mdd=P.mdd(r),
                cagr=P.cagr(r), expo=float(w.mean()))


def shuffle_blocks(x, block, rng):
    n = len(x)
    nb = n // block
    idx = rng.permutation(nb)
    out = np.concatenate([x[i * block:(i + 1) * block] for i in idx])
    rest = x[nb * block:]
    return np.concatenate([out, rest])


def selftest_false_positive(x, k, seed=178400, n_reps=40, boot_reps=400):
    rng = np.random.default_rng(seed)
    hits = 0
    fs = []
    for j in range(n_reps):
        xp = shuffle_blocks(x, 18, rng)
        w = latch_weights(xp, k, 0.20, 3)
        r = account(w, xp, k)
        g, b = bench(r, xp, k)
        f = P.sr(r) - P.sr(b)
        p, _ = boot_f(r, b, seed + j, reps=boot_reps)
        fs.append(f)
        if f > 0 and p < .025:
            hits += 1
    return hits / float(n_reps), float(np.mean(fs))


def selftest_oracle(x, k):
    n = len(x)
    w = (x > k).astype(float)
    r = account(w, x, k)
    g, b = bench(r, x, k)
    return P.sr(r) - P.sr(b)
