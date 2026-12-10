"""r180: 노출 대조 통계량의 검출력 비교 (합성 오라클).

사전등록 projects/recession/prereg.md ## r180.
- 오라클: correct_t = 1[x_t > median(x)], s_t = correct_t (u_t < 0.5+phi) else 1-correct_t
- 노출: F1 w = s, F2 w = 0.5 + 0.5*s
- 계좌: r = k/12 + w*(x - k/12) - 0.1*|dw|, c** = k/12 + g*(x - k/12), g는 규칙 MDD 맞춤
- A: f_acct = SR(r) - SR(c**),  B: f_ex = SR(r-rf) - SR(c**-rf)
- 검출 D = #{f>0 and p<.05}/400, p는 120개월 9블록 짝 재표본 400회
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402

COST = 0.1
KBAR = 3.244
PHI = [0.0, 0.05, 0.10, 0.15, 0.20]
PATHS = 400
REPS = 400
BLOCK = 120
GRID = np.arange(0.0, 1.2001, 0.005)


def mdd(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def sr(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s else 0.0


def sr_rows(m):
    return np.sqrt(12.0) * m.mean(axis=1) / m.std(axis=1, ddof=1)


def fit_g(r, x, k):
    t = mdd(r)
    mdds = np.array([mdd(k + g * (x - k)) for g in GRID])
    return float(GRID[int(np.argmin(np.abs(mdds - t)))])


def account(w, x, k):
    prev = np.concatenate(([w[0]], w[:-1]))
    return k + w * (x - k) - COST * np.abs(w - prev)


def oracle(x, phi, path):
    rng = np.random.default_rng(180000 + path)
    u = rng.random(len(x))
    med = float(np.median(x))
    corr = (x > med).astype(float)
    return np.where(u < 0.5 + phi, corr, 1.0 - corr)


def boot_p(r, c, rf, seed):
    n = len(r)
    nb = n // BLOCK
    rt = r[: nb * BLOCK].reshape(nb, BLOCK)
    ct = c[: nb * BLOCK].reshape(nb, BLOCK)
    et = (r - rf)[: nb * BLOCK].reshape(nb, BLOCK)
    ft = (c - rf)[: nb * BLOCK].reshape(nb, BLOCK)
    rng = np.random.default_rng(seed)
    pick = rng.integers(0, nb, (REPS, nb))
    a = sr_rows(rt[pick].reshape(REPS, -1)) - sr_rows(ct[pick].reshape(REPS, -1))
    b = sr_rows(et[pick].reshape(REPS, -1)) - sr_rows(ft[pick].reshape(REPS, -1))
    p_a = float((1 + int((a <= 0).sum())) / (REPS + 1))
    p_b = float((1 + int((b <= 0).sum())) / (REPS + 1))
    return p_a, p_b


def cell(x, rf, k, phi, form, paths=PATHS):
    fa, fb, pa, pb, gs, mdds = [], [], [], [], [], []
    for j in range(paths):
        s = oracle(x, phi, j)
        w = s if form == 1 else 0.5 + 0.5 * s
        r = account(w, x, k)
        g = fit_g(r, x, k)
        c = k + g * (x - k)
        fa.append(sr(r) - sr(c))
        fb.append(sr(r - rf) - sr(c - rf))
        p_a, p_b = boot_p(r, c, rf, 180500 + 1000 * j + 10 * PHI.index(phi) + form)
        pa.append(p_a)
        pb.append(p_b)
        gs.append(g)
        mdds.append(mdd(r))
    fa, fb, pa, pb = map(np.array, (fa, fb, pa, pb))
    da = int(((fa > 0) & (pa < .05)).sum())
    db = int(((fb > 0) & (pb < .05)).sum())
    agree = float((np.sign(fa) == np.sign(fb)).mean())
    return {
        "phi": phi, "form": "F1" if form == 1 else "F2",
        "paths": paths,
        "f_acct_mean": float(fa.mean()), "f_ex_mean": float(fb.mean()),
        "det_acct": da / paths, "det_ex": db / paths,
        "det_acct_n": da, "det_ex_n": db,
        "fp_acct": float((pa < .05).mean()), "fp_ex": float((pb < .05).mean()),
        "sign_agree": agree,
        "g_mean": float(np.mean(gs)), "g_min": float(np.min(gs)), "g_max": float(np.max(gs)),
        "mdd_mean": float(np.mean(mdds)),
    }


def se(d, n=PATHS):
    return float(np.sqrt(d * (1 - d) / n))


def windows(x, rf, k, extra=False):
    out = []
    for form in (1, 2):
        for phi in PHI:
            out.append(cell(x, rf, k, phi, form))
    return out


def judge(cells):
    c20 = {(c["form"], c["phi"]): c for c in cells}
    rows = []
    for form in ("F1", "F2"):
        a = c20[(form, 0.20)]
        z = c20[(form, 0.0)]
        rows.append(dict(form=form, det_acct=a["det_acct"], det_ex=a["det_ex"],
                         diff=a["det_ex"] - a["det_acct"],
                         fp_ok=bool(z["fp_acct"] <= .05 and z["fp_ex"] <= .05)))
    ex_win = all(r["det_ex"] >= .80 and r["diff"] >= .10 and r["fp_ok"] for r in rows)
    acct_win = all(r["det_acct"] >= .80 and -r["diff"] >= .10 and r["fp_ok"] for r in rows)
    both = all(r["det_acct"] >= .80 and r["det_ex"] >= .80 and abs(r["diff"]) < .10 and r["fp_ok"]
               for r in rows)
    dead = all(r["det_ex"] < .80 and r["det_acct"] < .80 for r in rows)
    if ex_win:
        verdict = "초과수익 샤프 우선"
    elif acct_win:
        verdict = "계좌 샤프 유지"
    elif both:
        verdict = "동등"
    elif dead:
        verdict = "가를 수 없음"
    else:
        verdict = "미확정"
    return rows, verdict


def main():
    ser = P.us()
    x = ser["x"][1:]
    rf = ser["cash"][1:]
    months = ser["month"][1:]
    k = KBAR / 12.0
    cells = windows(x, rf, k)
    rows, verdict = judge(cells)
    ym = lambda m: "%04d-%02d" % (int(m) // 12, int(m) % 12 + 1)
    # kappa 민감도 (서술): 계좌 샤프만
    kap = {}
    for kk in (0.0, 4.05):
        mm = {}
        for form in (1, 2):
            c = cell(x, rf, kk / 12.0, 0.20, form, paths=200)
            mm["F1" if form == 1 else "F2"] = {"det_acct": c["det_acct"], "f_acct_mean": c["f_acct_mean"]}
        kap["%.2f" % kk] = mm
    out = {
        "experiment": "r180",
        "window_start": ym(months[0]), "window_end": ym(months[-1]), "n_months": int(len(x)),
        "kbar": KBAR, "cost": COST, "paths": PATHS, "reps": REPS, "block": BLOCK,
        "phi": PHI,
        "cells": cells,
        "judge_rows": [{**r, "se": se(r["det_ex"])} for r in rows],
        "kappa_sensitivity_phi020": kap,
        "verdict": verdict,
    }
    here = os.path.join(os.path.dirname(HERE), "experiments", "r180")
    os.makedirs(here, exist_ok=True)
    with open(os.path.join(here, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=2, ensure_ascii=False)
    print(json.dumps(out, indent=2, ensure_ascii=False))
    return out


if __name__ == "__main__":
    main()
