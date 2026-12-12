"""r197: 주식-채권 상관 조건부 다리.

사전등록 projects/recession/prereg.md ## r197.
ρ_t = corr(x, r_bond) 36개월 롤링.
alt_t = r_bond,t if ρ_{t-1}<0 else rf_t
e_t = w_t(x_t-rf_t) + (1-w_t)(alt_t-rf_t) - 0.10|dw_t|
f = SR_ex(조건부) - SR_ex(빌 다리)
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

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
ROLL = 36
THR = 0.0


def build():
    ser = P.us()
    y = B.dgs10_monthly()
    months = [int(m) for m in ser["month"]]
    x = np.asarray(ser["x"], float)
    rf = np.asarray(ser["cash"], float)
    bond = np.full(len(months), np.nan)
    for i, m in enumerate(months):
        if m in y and (m + 1) in y:
            bond[i] = B.bond_ret(y[m], y[m + 1])
    # 36개월 롤링 상관 (t-35..t)
    rho = np.full(len(months), np.nan)
    for i in range(ROLL - 1, len(months)):
        sl = slice(i - ROLL + 1, i + 1)
        xs, bs = x[sl], bond[sl]
        if not np.isfinite(bs).all():
            continue
        if xs.std() == 0 or bs.std() == 0:
            continue
        rho[i] = float(np.corrcoef(xs, bs)[0, 1])
    return dict(ser=ser, months=months, x=x, rf=rf, bond=bond, rho=rho)


def account(x, rf, alt, w, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * (x - rf) + (1.0 - w) * (alt - rf) - cost * np.abs(w - prev)


def main():
    D = build()
    months, x, rf, bond, rho = D["months"], D["x"], D["rf"], D["bond"], D["rho"]
    ser = D["ser"]
    w = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0), float)

    keep = np.array([i for i in range(len(months))
                     if np.isfinite(bond[i]) and np.isfinite(rho[i]) and i >= 1])
    alt = np.where(rho[keep - 1] < THR, bond[keep], rf[keep])
    e_cond = account(x[keep], rf[keep], alt, w[keep])
    e_bill = account(x[keep], rf[keep], rf[keep], w[keep])

    f = B.sr_ex(e_cond) - B.sr_ex(e_bill)
    boot = B.cboot(e_cond, e_bill, block=BLOCK, reps=REPS, seed=197000)
    se = float(boot.std(ddof=1))
    h = len(keep) // 2
    out = dict(n=int(len(keep)), start=P.ym(months[keep[0]]), end=P.ym(months[keep[-1]]),
               roll=ROLL, threshold=THR, cost=COST,
               f=f, p=float((boot <= 0).mean()), se=se, mde80=Z80 * se,
               sr_ex_cond=B.sr_ex(e_cond), sr_ex_bill=B.sr_ex(e_bill),
               half1=B.sr_ex(e_cond[:h]) - B.sr_ex(e_bill[:h]),
               half2=B.sr_ex(e_cond[h:]) - B.sr_ex(e_bill[h:]),
               share_bond=float(np.mean(rho[keep - 1] < THR)),
               cagr_cond=P.cagr(e_cond + rf[keep]), cagr_bill=P.cagr(e_bill + rf[keep]),
               mdd_cond=P.mdd(e_cond + rf[keep]), mdd_bill=P.mdd(e_bill + rf[keep]))

    # 조건부 통계 (서술 전용)
    bx = bond[keep] - rf[keep]
    neg = rho[keep - 1] < THR
    out["cond"] = dict(neg_n=int(neg.sum()), neg_mean=float(bx[neg].mean()),
                       pos_n=int((~neg).sum()), pos_mean=float(bx[~neg].mean()))

    # 문턱·롤링 격자 (서술 전용)
    grid = {}
    for thr in (-0.3, -0.15, 0.0, 0.15, 0.3):
        a = np.where(rho[keep - 1] < thr, bond[keep], rf[keep])
        e = account(x[keep], rf[keep], a, w[keep])
        grid["thr%+.2f" % thr] = dict(f=B.sr_ex(e) - B.sr_ex(e_bill), share=float(np.mean(rho[keep - 1] < thr)))
    for roll in (24, 48):
        rho2 = np.full(len(months), np.nan)
        for i in range(roll - 1, len(months)):
            sl = slice(i - roll + 1, i + 1)
            xs, bs = x[sl], bond[sl]
            if not np.isfinite(bs).all() or xs.std() == 0 or bs.std() == 0:
                continue
            rho2[i] = float(np.corrcoef(xs, bs)[0, 1])
        k2 = np.array([i for i in range(len(months))
                       if np.isfinite(bond[i]) and np.isfinite(rho2[i]) and i >= 1])
        a2 = np.where(rho2[k2 - 1] < THR, bond[k2], rf[k2])
        e2 = account(x[k2], rf[k2], a2, w[k2])
        e2b = account(x[k2], rf[k2], rf[k2], w[k2])
        grid["roll%d" % roll] = dict(f=B.sr_ex(e2) - B.sr_ex(e2b), n=int(len(k2)))
    out["grid"] = grid

    # 자기검정
    st = {}
    # 재현: r193 R1 빌 다리 초과 샤프 0.5170
    st["repro_r193_bill"] = B.sr_ex(e_bill)
    # 항등식: alt=rf
    st["identity_alt_rf"] = float(abs(B.sr_ex(account(x[keep], rf[keep], rf[keep], w[keep])) - B.sr_ex(e_bill)))
    # 위양성: rho 부호를 12개월 단위 재배열
    fps = []
    rng = np.random.default_rng(197007)
    pos = np.flatnonzero(np.isfinite(rho[keep - 1]))
    for _ in range(40):
        perm = rng.permutation(pos)
        rr = rho[keep - 1].copy()
        rr[pos] = rho[keep - 1][perm]
        a = np.where(rr < THR, bond[keep], rf[keep])
        e = account(x[keep], rf[keep], a, w[keep])
        fps.append(B.sr_ex(e) - B.sr_ex(e_bill))
    st["fp_rate"] = float(np.mean([v > 0 for v in fps]))
    st["fp_mean"] = float(np.mean(fps))
    # 검출: 오라클 (rho<0 이고 국채 초과수익>0 인 달만 국채)
    good = (rho[keep - 1] < THR) & (bx > 0)
    a = np.where(good, bond[keep], rf[keep])
    e = account(x[keep], rf[keep], a, w[keep])
    st["oracle_f"] = B.sr_ex(e) - B.sr_ex(e_bill)
    st["oracle_share"] = float(good.mean())
    out["selftest"] = st

    A = out["f"] > 0
    Bc = out["p"] < 0.025
    C = out["half1"] > 0 and out["half2"] > 0
    Dk = out["mde80"] <= DELTA
    out["cond_flags"] = dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(Dk))
    out["verdict"] = ("정보 있음" if (A and Bc and C and Dk) else
                      "정보 있음(판별 불가)" if (A and Bc and C) else
                      "정보 없음" if not A else "미확정")

    with open(os.path.join(ROOT, "log", "recession-bot", "corr_leg_r197.json"), "w", encoding="utf-8") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
