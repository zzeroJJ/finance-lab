"""r007: 실현변동성 타깃 노출 조절.

신호: sigma_hat_t = 직전 W개월 월 로그수익 SD x sqrt(12) (연율).
노출: w_{t+1} = clip(s_target / sigma_hat_t, 0, 2). s_target은 mean(w)=1 정규화.
벤치마크: w=1.

귀무(모형): mu_t = lambda * sigma_t (조건부 샤프 일정). 500회 생성.
  이 세상에서도 변동성 군집 때문에 변동성 타깃의 샤프가 벤치마크보다 기계적으로 높다.
  그래서 판정 통계량은 d_sr - median(d_sr_null) = d_sr_timing.
  가중치 원형 이동 귀무는 이 통계량에 쓰지 않는다(자기검정에서 위양성 .767로 실패).
"""
import json
import sys
from pathlib import Path

import numpy as np

REPO = Path(__file__).resolve().parents[4]
RAW = REPO / "data" / "raw"
HERE = Path(__file__).resolve().parent
START, END = "1928-01", "2026-09"
COST = 0.0010
CAP = 2.0
WINDOWS = [6, 12, 36]
PRIMARY_W = 12
NSIM_NULL = 500
NSIM_POWER = 200
GAMMA_POWER = 0.10


def ff_monthly():
    text = (RAW / "F-F_Research_Data_Factors.csv").read_text(errors="ignore")
    out = []
    for line in text.splitlines():
        p = [x.strip() for x in line.split(",")]
        if len(p) != 5 or not p[0].isdigit() or len(p[0]) != 6:
            continue
        try:
            mkt, rf = float(p[1]), float(p[4])
        except ValueError:
            continue
        out.append((f"{p[0][:4]}-{p[0][4:]}", (mkt + rf) / 100.0, rf / 100.0))
    return out


def series():
    rows = [r for r in ff_monthly() if START <= r[0] <= END]
    ym = [r[0] for r in rows]
    mkt = np.array([r[1] for r in rows])
    rf = np.array([r[2] for r in rows])
    return ym, mkt, rf


def sigma_hat(ret, w):
    lg = np.log1p(ret)
    n = len(lg)
    s = np.full(n, np.nan)
    for t in range(w - 1, n):
        s[t] = np.std(lg[t - w + 1:t + 1], ddof=1) * np.sqrt(12.0)
    return s


def normalize(s, cap=CAP):
    ok = ~np.isnan(s)
    lo, hi = 1e-6, 10.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if np.mean(np.clip(mid / s[ok], 0, cap)) < 1.0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def weights(s, cap=CAP):
    tgt = normalize(s, cap)
    w = np.clip(tgt / s, 0, cap)
    w = np.where(np.isnan(s), np.nan, w)
    w[:int(np.argmax(~np.isnan(s)))] = 0.0
    return w


def port(w, mkt, rf):
    dw = np.abs(np.diff(np.concatenate([[0.0], w])))
    return w * mkt + (1.0 - w) * rf - COST * dw


def stats(r, rf):
    ex = r - rf
    sr = ex.mean() / ex.std(ddof=1) * np.sqrt(12.0)
    idx = np.cumprod(1.0 + r)
    peak = np.maximum.accumulate(idx)
    mdd = float((idx / peak - 1.0).min())
    a = 12.0 / len(r) * np.log1p(r).sum()
    return sr, mdd, a


def d_sr_of(mkt, rf, w):
    ok = ~np.isnan(w)
    m, rr, ww = mkt[ok], rf[ok], w[ok]
    sr = stats(port(ww, m, rr), rr)[0]
    sr0 = stats(m, rr)[0]
    return sr - sr0, (m, rr, ww)


def hac_slope(y, x, lag=12):
    """y_t = a + b*x_{t-1} + e, HAC(Newey-West) 표준오차."""
    xl = x[:-1]
    yv = y[1:]
    n = len(yv)
    X = np.column_stack([np.ones(n), xl])
    XtX_inv = np.linalg.inv(X.T @ X)
    beta = XtX_inv @ (X.T @ yv)
    e = yv - X @ beta
    S = (X * e[:, None]).T @ (X * e[:, None])
    for L in range(1, lag + 1):
        wgt = 1.0 - L / (lag + 1.0)
        A = (X[L:] * e[L:, None]).T @ (X[:-L] * e[:-L, None])
        S += wgt * (A + A.T)
    V = XtX_inv @ S @ XtX_inv
    return float(beta[1]), float(np.sqrt(V[1, 1]))


