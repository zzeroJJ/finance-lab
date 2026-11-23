"""r027: 거시 상태의 낙폭 증분 — 과거 가격 상태(F1)와 맞붙이기.

사전등록 projects/recession/prereg.md ## r027. 판정 전에 잠근 문턱만 쓴다.
y_t = 향후 12개월 B0 계좌 최대낙폭(%). F1 = vol12, ddpeak. F2 = spread, cape, dunemp, ipyoy.
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import probe as P  # noqa: E402

D = P.D
RAW = P.RAW

HAC = 18
BLOCK = 120
REPS = 2000
SEED = 271127
HALF = 0.5


def chi2_sf(x, df):
    """자유도 1, 2, 4의 닫힌 형태(작은 표본 보정 없음)."""
    if df == 1:
        import math
        return float(math.erfc(math.sqrt(x / 2.0)))
    if df == 2:
        return float(np.exp(-x / 2.0))
    if df == 4:
        return float(np.exp(-x / 2.0) * (1.0 + x / 2.0))
    raise ValueError(df)


def ols(y, X):
    X1 = np.column_stack([np.ones(len(y)), X])
    b, *_ = np.linalg.lstsq(X1, y, rcond=None)
    e = y - X1 @ b
    sst = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - float((e ** 2).sum()) / sst
    return b, e, r2, X1


def nw_cov(X1, e, L=HAC):
    k = X1.shape[1]
    inv = np.linalg.inv(X1.T @ X1)
    S = np.zeros((k, k))
    S0 = (X1 * e[:, None])
    for l in range(L + 1):
        w = 1.0 - l / (L + 1.0)
        if l == 0:
            G = S0.T @ S0
        else:
            A = S0[l:].T @ S0[:-l]
            G = A + A.T
        S += w * G
    return inv @ S @ inv


def wald(y, X, block):
    """block = 더한 변수의 열 번호(0부터, 절편 제외). 반환 (chi2, p, b, t)."""
    b, e, r2, X1 = ols(y, X)
    V = nw_cov(X1, e)
    idx = [c + 1 for c in block]
    bs = b[idx]
    Vs = V[np.ix_(idx, idx)]
    chi = float(bs @ np.linalg.solve(Vs, bs))
    p = chi2_sf(chi, len(idx))
    t = bs / np.sqrt(np.diag(Vs))
    return chi, p, r2, bs, t


def dR2(y, Xf1, Xf2):
    _, _, r1, _ = ols(y, Xf1)
    _, _, r12, _ = ols(y, np.column_stack([Xf1, Xf2]))
    _, _, r2, _ = ols(y, Xf2)
    return r12 - r1, r12 - r2, r1, r2, r12


def boot_q05(y, Xf1, Xf2, reps=REPS, seed=SEED):
    n = len(y)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / BLOCK))
    starts_max = n - BLOCK
    out = np.empty(reps)
    for r in range(reps):
        st = rng.integers(0, starts_max + 1, nb)
        idx = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        d21, _, _, _, _ = dR2(y[idx], Xf1[idx], Xf2[idx])
        out[r] = d21
    return {"q05": float(np.percentile(out, 5)), "q50": float(np.percentile(out, 50)),
            "q95": float(np.percentile(out, 95)), "mean": float(out.mean())}


def build():
    us = D.load_us()
    month = us["month"]
    ret = us["x"] + us["cash"]
    n = len(month)
    V = np.cumprod(1.0 + ret / 100.0)

    unrate = P.ser_csv(os.path.join(RAW, "unrate_fred.csv"), 1)
    baa = P.ser_csv(os.path.join(RAW, "baa_fred.csv"), 1)
    cape, gs10 = {}, {}
    with open(os.path.join(RAW, "shiller_ie_data_monthly.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 5:
                continue
            k = D.mk(c[0])
            try:
                cape[k] = float(c[4])
            except ValueError:
                pass
            try:
                gs10[k] = float(c[3])
            except ValueError:
                pass
    ip = P.indpro_final()
    vix = P.ser_csv(os.path.join(RAW, "cboe_vix_history.csv"), 4, fmt="mdy")

    def look(d, i, shift=0):
        k = month[i] - shift
        return d.get(k, np.nan)

    y = np.full(n, np.nan)
    for i in range(0, n - 12):
        V0 = V[i]
        path = np.array([V0] + [V[i + j] for j in range(1, 13)])
        peak = np.maximum.accumulate(path)
        y[i] = -100.0 * float((path / peak - 1.0).min())

    vol12 = np.full(n, np.nan)
    for i in range(11, n):
        vol12[i] = ret[i - 11:i + 1].std(ddof=1)
    ddpeak = 100.0 * (1.0 - V / np.maximum.accumulate(V))

    spread = np.array([look(baa, i) - look(gs10, i) for i in range(n)])
    cape_a = np.array([look(cape, i) for i in range(n)])
    dunemp = np.array([look(unrate, i, 1) - look(unrate, i, 13) for i in range(n)])
    ipyoy = np.array([100.0 * (look(ip, i, 1) / look(ip, i, 13) - 1.0) for i in range(n)])
    vix_a = np.array([look(vix, i) for i in range(n)])

    ok = np.isfinite(np.column_stack([y, vol12, ddpeak, spread, cape_a, dunemp, ipyoy])).all(1)
    idx = np.flatnonzero(ok)
    return {"month": month, "ret": ret, "V": V, "y": y, "vol12": vol12, "ddpeak": ddpeak,
            "spread": spread, "cape": cape_a, "dunemp": dunemp, "ipyoy": ipyoy,
            "vix": vix_a, "idx": idx}


def main():
    d = build()
    idx = d["idx"]
    y = d["y"][idx]
    F1 = np.column_stack([d["vol12"][idx], d["ddpeak"][idx]])
    F2 = np.column_stack([d["spread"][idx], d["cape"][idx], d["dunemp"][idx], d["ipyoy"][idx]])
    X = np.column_stack([F1, F2])
    n = len(y)

    d21, d12, r_f1, r_f2, r_full = dR2(y, F1, F2)
    chi21, p21, _, b21, t21 = wald(y, X, [2, 3, 4, 5])
    chi12, p12, _, b12, t12 = wald(y, X, [0, 1])
    bq = boot_q05(y, F1, F2)

    half = n // 2
    dh = [dR2(y[:half], F1[:half], F2[:half])[0], dR2(y[half:], F1[half:], F2[half:])[0]]

    a_core = (d21 > 0) and (p21 < .05) and (bq["q05"] > 0)
    a_half = all(v > 0 for v in dh)
    b_core = (d12 > 0) and (p12 < .05)
    bq12 = boot_q05(y, F2, F1, seed=SEED + 1)
    b_core = b_core and (bq12["q05"] > 0)
    b_half = dR2(y[:half], F2[:half], F1[:half])[1] > 0 and dR2(y[half:], F2[half:], F1[half:])[1] > 0

    if a_core and not a_half:
        verdict = "미확정"
    elif not a_core:
        verdict = "정보 없음"
    else:
        verdict = "정보 있음" if d21 > d12 else "정보 없음"

    # 서술: VIX 패널 (1990-01 이후), 판정 밖
    vm = np.array([d["vix"][i] for i in idx])
    okv = np.isfinite(vm)
    yv, F1v, F2v = y[okv], F1[okv], F2[okv]
    Xv = np.column_stack([F1v, F2v, vm[okv]])
    dvx = dR2(yv, np.column_stack([F1v, F2v]), vm[okv].reshape(-1, 1))
    vix_first = D.ym_str(int(d["month"][idx[okv][0]]))
    vix_last = D.ym_str(int(d["month"][idx[okv][-1]]))

    out = {
        "experiment": "r027",
        "window_start": D.ym_str(int(d["month"][idx[0]])),
        "window_end_target": D.ym_str(int(d["month"][idx[-1]] + 12)),
        "n_months": int(n),
        "y_mean": float(y.mean()),
        "y_median": float(np.median(y)),
        "r2_f1": r_f1, "r2_f2": r_f2, "r2_full": r_full,
        "dR2_21": d21, "dR2_12": d12,
        "wald_21": {"chi2": chi21, "df": 4, "p": p21},
        "wald_12": {"chi2": chi12, "df": 2, "p": p12},
        "boot_21": bq, "boot_12": bq12,
        "halves_21": dh,
        "halves_12": [dR2(y[:half], F2[:half], F1[:half])[1], dR2(y[half:], F2[half:], F1[half:])[1]],
        "half_split_month": D.ym_str(int(d["month"][idx[half]])),
        "coef_added_f2": dict(zip(["spread", "cape", "dunemp", "ipyoy"], [float(v) for v in b21])),
        "t_added_f2": dict(zip(["spread", "cape", "dunemp", "ipyoy"], [float(v) for v in t21])),
        "coef_added_f1": dict(zip(["vol12", "ddpeak"], [float(v) for v in b12])),
        "t_added_f1": dict(zip(["vol12", "ddpeak"], [float(v) for v in t12])),
        "corr": {
            "vol12_ddpeak": float(np.corrcoef(F1[:, 0], F1[:, 1])[0, 1]),
            "vol12_y": float(np.corrcoef(F1[:, 0], y)[0, 1]),
            "ddpeak_y": float(np.corrcoef(F1[:, 1], y)[0, 1]),
        },
        "vix_panel": {"start": vix_first, "end": vix_last, "n": int(okv.sum()),
                      "dR2_vix_given_f1f2": dvx[0],
                      "p": wald(yv, Xv, [6])[1],
                      "r2_f1f2": dvx[2], "r2_f1f2vix": dvx[3]},
        "conditions": {"A_core": bool(a_core), "A_halves": bool(a_half),
                       "B_core": bool(b_core), "B_halves": bool(b_half)},
        "verdict": verdict,
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
