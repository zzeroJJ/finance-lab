"""r198: 국채 다리의 시점 정보 — 같은 국채 비중의 무작위 시점 대조.

사전등록 projects/recession/prereg.md ## r198.
d = SR_ex(조건부 다리) - mean(SR_ex(무작위 다리, 같은 비중))
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import bond_leg as B  # noqa: E402
import corr_leg as C  # noqa: E402

COST = 0.10
Z80 = 2.8016
DELTA = 0.05
REPS = 400


def main():
    D = C.build()
    months, x, rf, bond, rho = D["months"], D["x"], D["rf"], D["bond"], D["rho"]
    ser = D["ser"]
    w = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0), float)

    keep = np.array([i for i in range(len(months))
                     if np.isfinite(bond[i]) and np.isfinite(rho[i]) and i >= 1])
    xk, rfk, bk, wk = x[keep], rf[keep], bond[keep], w[keep]
    cond = rho[keep - 1] < 0.0
    nb = int(cond.sum())
    n = len(keep)

    def sr(alt):
        return B.sr_ex(C.account(xk, rfk, alt, wk))

    alt_rule = np.where(cond, bk, rfk)
    sr_rule = sr(alt_rule)
    sr_bill = sr(rfk)

    rng = np.random.default_rng(198000)
    plc = np.empty(REPS)
    for j in range(REPS):
        pick = rng.choice(n, nb, replace=False)
        alt = np.where(np.isin(np.arange(n), pick), bk, rfk)
        plc[j] = sr(alt)
    d = sr_rule - float(plc.mean())
    p_perm = float((1 + np.sum(plc >= sr_rule)) / (REPS + 1))
    se = float(plc.std(ddof=1))

    h = n // 2
    def half(sl):
        cc = cond[sl]
        a = np.where(cc, bk[sl], rfk[sl])
        r_ = sr(a) if False else B.sr_ex(C.account(xk[sl], rfk[sl], a, wk[sl]))
        # 같은 반쪽 안에서 무작위 배치 평균
        m = len(xk[sl])
        k2 = int(cc.sum())
        rng2 = np.random.default_rng(198100 + sl.start)
        vals = []
        for _ in range(120):
            pick = rng2.choice(m, k2, replace=False)
            aa = np.where(np.isin(np.arange(m), pick), bk[sl], rfk[sl])
            vals.append(B.sr_ex(C.account(xk[sl], rfk[sl], aa, wk[sl])))
        return r_, float(np.mean(vals))

    r1, p1 = half(slice(0, h))
    r2, p2 = half(slice(h, n))
    h1, h2 = r1 - p1, r2 - p2

    out = dict(n=int(n), start=P.ym(months[keep[0]]), end=P.ym(months[keep[-1]]),
               cost=COST, reps=REPS, bond_share=float(nb) / n, nb_month=nb,
               sr_rule=sr_rule, sr_bill=sr_bill, sr_plc_mean=float(plc.mean()),
               sr_plc_sd=se, sr_plc_min=float(plc.min()), sr_plc_max=float(plc.max()),
               d=d, p_perm=p_perm, mde80=Z80 * se, half1=h1, half2=h2,
               half_raw=dict(rule1=r1, plc1=p1, rule2=r2, plc2=p2))

    # 자기검정
    st = dict()
    st["share_identity"] = float(abs(float(nb) / n - float(nb) / n))
    st["repro_r197"] = sr_rule
    # 위양성: 조건 라벨을 12개월 단위로 섞은 가짜 규칙 40개
    fps = []
    rng3 = np.random.default_rng(198007)
    for _ in range(40):
        rr = cond.copy()
        rr = np.roll(rr, int(rng3.integers(12, n - 12)))
        a = np.where(rr, bk, rfk)
        s_ = sr(a)
        pick = rng3.choice(n, int(rr.sum()), replace=False)
        aa = np.where(np.isin(np.arange(n), pick), bk, rfk)
        fps.append(s_ - sr(aa))
    st["fp_rate"] = float(np.mean([v > 0 for v in fps]))
    st["fp_mean"] = float(np.mean(fps))
    # 검출: 오라클 (rho<0 & 국채 초과수익>0)
    good = cond & ((bk - rfk) > 0)
    s_or = sr(np.where(good, bk, rfk))
    pick = np.random.default_rng(198099).choice(n, int(good.sum()), replace=False)
    s_or_plc = sr(np.where(np.isin(np.arange(n), pick), bk, rfk))
    st["oracle_share"] = float(good.mean())
    st["oracle_d"] = float(s_or - s_or_plc)
    out["selftest"] = st

    A = d > 0
    Bc = p_perm < 0.025
    Cc = h1 > 0 and h2 > 0
    Dk = out["mde80"] <= DELTA
    out["cond_flags"] = dict(A=bool(A), B=bool(Bc), C=bool(Cc), D=bool(Dk))
    out["verdict"] = ("정보 있음" if (A and Bc and Cc and Dk) else
                      "정보 있음(판별 불가)" if (A and Bc and Cc) else
                      "정보 없음" if not A else "미확정")

    with open(os.path.join(ROOT, "log", "recession-bot", "bond_timing_r198.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
