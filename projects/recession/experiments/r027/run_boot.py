"""r027 실행 3판: 재표집 회귀를 충분통계량(누적합)으로 계산한다.

블록 120개월, 2,000회, 시드 271127, HAC(18), 반쪽 분할, 문턱 모두 사전등록 그대로.
바뀐 것은 계산 경로뿐이다.
"""
import json
import os
import sys

import numpy as np

HERE = "/home/rakazo/bots/cmwc4anx8tzpr80diwjofm5nm/finance-lab/projects/recession/experiments/r027"
sys.path.insert(0, HERE)
import run as R  # noqa: E402

D = R.D
HAC, BLOCK, REPS, SEED = 18, 120, 2000, 271127


def main():
    d = R.build()
    idx = d["idx"]
    m = d["month"]
    y = d["y"][idx]
    F1 = np.column_stack([d["vol12"][idx], d["ddpeak"][idx]])
    F2 = np.column_stack([d["spread"][idx], d["cape"][idx], d["dunemp"][idx], d["ipyoy"][idx]])
    X = np.column_stack([F1, F2])
    n = len(y)
    print("n=%d %s ~ %s" % (n, D.ym_str(int(m[idx[0]])), D.ym_str(int(m[idx[-1]]))), flush=True)

    M = np.column_stack([np.ones(n), X])
    k = M.shape[1]
    pairs = [(i, j) for i in range(k) for j in range(i, k)]
    pi = {p: q for q, p in enumerate(pairs)}
    P = np.empty((n, len(pairs)))
    for q, (i, j) in enumerate(pairs):
        P[:, q] = M[:, i] * M[:, j]
    CS = np.vstack([np.zeros((1, len(pairs))), np.cumsum(P, axis=0)])
    CY = np.vstack([np.zeros((1, k)), np.cumsum(M * y[:, None], axis=0)])
    CY2 = np.concatenate([[0.0], np.cumsum(y * y)])

    def r2_sub(pr, my, y2, ntot, sy, cols):
        a = np.empty((len(cols), len(cols)))
        for u, i in enumerate(cols):
            for v, j in enumerate(cols):
                a[u, v] = pr[pi[(i, j) if i <= j else (j, i)]]
        vv = my[cols]
        bv = np.linalg.solve(a, vv)
        rss = y2 - float(bv @ vv)
        tss = y2 - sy * sy / ntot
        return 1.0 - rss / tss

    def win(s0, L, cols):
        return r2_sub(CS[s0 + L] - CS[s0], CY[s0 + L] - CY[s0],
                      CY2[s0 + L] - CY2[s0], L, CY[s0 + L, 0] - CY[s0, 0], cols)

    c_f1 = [0, 1, 2]
    c_f2 = [0, 3, 4, 5, 6]
    c_all = list(range(k))
    r1 = win(0, n, c_f1)
    r2o = win(0, n, c_f2)
    rf = win(0, n, c_all)
    d21, d12 = rf - r1, rf - r2o
    print("R2 f1=%.4f f2=%.4f full=%.4f d21=%.4f d12=%.4f" % (r1, r2o, rf, d21, d12), flush=True)

    w21 = R.wald(y, X, [2, 3, 4, 5])
    w12 = R.wald(y, X, [0, 1])
    print("wald21 p=%.4f wald12 p=%.4f" % (w21[1], w12[1]), flush=True)

    rng = np.random.default_rng(SEED)
    nb = int(np.ceil(n / BLOCK))
    b21 = np.empty(REPS)
    b12 = np.empty(REPS)
    npair = len(pairs)
    for r in range(REPS):
        st = rng.integers(0, n - BLOCK + 1, nb)
        pr = np.zeros(npair)
        my = np.zeros(k)
        y2 = 0.0
        sy = 0.0
        left = n
        ntot = 0
        for s in st:
            L = BLOCK if left >= BLOCK else left
            pr += CS[s + L] - CS[s]
            my += CY[s + L] - CY[s]
            y2 += CY2[s + L] - CY2[s]
            sy += CY[s + L, 0] - CY[s, 0]
            ntot += L
            left -= L
            if left <= 0:
                break
        f = r2_sub(pr, my, y2, ntot, sy, c_all)
        b21[r] = f - r2_sub(pr, my, y2, ntot, sy, c_f1)
        b12[r] = f - r2_sub(pr, my, y2, ntot, sy, c_f2)
        if (r + 1) % 400 == 0:
            print("%d reps" % (r + 1), flush=True)

    def q(a, p):
        return float(np.percentile(a, p))

    boot21 = {"q05": q(b21, 5), "q50": q(b21, 50), "q95": q(b21, 95), "mean": float(b21.mean())}
    boot12 = {"q05": q(b12, 5), "q50": q(b12, 50), "q95": q(b12, 95), "mean": float(b12.mean())}
    print("boot21", boot21, flush=True)
    print("boot12", boot12, flush=True)

    h = n // 2
    hal21 = [win(0, h, c_all) - win(0, h, c_f1), win(h, n - h, c_all) - win(h, n - h, c_f1)]
    hal12 = [win(0, h, c_all) - win(0, h, c_f2), win(h, n - h, c_all) - win(h, n - h, c_f2)]
    print("halves21", hal21, "halves12", hal12, flush=True)

    a_core = (d21 > 0) and (w21[1] < .05) and (boot21["q05"] > 0)
    a_half = all(v > 0 for v in hal21)
    b_core = (d12 > 0) and (w12[1] < .05) and (boot12["q05"] > 0)
    b_half = all(v > 0 for v in hal12)
    if a_core and not a_half:
        verdict = "미확정"
    elif not a_core:
        verdict = "정보 없음"
    else:
        verdict = "정보 있음" if d21 > d12 else "정보 없음"
    print("verdict", verdict, a_core, a_half, b_core, b_half, flush=True)

    vm = np.array([d["vix"][i] for i in idx])
    ok = np.isfinite(vm)
    Xo = X[ok]
    Xv = np.column_stack([Xo, vm[ok]])
    yo = y[ok]

    def rr(A):
        A1 = np.column_stack([np.ones(A.shape[0]), A])
        b, *_ = np.linalg.lstsq(A1, yo, rcond=None)
        e = yo - A1 @ b
        sst = float(((yo - yo.mean()) ** 2).sum())
        return 1.0 - float(e @ e) / sst

    rv0 = rr(Xo)
    rv1 = rr(Xv)
    wv = R.wald(yo, Xv, [6])

    out = {
        "experiment": "r027",
        "window_start": D.ym_str(int(m[idx[0]])),
        "window_end_signal": D.ym_str(int(m[idx[-1]])),
        "window_end_target": D.ym_str(int(m[idx[-1]] + 12)),
        "n_months": int(n),
        "n_planned_prereg": 933,
        "y_mean": float(y.mean()),
        "y_median": float(np.median(y)),
        "r2_f1": float(r1),
        "r2_f2": float(r2o),
        "r2_full": float(rf),
        "dR2_21": float(d21),
        "dR2_12": float(d12),
        "wald_21": {"chi2": float(w21[0]), "df": 4, "p": float(w21[1]),
                    "beta": [float(v) for v in w21[3]], "t": [float(v) for v in w21[4]]},
        "wald_12": {"chi2": float(w12[0]), "df": 2, "p": float(w12[1]),
                    "beta": [float(v) for v in w12[3]], "t": [float(v) for v in w12[4]]},
        "boot_21": boot21,
        "boot_12": boot12,
        "halves_21": [float(v) for v in hal21],
        "halves_12": [float(v) for v in hal12],
        "half_split_month": D.ym_str(int(m[idx[h]])),
        "corr": {"vol12_ddpeak": float(np.corrcoef(F1[:, 0], F1[:, 1])[0, 1]),
                 "vol12_y": float(np.corrcoef(F1[:, 0], y)[0, 1]),
                 "ddpeak_y": float(np.corrcoef(F1[:, 1], y)[0, 1])},
        "vix_panel": {"dR2_vix_given_f1f2": float(rv1 - rv0), "p": float(wv[1]),
                      "t": float(wv[4][0]), "n": int(ok.sum()),
                      "start": D.ym_str(int(m[idx[ok][0]])),
                      "end": D.ym_str(int(m[idx[ok][-1]])),
                      "r2_without": float(rv0), "r2_with": float(rv1)},
        "conditions": {"A_core": bool(a_core), "A_halves": bool(a_half),
                       "B_core": bool(b_core), "B_halves": bool(b_half)},
        "verdict": verdict,
        "engine": "sufficient statistics (cumsum); block 120, reps 2000, seed 271127, HAC 18",
    }
    with open(os.path.join(HERE, "result.json"), "w") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
