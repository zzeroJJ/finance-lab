"""r009 자기검정(빠른 판): 크기와 검출력. HAC 없이 부호 있는 b 귀무만 쓴다.

사전등록 §6. 주입 방향은 사전 방향을 따른다(mdd12는 음의 주입).
"""
import json
import math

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


def pval(fv, y, C, sign):
    b = float(np.linalg.lstsq(np.column_stack([C, fv]), y, rcond=None)[0][-1])
    _, b_null = R.null_stats(fv, y, C)
    return (1.0 + float((sign * b_null >= sign * b).sum())) / len(y)


def main():
    d = R.build()
    keys = d["keys"]
    vol, mdd, sig, r12 = d["vol"], d["mdd"], d["sig"], d["r12"]
    base = ~np.isnan(sig) & ~np.isnan(r12) & ~np.isnan(vol) & ~np.isnan(mdd)
    Cfull = np.column_stack([np.ones(len(keys)), sig, r12])
    dep = {"vol12": vol, "mdd12": mdd}
    sign = {"vol12": +1, "mdd12": -1}

    samples = {"sahm_rt": np.where(base & ~np.isnan(d["z_rt"]))[0],
               "nfci_credit": np.where(base & ~np.isnan(d["z_nf"]))[0]}

    rng = np.random.default_rng(20261116)
    out = {}
    for sname, idx in samples.items():
        C = Cfull[idx]
        for dname, yfull in dep.items():
            y = yfull[idx]
            fit = C @ np.linalg.lstsq(C, y, rcond=None)[0]
            eres = y - fit
            se = eres.std(ddof=1)
            en = eres / se
            for rho in RHO:
                size_hits = 0
                pow_hits = 0
                for _ in range(REPS):
                    f = std(ar1(len(y), rho, rng))
                    if pval(f, y, C, sign[dname]) < 0.05:
                        size_hits += 1
                    ynew = fit + se * (math.sqrt(1 - INJECT) * en
                                       + sign[dname] * math.sqrt(INJECT) * f)
                    if pval(f, ynew, C, sign[dname]) < 0.05:
                        pow_hits += 1
                out["%s|%s|rho%.2f" % (sname, dname, rho)] = dict(
                    n=len(y), reps=REPS,
                    size=round(size_hits / REPS, 3), power=round(pow_hits / REPS, 3))
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