def simulate(lam, gam, sigma_m, seed, w):
    rng = np.random.default_rng(seed)
    eps = rng.standard_normal(len(sigma_m))
    sbar = sigma_m.mean()
    mu = lam * sigma_m + gam * (sbar - sigma_m)
    rm = mu + sigma_m * eps
    s = sigma_hat(rm, w)
    wt = weights(s, CAP)
    ok = ~np.isnan(s)
    m, rr, ww = rm[ok], np.zeros(ok.sum()), wt[ok]
    sr = stats(port(ww, m, rr), rr)[0]
    sr0 = stats(m, rr)[0]
    zz = (s[ok] - s[ok].mean()) / s[ok].std(ddof=1)
    bb, ss = hac_slope(m - rr, zz)
    return sr - sr0, bb


def main():
    ym, mkt, rf = series()
    sr_bh, mdd_bh, a_bh = stats(mkt, rf)
    s_obs = {w: sigma_hat(mkt, w) for w in WINDOWS}
    outs = {}
    for w in WINDOWS:
        s = s_obs[w]
        ok = ~np.isnan(s)
        sigma_m = s[ok] / np.sqrt(12.0)
        lam = sr_bh / np.sqrt(12.0)
        nl = [simulate(lam, 0.0, sigma_m, 1000000 + i, w) for i in range(NSIM_NULL)]
        pl = [simulate(lam, GAMMA_POWER, sigma_m, 2000000 + i, w) for i in range(NSIM_POWER)]
        null = np.array([x[0] for x in nl])
        power = np.array([x[0] for x in pl])
        null_b = np.array([x[1] for x in nl])
        power_b = np.array([x[1] for x in pl])
        wt = weights(s, CAP)
        okm = ~np.isnan(s)
        mt, rt, wtm = mkt[okm], rf[okm], wt[okm]
        obs, (m, rr, ww) = d_sr_of(mt, rt, wtm)
        p = (1.0 + np.sum(null >= obs)) / (1.0 + len(null))
        med = float(np.median(null))
        timing = obs - med
        p_t = (1.0 + np.sum(null - med >= timing)) / (1.0 + len(null))
        det = float((power - med >= np.quantile(null - med, 0.95)).mean())
        half = len(ww) // 2
        t1 = d_sr_of(m[:half], rr[:half], ww[:half])[0] - med
        t2 = d_sr_of(m[half:], rr[half:], ww[half:])[0] - med
        z = (s[ok] - s[ok].mean()) / s[ok].std(ddof=1)
        ex = m - rr
        b, se = hac_slope(ex, z)
        turn = np.abs(np.diff(np.concatenate([[0.0], ww])))
        outs[w] = dict(
            n=int(len(ww)), mean_w=float(ww.mean()), max_w=float(ww.max()), min_w=float(ww.min()),
            avg_turnover=float(turn.mean()), sr=float(stats(port(ww, m, rr), rr)[0]),
            sr_bh=float(stats(m, rr)[0]), d_sr=float(obs),
            mdd=float(stats(port(ww, m, rr), rr)[1]), mdd_bh=float(stats(m, rr)[1]),
            d_mdd=float(stats(port(ww, m, rr), rr)[1] - stats(m, rr)[1]),
            a=float(stats(port(ww, m, rr), rr)[2] * 100), a_bh=float(stats(m, rr)[2] * 100),
            d_a=float((stats(port(ww, m, rr), rr)[2] - stats(m, rr)[2]) * 100),
            null_med=med, null_sd=float(null.std(ddof=1)),
            null_q95=float(np.quantile(null, 0.95)),
            d_sr_timing=float(timing), p_mech=float(p), p_timing=float(p_t),
            mde_emp=float(np.quantile(null - med, 0.95)),
            null_b_med=float(np.median(null_b)),
            null_b_q05=float(np.quantile(null_b, 0.05)),
            power_b_det=float((power_b <= np.quantile(null_b, 0.05)).mean()),
            timing_h1=float(t1), timing_h2=float(t2),
            slope_b=float(b), slope_se=float(se), slope_t=float(b / se),
            power_det=det, power_med_timing=float(np.median(power) - med),
            mde80=float(np.quantile(null - med, 0.95) + 0.8416 * np.std(null - med, ddof=1)),
        )
    return dict(design="r007 vol target v2", start=START, end=END, cost=COST, cap=CAP,
                windows=WINDOWS, primary=PRIMARY_W, nsim_null=NSIM_NULL,
                nsim_power=NSIM_POWER, gamma_power=GAMMA_POWER,
                sr_bh=float(sr_bh), mdd_bh=float(mdd_bh), a_bh=float(a_bh * 100),
                results={str(k): v for k, v in outs.items()})


DIAG = ("n", "mean_w", "avg_turnover", "null_med", "null_sd", "null_q95", "mde_emp", "power_det",
        "null_b_med", "null_b_q05", "power_b_det",
        "power_med_timing", "mde80")

if __name__ == "__main__":
    o = main()
    if "--null" in sys.argv:
        print(json.dumps({k: v for k, v in o.items() if k != "results"}, indent=2))
        for k, v in o["results"].items():
            print(k, {kk: v[kk] for kk in DIAG})
    else:
        print(json.dumps(o, indent=2))
