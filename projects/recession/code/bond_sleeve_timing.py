"""r206: 60/40 위에서 국채 40% 다리를 10년 금리 10개월 이평으로 재면 초과 샤프가 오르는가.

사전등록 projects/recession/prereg.md ## r206.
t_t   = 1[y_t < MA10(y)]              (금리 이평 아래 = 국채 보유), delay 1개월
w_b   = 0.4*t (R1 전량) / 0.4*(0.5+0.5*t) (R2 부분 50%)
e_y   = 0.6*(x-rf) + w_b*(b-rf) - 0.10*|w_b - w_b,prev|
e_0   = 0.6*(x-rf) + 0.4*(b-rf)
f     = SR_ex(e_y) - SR_ex(e_0)
판정 A f>0(두 행), B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import bond_leg as B  # noqa: E402
import portfolio6040 as Q  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
SEED = 206100
SEED_MDE = 206107
Z80 = 2.8016
DELTA = 0.10
START = "1962-11"
WARM = "1962-01"
ALPHA = 0.6
BETA = 0.4
SPAN = 10

ROWS = {"R1": dict(partial=1.0, seed=206100), "R2": dict(partial=0.5, seed=206101)}


def bond_signal(yv, span=SPAN, delay=1):
    """금리 이평 아래면 1(국채 보유). delay개월 뒤 적용."""
    n = len(yv)
    ma = np.full(n, np.nan)
    for i in range(n):
        if i + 1 >= span:
            ma[i] = yv[i - span + 1:i + 1].mean()
    raw = np.where(np.isnan(ma), 1.0, (yv < ma).astype(float))
    if delay > 0:
        raw = np.concatenate([np.ones(delay), raw[:-delay]])
    return raw


def legs(samp, t, partial, cost=COST):
    x, rf, b = samp["x"], samp["cash"], samp["bond"]
    wb = BETA * (1.0 - partial + partial * t)
    prev = np.concatenate(([wb[0]], wb[:-1]))
    e0 = ALPHA * (x - rf) + BETA * (b - rf)
    ey = ALPHA * (x - rf) + wb * (b - rf) - cost * np.abs(wb - prev)
    return e0, ey, wb


def judge(e0, ey, seed):
    f = B.sr_ex(ey) - B.sr_ex(e0)
    out = B.cboot(ey, e0, block=BLOCK, reps=REPS, seed=seed)
    se = float(out.std(ddof=1))
    h = len(ey) // 2
    return dict(n=int(len(ey)), f=float(f), p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_y=B.sr_ex(ey), sr_b=B.sr_ex(e0),
                half1=B.sr_ex(ey[:h]) - B.sr_ex(e0[:h]),
                half2=B.sr_ex(ey[h:]) - B.sr_ex(e0[h:]),
                q025=float(np.quantile(out, .025)), q975=float(np.quantile(out, .975)))


def verdict(ev):
    A = ev["f"] > 0
    Bc = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and Bc and C and D:
        v = "정보 있음"
    elif A and Bc and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(Bc), C=bool(C), D=bool(D))


def shuffled(t, seed):
    """청산 월 수와 전환 횟수를 보존하고 위치만 무작위로 바꾼 신호."""
    rng = np.random.default_rng(seed)
    n = len(t)
    out_sig = (t < 0.5).astype(float)
    sw = int(np.sum(out_sig[1:] != out_sig[:-1]))
    zeros = int(np.sum(out_sig > 0.5))
    pick = np.sort(rng.choice(np.arange(1, n), size=min(sw, n - 1), replace=False))
    flag = np.zeros(n)
    cur, j = 0.0, 0
    for i in range(n):
        if j < len(pick) and i == pick[j]:
            cur = 1.0 - cur
            j += 1
        flag[i] = cur
    z = np.where(flag > 0.5)[0]
    if zeros < len(z):
        flag[rng.choice(z, size=len(z) - zeros, replace=False)] = 0.0
    elif zeros > len(z):
        cand = np.where(flag < 0.5)[0]
        flag[rng.choice(cand, size=min(zeros - len(z), len(cand)), replace=False)] = 1.0
    return 1.0 - flag


def main():
    ser = P.us()
    yy = B.dgs10_monthly()
    months = ser["month"]
    keys = [int(m) for m in months]
    def next_key(k):  # P.mk = year*12+month-1 이므로 +1이 다음 달
        return k + 1
    bond = np.array([B.bond_ret(yy.get(k), yy.get(next_key(k)))
                     if (k in yy and next_key(k) in yy) else np.nan for k in keys])
    yld = np.array([yy.get(k, np.nan) for k in keys])
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], bond=bond)

    keep = np.array([(k in yy and next_key(k) in yy and P.ym(k) >= WARM) for k in keys])
    samp0 = B.sub(base, keep)
    yl = yld[keep]
    t_full = bond_signal(yl, span=SPAN, delay=1)
    keep2 = np.array([P.ym(int(m)) >= START for m in samp0["month"]])
    samp = B.sub(samp0, keep2)
    T = {k: t_full[keep2] for k in ROWS}

    res = {"meta": dict(n=int(keep2.sum()), start=P.ym(int(samp["month"][0])),
                        end=P.ym(int(samp["month"][-1])), cost=COST, block=BLOCK,
                        reps=REPS, delta_star=DELTA, span=SPAN, warm=P.ym(int(samp0["month"][0])),
                        rows=list(ROWS), seed=SEED)}

    # 자기검정 1: t == 1 -> f = 0
    e0a, eya, _ = legs(samp, np.ones(len(samp["month"])), 1.0)
    res["identity_ones"] = float(abs(B.sr_ex(eya) - B.sr_ex(e0a)))
    # 자기검정 2: t == 0 -> e_y = 0.6(x-rf), f 는 그 값과 일치
    e0b, eyb, _ = legs(samp, np.zeros(len(samp["month"])), 1.0)
    res["identity_zeros"] = float(abs((B.sr_ex(eyb) - B.sr_ex(e0b))
                                      - (B.sr_ex(ALPHA * (samp["x"] - samp["cash"])) - B.sr_ex(e0b))))
    # 재현: r204 창(1962-01~2026-09 777개월) 상시 계좌
    keep_r204 = np.array([(k in yy and next_key(k) in yy and P.ym(k) >= "1962-01") for k in keys])
    s204 = B.sub(base, keep_r204)
    e0_r204 = ALPHA * (s204["x"] - s204["cash"]) + BETA * (s204["bond"] - s204["cash"])
    res["repro_r204"] = dict(n=int(keep_r204.sum()), sr_b0=B.sr_ex(e0_r204))
    # 오라클: 다음 달 b-rf 부호를 미리 앎
    t_or = np.concatenate(([1.0], (np.diff(samp["bond"] - samp["cash"]) >= 0).astype(float)))
    e0o, eyo, _ = legs(samp, t_or, 1.0)
    res["oracle"] = dict(f=float(B.sr_ex(eyo) - B.sr_ex(e0o)), sr_or=B.sr_ex(eyo))

    rows = {}
    for k, spec in ROWS.items():
        t = T[k]
        e0, ey, wb = legs(samp, t, spec["partial"])
        ev = judge(e0, ey, spec["seed"])
        v, flags = verdict(ev)
        costs = {}
        for c in (0.0, 0.25, 0.50):
            e0c, eyc, _ = legs(samp, t, spec["partial"], cost=c)
            costs[str(c)] = float(B.sr_ex(eyc) - B.sr_ex(e0c))
        spans = {}
        for lab, lo in (("1990", "1990-01"), ("2000", "2000-01")):
            m = np.array([P.ym(int(mo)) >= lo for mo in samp["month"]])
            if m.sum() > 60:
                e0s, eys, _ = legs(B.sub(samp, m), t[m], spec["partial"])
                spans[lab] = dict(f=float(B.sr_ex(eys) - B.sr_ex(e0s)), n=int(m.sum()))
        drop = np.array([P.ym(int(mo)) not in ("2008-09", "2008-10") for mo in samp["month"]])
        e0d, eyd, _ = legs(B.sub(samp, drop), t[drop], spec["partial"])
        # 위양성: 위치만 무작위 40개
        fp = []
        for j in range(40):
            ts = shuffled(t, SEED + 900 + j)
            e0f, eyf, _ = legs(samp, ts, spec["partial"])
            fp.append(B.sr_ex(eyf) - B.sr_ex(e0f))
        fp = np.array(fp)
        rows[k] = dict(ev=ev, verdict=v, flags=flags, expo=float(wb.mean() / BETA),
                       exit_months=int(np.sum(t < 0.5)),
                       cagr_rule=P.cagr(ey + samp["cash"]), cagr_base=P.cagr(e0 + samp["cash"]),
                       mdd_rule=P.mdd(ey + samp["cash"]), mdd_base=P.mdd(e0 + samp["cash"]),
                       vol_rule=float(ey.std(ddof=1) * np.sqrt(12)),
                       vol_base=float(e0.std(ddof=1) * np.sqrt(12)),
                       costs=costs, spans=spans,
                       drop0809=float(B.sr_ex(eyd) - B.sr_ex(e0d)),
                       switches=int(np.sum(t[1:] != t[:-1])),
                       false_pos=dict(rate=float((fp > 0).mean()), mean=float(fp.mean()),
                                      sd=float(fp.std(ddof=1)), max=float(fp.max())))
        print(k, v, {kk: (round(vv, 4) if isinstance(vv, float) else vv) for kk, vv in ev.items()})

    res["rows"] = rows
    out = os.path.join(ROOT, "log", "recession-bot", "bond_sleeve_r206.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("wrote", out)


if __name__ == "__main__":
    main()
