"""e498 독립 점검 — 주 판정 경로(driver.py)와 다른 코드로 다시 센다.

1) FWL 정리로 d를 다시 계산(설계행렬을 직접 다시 만들지 않는 경로).
2) 회귀 절편으로 프리미엄의 시점별 값(1928-01-03·1977-07-01·2026-10-22)을 낸다.
3) 변동성 표준화 기울기의 절편.
4) rho1·HAC(Newey-West, L=30) 표준오차 비.
5) (i) 위약 오검출: 마스크 수가 같은 무작위 집합 40회.

사용: /home/rakazo/venv/bin/python log/astro-bot/e498_verify.py
"""
import importlib.util
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "projects/astro/experiments/e498_premium_trend"
s = importlib.util.spec_from_file_location("e498d", D / "driver.py")
M = importlib.util.module_from_spec(s)
s.loader.exec_module(M)

SEED = 498004
PLACEBO = 40
HAC_L = 30


def fwl(r, Mk, u):
    X1 = np.column_stack([np.ones_like(u), Mk.astype(float), u])
    x2 = Mk.astype(float) * u
    b1 = np.linalg.lstsq(X1, r, rcond=None)[0]
    rr = r - X1 @ b1
    g1 = np.linalg.lstsq(X1, x2, rcond=None)[0]
    gg = x2 - X1 @ g1
    return float((gg @ rr) / (gg @ gg))


def coefs(r, Mk, u):
    X = M.design(Mk, u)
    b = np.linalg.lstsq(X, r, rcond=None)[0]
    return b


def hac_se(r, Mk, u, L=HAC_L):
    X = M.design(Mk, u)
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ (X.T @ r)
    e = r - X @ b
    n = len(r)
    S = np.zeros((4, 4))
    for t in range(n):
        xt = X[t][:, None]
        S += (e[t] ** 2) * (xt @ xt.T)
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        G = np.zeros((4, 4))
        for t in range(l, n):
            G += (e[t] * e[t - l]) * (X[t][:, None] @ X[t - l][None, :])
        S += w * (G + G.T)
    V = XtX_inv @ S @ XtX_inv
    return float(np.sqrt(V[3, 3] * n / (n - 4)))


def zseries(r, win=60):
    n = len(r)
    z = np.full(n, np.nan)
    for t in range(win, n):
        sd = np.std(r[t - win:t], ddof=1)
        if sd > 0:
            z[t] = r[t] / sd
    return z


def main():
    F = M.build()
    r, Mk, ugb, dates = F["r"], F["U"], F["u"], F["dates"]
    n = len(r)
    d_driver = M.slope(r, Mk, ugb)
    d_fwl = fwl(r, Mk, ugb)

    b = coefs(r, Mk, ugb)
    a_, b_, c_, d_ = [float(x) for x in b]
    prem = lambda uu: b_ + d_ * uu
    us = ugb
    pts = {"1928-01-03": prem(us[0]), "1977-07-01": prem(0.0), "2026-10-22": prem(us[-1])}

    # 원형 이동 귀무 95% 분위(판정 경로와 같은 정의)
    ns = M.null_shift(F, seed=498002, b=2000)
    lo, hi = np.quantile(ns, [0.025, 0.975])

    # z 기울기와 절편
    z = zseries(r)
    ok = np.isfinite(z)
    bz = coefs(z[ok], Mk[ok], ugb[ok])
    zprem = {"1928-01-03": float(bz[1] + bz[3] * ugb[ok][0]),
             "1977-07-01": float(bz[1]),
             "2026-10-22": float(bz[1] + bz[3] * ugb[ok][-1])}
    z_level = float(z[ok & Mk].mean() - z[ok & ~Mk].mean())

    # 지속성
    rho1 = float(np.corrcoef(r[:-1], r[1:])[0, 1])
    se_iid = M.se_iid(r, Mk, ugb)
    se_hac = hac_se(r, Mk, ugb)

    # (i) 위약 오검출
    rng = np.random.default_rng(SEED)
    cnt = int(Mk.sum())
    hits = 0
    ds = []
    for _ in range(PLACEBO):
        R = np.zeros(n, bool)
        R[rng.choice(n, cnt, replace=False)] = True
        dv = M.slope(r, R, ugb)
        ds.append(dv)
        hits += int(dv < lo or dv > hi)

    # 마스크별 기울기와 블록 부트스트랩 SE(서술)
    per = {}
    rng2 = np.random.default_rng(SEED + 1)
    nb = 400
    idxb = M.idx_blocks(rng2, n, M.BLOCK, nb)
    for k in M.NAMES6:
        Mk2 = F["m"][k]
        dv = M.slope(r, Mk2, ugb)
        bs = np.array([M.slope(r[i], Mk2[i], ugb[i]) for i in idxb])
        per[k] = [round(dv, 4), round(float(bs.std(ddof=1)), 4), int(Mk2.sum()),
                  round(float(min(1.0, 2.0 * min(np.mean(bs <= 0), np.mean(bs >= 0)))), 3)]

    out = {
        "per_mask": per,
        "d_driver": round(d_driver, 6), "d_fwl": round(d_fwl, 6),
        "d_diff": float(abs(d_driver - d_fwl)),
        "premium_at": {k: round(v, 4) for k, v in pts.items()},
        "coef_b_anchor": round(b_, 4), "coef_c": round(c_, 6),
        "z_slope": round(float(bz[3]), 6), "z_premium_at": {k: round(v, 4) for k, v in zprem.items()},
        "z_level": round(z_level, 4), "z_n": int(ok.sum()),
        "rho1": round(rho1, 5), "se_iid": round(se_iid, 4), "se_hac30": round(se_hac, 4),
        "se_hac_ratio": round(se_hac / se_iid, 4),
        "null_ci95": [round(float(lo), 4), round(float(hi), 4)],
        "placebo_hits": hits, "placebo_n": PLACEBO,
        "placebo_rate": round(hits / PLACEBO, 4),
        "placebo_d_min": round(float(min(ds)), 4), "placebo_d_max": round(float(max(ds)), 4),
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
