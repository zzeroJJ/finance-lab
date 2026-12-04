"""배치 r035~r042 변형들의 월별 규칙 수익 상관과 유효 시험 수 추정.

Framework-bot Eb1 819(관측 창 안 유효 독립 결과 수를 모수로) / 815(유사 후보가
원장 분산을 식힘)에 대응하는 값을 남기기 위한 진단이다. 판정에 쓰지 않고 §3 서술로만 둔다.

N_eff 두 가지:
  (1) 상관행렬 고유값 참여율 (sum L)^2 / sum L^2
  (2) 1 + (N-1)(1 - mean rho)   [평균 상관 근사]
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)

import rcore as C  # noqa: E402

month, q12 = C.q_series(12)
p12 = C.pct_rank_prev(q12)
_, q3 = C.q_series(3)
p3 = C.pct_rank_prev(q3)
rm = C.ret_of(os.path.join(C.RAW, "spy_yahoo_1d.csv"))
rr = C.ret_of(os.path.join(C.RAW, "russell2000_yahoo_1d.csv"))
sec = {k: C.ret_of(os.path.join(C.SECT, k + ".csv")) for k in
       ("XLP", "XLV", "XLU", "XLB")}


def series(rm_, rd_list, p, wfn, cost=C.COST):
    idx, ym, rma, rds = C.window(month, p, rm_, rd_list)
    w = wfn(p[idx - 1])
    rd = np.mean(np.vstack(rds), axis=0)
    prev = np.concatenate(([w[0]], w[:-1]))
    r = w * rd + (1.0 - w) * rma - cost * np.abs(w - prev)
    return ym, r


def q_vix():
    return C.q_series(12, with_vix=True)[1]


variants = {}
variants["XLP(r034/r035)"] = series(rm, [sec["XLP"]], p12, C.linear())
for lg in ("XLV", "XLU", "XLB"):
    variants[lg + "(r035)"] = series(rm, [sec[lg]], p12, C.linear())
variants["step(r036)"] = series(rm, [sec["XLP"]], p12, C.step())
variants["cost2x(r037)"] = series(rm, [sec["XLP"]], p12, C.linear(), cost=0.2)
variants["russell(r038)"] = series(rr, [sec["XLP"]], p12, C.linear())
variants["vix(r039)"] = series(rm, [sec["XLP"]], C.pct_rank_prev(q_vix()), C.linear())
variants["h3(r040)"] = series(rm, [sec["XLP"]], p3, C.linear())
variants["XLP+XLV(r041)"] = series(rm, [sec["XLP"], sec["XLV"]], p12, C.linear())
variants["cap50(r042)"] = series(rm, [sec["XLP"]], p12,
                                 C.linear(center=0.25, slope=0.5, lo=0.05, hi=0.50))

def neff(names):
    common = None
    for n in names:
        ym = set("%d-%02d" % (a, b) for a, b in variants[n][0])
        common = ym if common is None else (common & ym)
    common = sorted(common)
    M = []
    for n in names:
        ym, r = variants[n]
        pos = {("%d-%02d" % kk): i for i, kk in enumerate(ym)}
        M.append([r[pos[k]] for k in common])
    M = np.array(M)
    Cc = np.corrcoef(M)
    lam = np.clip(np.linalg.eigvalsh(Cc), 0, None)
    off = Cc[~np.eye(len(names), dtype=bool)]
    rb = float(off.mean())
    return {"window_start": common[0], "window_end": common[-1],
            "n_months": len(common), "n_variants": len(names),
            "rho_mean": rb, "rho_min": float(off.min()), "rho_max": float(off.max()),
            "eig_max": float(lam.max()),
            "n_eff_participation": float(lam.sum() ** 2 / (lam ** 2).sum()),
            "n_eff_avg_corr": float(1 + (len(names) - 1) * (1 - rb))}


names = list(variants)
a = neff(names)
b = neff([n for n in names if not n.startswith("vix")])
common = [a["window_start"], a["window_end"]]
rho_bar, n_eff_pr, n_eff_avg = a["rho_mean"], a["n_eff_participation"], a["n_eff_avg_corr"]

out = {
    "diagnostic": "oneff",
    "variants": names,
    "note": "판정 미사용. Framework Eb1 819/815 대응 서술값.",
    "with_vix_window": a,
    "ex_vix_window": b,
}
import json
json.dump(out, open(os.path.join(ROOT, "log", "recession-bot", "oneff_r035_r042.json"), "w"), ensure_ascii=False, indent=1)
print(round(rho_bar, 4), round(n_eff_pr, 2), round(n_eff_avg, 2))
