"""r009 자기검정: 크기(위양성률)와 검출력.

사전등록 §6: 신호를 AR(1) 대리로 교체해 위양성률(명목 .05, 통과대 .02~.08),
증분 R²=.10를 주입해 검출률(.80 미만이면 "배제하지 못한다").
"""
import json
import math
from pathlib import Path

import numpy as np

import run_rt as R

REPS = 300
RHO = (0.90, 0.95, 0.99)
INJECT = 0.10


def ar1(n, rho, rng):
    e = rng.normal(size=n)
    x = np.empty(n)
    x[0] = e[0]
    for i in range(1, n):
        x[i] = rho * x[i - 1] + math.sqrt(1 - rho * rho) * e[i]
    return x


def std(v):
    return (v - v.mean()) / v.std(ddof=1)


def main():
    d = R.build()
    keys = d["keys"]
    vol, mdd, sig, r12 = d["vol"], d["mdd"], d["sig"], d["r12"]
    base = ~np.isnan(sig) & ~np.isnan(r12) & ~np.isnan(vol) & ~np.isnan(mdd)
    Cfull = np.column_stack([np.ones(len(keys)), sig, r12])
    dep = {"vol12": vol, "mdd12": mdd}
    sign = {"vol12": +1, "mdd12": -1}

    samples = {}
    for name, fv in (("sahm_rt", d["z_rt"]), ("nfci_credit", d["z_nf"])):
        idx = np.where(base & ~np.isnan(fv))[0]
        samples[name] = idx

    rng = np.random.default_rng(20261116)
    out = {}
    for sname, idx in samples.items():
        C = Cfull[idx]
        for dname, yfull in dep.items():
            y = yfull[idx]
            b_ctrl = np.linalg.lstsq(C, y, rcond=None)[0]
            fit = C @ b_ctrl
            eres = y - fit
            se = eres.std(ddof=1)
            en = eres / se
            for rho in RHO:
                size_hits = 0
                pow_hits = 0
                for _ in range(REPS):
                    f = std(ar1(len(y), rho, rng))
                    # 크기: 관측 종속 그대로
                    obs = R.rsq(R.ols(np.column_stack([C, f]), y)[1], y) - R.rsq(R.ols(C, y)[1], y)
                    null = R.null_incr(f, y, C)
                    if sign[dname] > 0:
                        p = (1.0 + float((null >= obs).sum())) / len(y)
                    else:
                        p = (1.0 + float((null <= obs).sum())) / len(y)
                    if p < 0.05:
                        size_hits += 1
                    # 검출력: 증분 R² = INJECT 주입
                    ynew = fit + se * (math.sqrt(1 - INJECT) * en + math.sqrt(INJECT) * f)
                    obs2 = R.rsq(R.ols(np.column_stack([C, f]), ynew)[1], ynew) - \
                        R.rsq(R.ols(C, ynew)[1], ynew)
                    null2 = R.null_incr(f, ynew, C)
                    if sign[dname] > 0:
                        p2 = (1.0 + float((null2 >= obs2).sum())) / len(y)
                    else:
                        p2 = (1.0 + float((null2 <= obs2).sum())) / len(y)
                    if p2 < 0.05:
                        pow_hits += 1
                out["%s|%s|rho%.2f" % (sname, dname, rho)] = dict(
                    n=len(y), reps=REPS,
                    size=round(size_hits / REPS, 3),
                    power=round(pow_hits / REPS, 3),
                )
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
