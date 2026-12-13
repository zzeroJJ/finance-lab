"""r204: 60/40 계좌(주식 60% + 10년 국채 40%) 위에서 이평선10 청산의 초과 샤프 우위.

사전등록 projects/recession/prereg.md ## r204.
e_0 = a*(x-rf) + b_w*(bond-rf)                       (상시)
e_y = w*(x-rf) + b_w*(bond-rf) - 0.10*|w-w_prev|     (규칙, w = a*s)
f = SR_ex(e_y) - SR_ex(e_0)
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
import ma_robust as M  # noqa: E402
import bond_leg as B  # noqa: E402  (dgs10_monthly, bond_ret, sr_ex, cboot, sub)

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1962-01"
ALPHA = 0.6
BETA = 0.4

ROWS = {
    "R1": dict(span=10, partial=1.0, seed=204100),
    "R2": dict(span=10, partial=0.5, seed=204101),
}
R193 = {"R1": 0.0424, "R2": 0.0273}
R186 = {"R1": 0.1462, "R2": 0.1062}


def legs(samp, s, alpha=ALPHA, beta=BETA, cost=COST):
    x = samp["x"]
    rf = samp["cash"]
    b = samp["bond"]
    w = alpha * s
    prev = np.concatenate(([w[0]], w[:-1]))
    dw = cost * np.abs(w - prev)
    e0 = alpha * (x - rf) + beta * (b - rf)
    ey = w * (x - rf) + beta * (b - rf) - dw
    return e0, ey, w


def judge(e0, ey, seed, block=BLOCK, reps=REPS):
    f = B.sr_ex(ey) - B.sr_ex(e0)
    out = B.cboot(ey, e0, block=block, reps=reps, seed=seed)
    se = float(out.std(ddof=1))
    h = len(ey) // 2
    return dict(n=int(len(ey)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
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


def fake_signal(s, seed, partial):
    """청산 월 수와 전환 횟수를 보존하고 위치만 무작위로 바꾼 신호(partial 단계 보존)."""
    rng = np.random.default_rng(seed)
    n = len(s)
    out_sig = (s < 1.0 - 1e-12).astype(float)   # 1이면 청산 상태
    switches = int(np.sum(out_sig[1:] != out_sig[:-1]))
    zeros = int(np.sum(out_sig > 0.5))
    pick = np.sort(rng.choice(np.arange(1, n), size=min(switches, n - 1), replace=False))
    flag = np.zeros(n)
    cur = 0.0
    j = 0
    for i in range(n):
        if j < len(pick) and i == pick[j]:
            cur = 1.0 - cur
            j += 1
        flag[i] = cur
    z = np.where(flag > 0.5)[0]
    if zeros < len(z):
        drop = rng.choice(z, size=len(z) - zeros, replace=False)
        flag[drop] = 0.0
    elif zeros > len(z):
        cand = np.where(flag < 0.5)[0]
        add = rng.choice(cand, size=min(zeros - len(z), len(cand)), replace=False)
        flag[add] = 1.0
    return 1.0 - partial * flag


def main():
    ser = P.us()
    yy = B.dgs10_monthly()
    months = ser["month"]
    bond = np.array([B.bond_ret(yy.get(int(m)), yy.get(int(m) + 1))
                     if (int(m) in yy and int(m) + 1 in yy) else np.nan for m in months])
    keep = np.array([(int(m) in yy and int(m) + 1 in yy and P.ym(int(m)) >= START) for m in months])
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], bond=bond)
    samp = B.sub(base, keep)

    full = {k: M.weights_long(base, span=ROWS[k]["span"], band=0.0, hold=1, delay=1,
                              partial=ROWS[k]["partial"]) for k in ROWS}
    S = {k: full[k][keep] for k in ROWS}

    res = {"meta": dict(n=int(keep.sum()), start=P.ym(int(samp["month"][0])),
                        end=P.ym(int(samp["month"][-1])), cost=COST, block=BLOCK, reps=REPS,
                        delta_star=DELTA, start_lock=START, alpha=ALPHA, beta=BETA,
                        x_mean=float(np.mean(samp["x"])), rf_mean=float(np.mean(samp["cash"])),
                        bond_mean=float(np.mean(samp["bond"])))}

    # 자기검정 1: s=1이면 f=0
    ones = np.ones(int(keep.sum()))
    e0, ey, _ = legs(samp, ones)
    res["identity_hold"] = float(abs(B.sr_ex(ey) - B.sr_ex(e0)))

    # 자기검정 2, 3 (같은 창에서 대조)
    ident = {}
    for k in ROWS:
        s_k = S[k]
        prev = np.concatenate(([s_k[0]], s_k[:-1]))
        dw = COST * np.abs(s_k - prev)
        e_b193 = s_k * (samp["x"] - samp["cash"]) - dw
        e_y193 = s_k * (samp["x"] - samp["cash"]) + (1.0 - s_k) * (samp["bond"] - samp["cash"]) - dw
        ident[k + "_r193"] = float(B.sr_ex(e_y193) - B.sr_ex(e_b193))
        e0c, eyc, _ = legs(samp, s_k, alpha=ALPHA, beta=0.0)
        ident[k + "_beta0"] = float(B.sr_ex(eyc) - B.sr_ex(e0c))
    # 전체 창(1927-12~2026-09) 재현: r019 +0.1462, r154 +0.1062
    full_rep = {}
    for k in ("R1", "R2"):
        w_full = M.weights_long(base, span=ROWS[k]["span"], band=0.0, hold=1, delay=1,
                                partial=ROWS[k]["partial"])
        e_b = w_full * (base["x"] - base["cash"]) - COST * np.abs(w_full - np.concatenate(([w_full[0]], w_full[:-1])))
        full_rep[k] = float(B.sr_ex(e_b) - B.sr_ex(base["x"] - base["cash"]))
    res["identity_r193"] = {k: round(v, 4) for k, v in ident.items()}
    res["identity_beta0"] = {k: round(ident[k + "_beta0"], 4) for k in ROWS}
    res["full_window_rep"] = {k: round(v, 4) for k, v in full_rep.items()}
    res["repro_gap"] = {k: float(abs(ident[k + "_r193"] - R193[k])) for k in ROWS}
    res["repro_gap_full"] = {k: float(abs(full_rep[k] - R186[k])) for k in ROWS}
    print("identity hold %.1e" % res["identity_hold"])
    print("r193 same-window", res["identity_r193"], "gap", res["repro_gap"])
    print("beta0 same-window", res["identity_beta0"])
    print("full-window r019/r154", res["full_window_rep"], "gap", res["repro_gap_full"])

    # 검출: 구조 오라클 (다음 달 x-rf 부호를 미리 안다)
    oracle = (samp["x"] - samp["cash"] >= 0).astype(float)
    e0o, eyo, _ = legs(samp, oracle)
    res["oracle"] = dict(f=float(B.sr_ex(eyo) - B.sr_ex(e0o)),
                         charge=float(1.0 - oracle.mean()))

    # 위양성: 가짜 신호 40개
    fake = {}
    for k in ROWS:
        fs = []
        for j in range(40):
            s_f = fake_signal(S[k], 204000 + j, ROWS[k]["partial"])
            e0f, eyf, _ = legs(samp, s_f)
            fs.append(float(B.sr_ex(eyf) - B.sr_ex(e0f)))
        fs = np.array(fs)
        fake[k] = dict(mean=float(fs.mean()), sd=float(fs.std(ddof=1)),
                       pos=float((fs > 0).mean()), max=float(fs.max()))
    res["fake"] = fake
    print("fake", fake)

    rows = {}
    for k, spec in ROWS.items():
        e0, ey, w = legs(samp, S[k])
        ev = judge(e0, ey, spec["seed"])
        v, flags = verdict(ev)
        g = float(w.mean())
        e_g = g * (samp["x"] - samp["cash"]) + BETA * (samp["bond"] - samp["cash"])
        # 비용 민감도
        costs = {}
        for c in (0.0, 0.25, 0.50):
            e0c, eyc, _ = legs(samp, S[k], cost=c)
            costs[str(c)] = float(B.sr_ex(eyc) - B.sr_ex(e0c))
        # 구간
        sub_spans = {}
        for lab, lo in (("1990", "1990-01"), ("2000", "2000-01")):
            m = np.array([P.ym(int(mo)) >= lo for mo in samp["month"]])
            if m.sum() > 60:
                e0s, eys, _ = legs(B.sub(samp, m), S[k][m])
                sub_spans[lab] = dict(f=float(B.sr_ex(eys) - B.sr_ex(e0s)), n=int(m.sum()))
        # 2008-09 제외
        drop = np.array([P.ym(int(mo)) not in ("2008-09", "2008-10") for mo in samp["month"]])
        e0d, eyd, _ = legs(B.sub(samp, drop), S[k][drop])
        rows[k] = dict(ev=ev, verdict=v, flags=flags, expo=float(S[k].mean()),
                       expo_cap=g, sr_const_matched=float(B.sr_ex(e_g)),
                       gap_matched=float(B.sr_ex(ey) - B.sr_ex(e_g)),
                       cagr_rule=P.cagr(ey + samp["cash"]),
                       cagr_base=P.cagr(e0 + samp["cash"]),
                       mdd_rule=P.mdd(ey + samp["cash"]),
                       mdd_base=P.mdd(e0 + samp["cash"]),
                       vol_rule=float(ey.std(ddof=1) * np.sqrt(12)),
                       vol_base=float(e0.std(ddof=1) * np.sqrt(12)),
                       costs=costs, spans=sub_spans,
                       drop0809=float(B.sr_ex(eyd) - B.sr_ex(e0d)),
                       switches=int(np.sum(S[k][1:] != S[k][:-1])))
        print(k, v, {kk: round(vv, 4) if isinstance(vv, float) else vv for kk, vv in ev.items()})

    res["rows"] = rows
    out = os.path.join(ROOT, "log", "recession-bot", "portfolio6040_r204.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("wrote", out)


if __name__ == "__main__":
    main()
