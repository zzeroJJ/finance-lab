"""r205: 같은 최대낙폭(|MDD|)에서 이평선10 청산 계좌가 상시 축소 계좌보다 연 복리가 높은가.

사전등록 projects/recession/prereg.md ## r205.
규칙 e_y = w*(x-rf) + 0.4*(b-rf) - 0.10*|w-w_prev|, w = 0.6*s
상시 e_c(u) = u*(x-rf) + 0.4*(b-rf), u 격자 0.000..0.600 step 0.005
u*: |MDD(e_c(u*)+rf)| = |MDD(e_y+rf)| (선형보간)
f = CAGR(e_y+rf) - CAGR(e_c(u*)+rf)   [%p/년]
판정 A f>0(두 행), B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.50
"""
import hashlib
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
BETA = 0.4
ALPHA = 0.6
START = "1962-01"
BLOCK = 12
REPS = 2000
Z80 = 2.8016
DELTA = 0.50
GRID = np.round(np.arange(0.0, 0.6000001, 0.005), 3)
ROWS = {"R1": dict(span=10, partial=1.0, seed=205100),
        "R2": dict(span=10, partial=0.5, seed=205101)}
R204 = {"R1": (8.372, -18.67), "R2": (8.736, -18.50), "B0": (8.985, -30.10)}


def tr_pct(er, rf):
    return 100.0 * (np.prod(1.0 + (er + rf) / 100.0) ** (12.0 / len(er)) - 1.0)


def mdd_pct(tr):
    eq = np.cumprod(1.0 + tr / 100.0)
    peak = np.maximum.accumulate(eq)
    return float(((eq / peak) - 1.0).min() * 100.0)


def sr_ex(er):
    return float(np.sqrt(12.0) * np.mean(er) / np.std(er, ddof=1))


def rule_er(x, rf, b, s, cost=COST):
    w = ALPHA * s
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * (x - rf) + BETA * (b - rf) - cost * np.abs(w - prev)


def const_block(x, rf, b):
    """121개 u 격자의 총수익 행렬 (n x 121), %p/월."""
    return rf[:, None] + GRID[None, :] * (x - rf)[:, None] + BETA * (b - rf)[:, None]


def mdd_block(tr):
    eq = np.cumprod(1.0 + tr / 100.0, axis=0)
    peak = np.maximum.accumulate(eq, axis=0)
    return np.abs(((eq / peak) - 1.0).min(axis=0) * 100.0)


def match(x, rf, b, er_rule, cost=COST):
    target = abs(mdd_pct(er_rule + rf))
    blk = const_block(x, rf, b)
    md = mdd_block(blk)
    order = np.argsort(md)
    u_star = float(np.interp(target, md[order], GRID[order]))
    out_of_grid = bool(target < md.min() - 1e-12 or target > md.max() + 1e-12)
    return target, u_star, out_of_grid, md


def boot_idx(n, block, rng):
    nb = int(np.ceil(n / block))
    starts = rng.integers(0, n - block + 1, size=nb)
    idx = np.concatenate([np.arange(s0, s0 + block) for s0 in starts])[:n]
    return idx


def main():
    ser = P.us()
    yy = B.dgs10_monthly()
    months = ser["month"]
    bond = np.array([B.bond_ret(yy.get(int(m)), yy.get(int(m) + 1))
                     if (int(m) in yy and int(m) + 1 in yy) else np.nan for m in months])
    keep = np.array([(int(m) in yy and int(m) + 1 in yy and P.ym(int(m)) >= START) for m in months])
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], bond=bond)
    samp = B.sub(base, keep)
    x, rf, b = samp["x"], samp["cash"], samp["bond"]
    mon = np.array([P.ym(int(m)) for m in samp["month"]])
    n = len(x)
    S = {k: M.weights_long(base, span=ROWS[k]["span"], band=0.0, hold=1, delay=1,
                           partial=ROWS[k]["partial"])[keep] for k in ROWS}

    res = {"meta": dict(n=int(n), start=str(mon[0]), end=str(mon[-1]), cost=COST, block=BLOCK,
                        reps=REPS, delta_star=DELTA, grid=f"{GRID[0]}..{GRID[-1]}:{len(GRID)}",
                        alpha=ALPHA, beta=BETA)}

    # 자기검정 1: s==1 -> f=0
    e_ones = rule_er(x, rf, b, np.ones(n))
    res["identity_hold"] = float(abs(tr_pct(e_ones, rf) - tr_pct(const_block(x, rf, b)[:, -1] - rf, rf)))

    # B0 (상시 0.6)
    e_b0 = ALPHA * (x - rf) + BETA * (b - rf)
    res["b0"] = dict(cagr=float(tr_pct(e_b0, rf)), mdd=float(mdd_pct(e_b0 + rf)), sr_ex=sr_ex(e_b0))

    # 오라클 검출
    s_or = (x - rf >= 0).astype(float)
    e_or = rule_er(x, rf, b, s_or)
    _, u_or, oog_or, _ = match(x, rf, b, e_or)
    e_co = u_or * (x - rf) + BETA * (b - rf)
    res["oracle"] = dict(f=float(tr_pct(e_or, rf) - tr_pct(e_co, rf)),
                         u_star=u_or, sell_share=float(1.0 - s_or.mean()), out_of_grid=oog_or)

    rows = {}
    for k, spec in ROWS.items():
        s = S[k]
        er = rule_er(x, rf, b, s)
        target, u, oog, md = match(x, rf, b, er)
        # 규칙 총수익 CAGR 나 상시 u* 는 보간 대신 정확히 재계산
        e_c = u * (x - rf) + BETA * (b - rf)
        cagr_r = float(tr_pct(er, rf))
        cagr_c = float(tr_pct(e_c, rf))
        f = cagr_r - cagr_c
        g = float(ALPHA * s.mean())

        # 부트스트랩 (12개월 블록, 공통 추출)
        rng = np.random.default_rng(spec["seed"])
        fs, us = [], []
        for _ in range(REPS):
            idx = boot_idx(n, BLOCK, rng)
            xx, rr, bb, ss = x[idx], rf[idx], b[idx], s[idx]
            er_b = rule_er(xx, rr, bb, ss)
            _, u_b, _, _ = match(xx, rr, bb, er_b)
            e_cb = u_b * (xx - rr) + BETA * (bb - rr)
            fs.append(tr_pct(er_b, rr) - tr_pct(e_cb, rr))
            us.append(u_b)
        fs = np.array(fs)
        se = float(fs.std(ddof=1))
        ev = dict(f=f, p=float((fs <= 0.0).mean()), se=se, mde80=Z80 * se,
                  q025=float(np.quantile(fs, .025)), q975=float(np.quantile(fs, .975)),
                  u_star_sd=float(np.std(us, ddof=1)), u_star_q=(float(np.quantile(us, .05)),
                                                                 float(np.quantile(us, .95))))

        # 반쪽 (안에서 u* 다시 풂)
        h = n // 2
        halves = {}
        for lab, sl in (("h1", slice(0, h)), ("h2", slice(h, n))):
            er_h = rule_er(x[sl], rf[sl], b[sl], s[sl])
            _, u_h, _, _ = match(x[sl], rf[sl], b[sl], er_h)
            e_ch = u_h * (x[sl] - rf[sl]) + BETA * (b[sl] - rf[sl])
            halves[lab] = dict(f=float(tr_pct(er_h, rf[sl]) - tr_pct(e_ch, rf[sl])), u_star=u_h,
                               start=str(mon[sl][0]), end=str(mon[sl][-1]))
        ev["half1"], ev["half2"] = halves["h1"]["f"], halves["h2"]["f"]

        A = ev["f"] > 0
        Bc = ev["p"] < .025
        C = ev["half1"] > 0 and ev["half2"] > 0
        D = ev["mde80"] <= DELTA
        if A and Bc and C and D:
            v, flags = "정보 있음", dict(A=1, B=1, C=1, D=1)
        elif A and Bc and C:
            v, flags = "정보 있음(판별 불가)", dict(A=1, B=1, C=1, D=0)
        elif not A:
            v, flags = "정보 없음", dict(A=0, B=int(Bc), C=int(C), D=int(D))
        else:
            v, flags = "미확정", dict(A=int(A), B=int(Bc), C=int(C), D=int(D))

        # 서술 전용: 비용 민감도, 부분 창, 2008-09 제외
        costs = {}
        for c in (0.0, 0.25, 0.50):
            er_c = rule_er(x, rf, b, s, cost=c)
            _, u_c, _, _ = match(x, rf, b, er_c, cost=c)
            e_cc = u_c * (x - rf) + BETA * (b - rf)
            costs[str(c)] = dict(f=float(tr_pct(er_c, rf) - tr_pct(e_cc, rf)), u_star=u_c)
        spans = {}
        for lab, lo in (("1990", "1990-01"), ("2000", "2000-01")):
            msk = mon >= lo
            if msk.sum() > 60:
                er_s = rule_er(x[msk], rf[msk], b[msk], s[msk])
                _, u_s, _, _ = match(x[msk], rf[msk], b[msk], er_s)
                e_cs = u_s * (x[msk] - rf[msk]) + BETA * (b[msk] - rf[msk])
                spans[lab] = dict(f=float(tr_pct(er_s, rf[msk]) - tr_pct(e_cs, rf[msk])),
                                  u_star=u_s, n=int(msk.sum()))
        msk = ~np.isin(mon, ["2008-09", "2008-10"])
        er_d = rule_er(x[msk], rf[msk], b[msk], s[msk])
        _, u_d, _, _ = match(x[msk], rf[msk], b[msk], er_d)
        e_cd = u_d * (x[msk] - rf[msk]) + BETA * (b[msk] - rf[msk])
        drop = dict(f=float(tr_pct(er_d, rf[msk]) - tr_pct(e_cd, rf[msk])), u_star=u_d)

        rows[k] = dict(ev=ev, verdict=v, flags=flags, out_of_grid=oog,
                       mdd_rule_target=target, mdd_rule=float(mdd_pct(er + rf)),
                       u_star=u, cagr_rule=cagr_r, cagr_const_matched=cagr_c,
                       mdd_const_matched=float(mdd_pct(e_c + rf)),
                       sr_rule=sr_ex(er), sr_const=sr_ex(e_c),
                       exposure=float(s.mean()), expo_cap=g,
                       cagr_const_cap=float(tr_pct(g * (x - rf) + BETA * (b - rf), rf)),
                       halves=halves, costs=costs, spans=spans, drop0809=drop,
                       switches=int(np.sum(s[1:] != s[:-1])))
        print(k, v, flags, "f %.4f p %.4f mde %.4f u* %.3f cagr %.3f/%.3f" %
              (f, ev["p"], ev["mde80"], u, cagr_r, cagr_c))

    res["rows"] = rows
    res["repro_gap"] = {k: dict(cagr=abs(rows[k]["cagr_rule"] - R204[k][0]),
                                mdd=abs(rows[k]["mdd_rule"] - R204[k][1])) for k in ROWS}
    res["repro_gap"]["B0"] = dict(cagr=abs(res["b0"]["cagr"] - R204["B0"][0]),
                                  mdd=abs(res["b0"]["mdd"] - R204["B0"][1]))
    rho = float(np.corrcoef(rule_er(x, rf, b, S["R1"]), rule_er(x, rf, b, S["R2"]))[0, 1])
    res["ess"] = dict(rho=rho, ess=float(2.0 / (1.0 + rho)))

    out = os.path.join(ROOT, "log", "recession-bot", "mdd_matched_r205.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    body = json.dumps(res, ensure_ascii=False, indent=1, default=float)
    with open(out, "w", encoding="utf-8") as fh:
        fh.write(body)
    print("identity_hold", res["identity_hold"], "ess", res["ess"])
    print("repro", res["repro_gap"])
    print("oracle", res["oracle"])
    print("md5", hashlib.md5(body.encode()).hexdigest())
    print("wrote", out)


if __name__ == "__main__":
    main()
