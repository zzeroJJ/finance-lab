"""r211: 60/30/10 계좌에서 금 10%를 실질금리(10Y - CPI 인플레) 10개월 이평으로 재는 규칙.

사전등록 projects/recession/prereg.md ## r211.
pi_t = 100*(CPI_{t-1}/CPI_{t-13} - 1),  rr_t = DGS10_t - pi_t
s_t  = 1[rr_t < mean(rr_{t-9..t})]
e0 = 0.60(x-rf) + 0.30(b-rf) + 0.10(g-rf)
ey = 0.60(x-rf) + 0.30(b-rf) + w(g-rf) - 0.10*|w-w_prev|
  R1 w = 0.10*s,  R2 w = 0.10*(1 - 0.5*(1-s))
f = SR_ex(ey) - SR_ex(e0)
판정 A f>0(두 행), B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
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
import bond_leg as B  # noqa: E402
import real_terms as R  # noqa: E402
import gold_sleeve_timing as G  # noqa: E402  (build, legs, sr_ex, cagr, mdd, boot_pair, rho1_hac)

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
A_EQUITY, A_BOND, A_GOLD = 0.60, 0.30, 0.10
OUT = os.path.join(ROOT, "log", "recession-bot", "gold_realrate_r211.json")

ROWS = {
    "R1": dict(span=10, lag=1, partial=1.0, seed=211100),
    "R2": dict(span=10, lag=1, partial=0.5, seed=211110),
}
R209 = {"R1": 0.0215, "R2": 0.0115, "always_gold_sr": 0.5490}


def real_rate(lag=1):
    """월 -> 실질금리. lag개월 발표 지연된 CPI로 t-1..t-12 인플레를 만든다."""
    cpi = R.cpi_shiller()
    yy = B.dgs10_monthly()
    out = {}
    for m, y in yy.items():
        a = cpi.get(m - lag)
        b = cpi.get(m - lag - 12)
        if a is None or b is None or b <= 0:
            continue
        out[int(m)] = float(y) - 100.0 * (a / b - 1.0)
    return out


def signal_vec(samp, span=10, lag=1):
    """s_t = 1[rr_t < mean(rr_{t-span+1..t})]. 연속 10개월이 다 있어야 값을 낸다."""
    rr = real_rate(lag)
    months = [int(m) for m in samp["month"]]
    s = np.ones(len(months))
    rrv = np.full(len(months), np.nan)
    for i, m in enumerate(months):
        win = [rr.get(m - k) for k in range(span)]
        if any(v is None for v in win):
            s[i] = 1.0           # 워밍 구간은 보유(r209와 같은 처리)
            continue
        avg = float(np.mean(win))
        rrv[i] = rr[m]
        s[i] = 1.0 if rr[m] < avg else 0.0
    return s, rrv


def sub_sample(samp, mask):
    return {k: samp[k][mask] for k in ("month", "x", "rf", "bond", "gold")}


def weights(s, partial):
    w = A_GOLD * s if partial >= 1.0 else A_GOLD * (1.0 - partial * (1.0 - s))
    sd = np.concatenate(([A_GOLD], w[:-1]))     # delay 1개월, 첫 달은 보유로 채움
    return sd


def judge(samp, span, lag, partial, seed, cost=COST):
    s, rrv = signal_vec(samp, span, lag)
    w = weights(s, partial)
    e0, ey, w = G.legs(samp, w, cost)
    f = G.sr_ex(ey) - G.sr_ex(e0)
    out = G.boot_pair(ey, e0, block=BLOCK, reps=REPS, seed=seed)
    se = float(out.std(ddof=1))
    h = len(ey) // 2
    r1, hac = G.rho1_hac(ey)
    ev = dict(n=int(len(ey)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
              sr_y=G.sr_ex(ey), sr_b=G.sr_ex(e0),
              half1=G.sr_ex(ey[:h]) - G.sr_ex(e0[:h]),
              half2=G.sr_ex(ey[h:]) - G.sr_ex(e0[h:]),
              q025=float(np.quantile(out, .025)), q975=float(np.quantile(out, .975)),
              rho1=r1, hac_ratio=hac,
              cagr_y=G.cagr(ey + samp["rf"]), cagr_b=G.cagr(e0 + samp["rf"]),
              mdd_y=G.mdd(ey + samp["rf"]), mdd_b=G.mdd(e0 + samp["rf"]),
              vol_y=float(np.std(ey + samp["rf"], ddof=1) * np.sqrt(12.0)),
              vol_b=float(np.std(e0 + samp["rf"], ddof=1) * np.sqrt(12.0)),
              gold_w_mean=float(np.mean(w)), exit_months=int(np.sum(s < 1.0 - 1e-12)),
              switches=int(np.sum(s[1:] != s[:-1])),
              rr_mean=float(np.nanmean(rrv)), rr_hold_frac=float(np.mean(s)))
    return ev, s, w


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


def main():
    samp = G.build()
    res = {"meta": dict(n=int(len(samp["month"])), start=P.ym(int(samp["month"][0])),
                        end=P.ym(int(samp["month"][-1])), cost=COST, block=BLOCK, reps=REPS,
                        delta_star=DELTA, w=dict(eq=A_EQUITY, bond=A_BOND, gold=A_GOLD),
                        x_mean=float(np.mean(samp["x"])), rf_mean=float(np.mean(samp["rf"])),
                        bond_mean=float(np.mean(samp["bond"])),
                        gold_mean=float(np.mean(samp["gold"])))}

    res["rows"] = {}
    sig = {}
    for k, cfg in ROWS.items():
        ev, s, w = judge(samp, cfg["span"], cfg["lag"], cfg["partial"], cfg["seed"])
        v, fl = verdict(ev)
        ev["verdict"] = v
        ev["flags"] = fl
        res["rows"][k] = ev
        sig[k] = s

    # 자기검정 1: s=1이면 f=0
    ones = np.ones(len(samp["month"]))
    e0, ey, _ = G.legs(samp, A_GOLD * ones)
    res["identity_hold"] = float(abs(G.sr_ex(ey) - G.sr_ex(e0)))
    e0, ey, _ = G.legs(samp, A_GOLD * ones, cost=0.0)
    res["identity_equal_w"] = float(abs(G.sr_ex(ey) - G.sr_ex(e0)))

    # 재현 1: r209 이평 신호 판 (같은 코드 경로)
    rep = {}
    for k, partial, seed in (("R1", 1.0, 209100), ("R2", 0.5, 209110)):
        ev209, _ = G.judge(samp, 10, partial, seed)
        rep[k] = dict(f=float(ev209["f"]), r209=R209[k],
                      gap=float(abs(ev209["f"] - R209[k])), always_sr=float(ev209["sr_b"]))
    res["repro_r209"] = rep
    res["always_gold_gap"] = float(abs(rep["R1"]["always_sr"] - R209["always_gold_sr"]))

    # 벤치마크
    r0 = samp["x"]
    res["B0"] = dict(sr_ex=G.sr_ex(r0 - samp["rf"]), cagr=G.cagr(r0), mdd=G.mdd(r0),
                     vol=float(np.std(r0, ddof=1) * np.sqrt(12.0)))

    # 오라클: 다음 달 금 초과수익 부호를 미리 아는 판
    s_or = (samp["gold"] >= 0.0).astype(float)
    w_or = A_GOLD * s_or          # 완전예지: 지연 0(사전등록 §7)
    e0o, eyo, _ = G.legs(samp, w_or)
    res["oracle"] = dict(f=float(G.sr_ex(eyo) - G.sr_ex(e0o)),
                         hold_frac=float(np.mean(s_or)))

    # 위약: 순환 이동 40회
    ph = {}
    for k in ROWS:
        w = weights(sig[k], ROWS[k]["partial"])
        n = len(w)
        e0p, _, _ = G.legs(samp, w)
        fs = []
        for j in range(40):
            rng = np.random.default_rng(211200 + j)
            kk = int(rng.integers(1, n - 1))
            _, eyp, _ = G.legs(samp, np.roll(w, kk))
            fs.append(float(G.sr_ex(eyp) - G.sr_ex(e0p)))
        fs = np.array(fs)
        obs = res["rows"][k]["f"]
        ph[k] = dict(mean=float(fs.mean()), sd=float(fs.std(ddof=1)),
                     pct=float((fs <= obs).mean()), pos=float((fs > 0).mean()))
    res["placebo"] = ph

    # 기계적 몫: 같은 평균 금 비중 상시 계좌
    mech = {}
    for k in ROWS:
        g = res["rows"][k]["gold_w_mean"]
        e_g = A_EQUITY * (samp["x"] - samp["rf"]) + A_BOND * (samp["bond"] - samp["rf"]) \
            + g * (samp["gold"] - samp["rf"])
        e0m, _, _ = G.legs(samp, A_GOLD * ones)
        mech[k] = dict(sr_ex=float(G.sr_ex(e_g)),
                       diff=float(res["rows"][k]["sr_y"] - G.sr_ex(e_g)))
    res["mech"] = mech

    # 민감도
    sens = {}
    for k in ROWS:
        cfg = ROWS[k]
        d = {}
        for c in (0.0, 0.25, 0.50):
            ev, _, _ = judge(samp, cfg["span"], cfg["lag"], cfg["partial"], cfg["seed"], cost=c)
            d["cost_%s" % c] = float(ev["f"])
        for span in (6, 12):
            ev, _, _ = judge(samp, span, cfg["lag"], cfg["partial"], cfg["seed"])
            d["span_%d" % span] = float(ev["f"])
        for lag in (0, 2):
            ev, _, _ = judge(samp, cfg["span"], lag, cfg["partial"], cfg["seed"])
            d["lag_%d" % lag] = float(ev["f"])
        m90 = np.array([P.ym(int(mo)) >= "1990-01" for mo in samp["month"]])
        s90, _ = signal_vec(sub_sample(samp, m90), cfg["span"], cfg["lag"])
        w90 = weights(s90, cfg["partial"])
        e0s, eys, _ = G.legs(sub_sample(samp, m90), w90)
        d["from_1990"] = dict(f=float(G.sr_ex(eys) - G.sr_ex(e0s)), n=int(m90.sum()))
        pre = ~m90
        if pre.sum() > 60:
            sp, _ = signal_vec(sub_sample(samp, pre), cfg["span"], cfg["lag"])
            wp = weights(sp, cfg["partial"])
            e0p, eyp, _ = G.legs(sub_sample(samp, pre), wp)
            d["before_1990"] = dict(f=float(G.sr_ex(eyp) - G.sr_ex(e0p)), n=int(pre.sum()))
        sens[k] = d
    res["sensitivity"] = sens

    # ESS: 두 행 계열 상관으로 근사한 유효 시험 수
    ev1 = res["rows"]["R1"]
    ev2 = res["rows"]["R2"]
    w1 = weights(sig["R1"], 1.0)
    w2 = weights(sig["R2"], 0.5)
    res["w_corr"] = float(np.corrcoef(w1, w2)[0, 1])
    e1 = ev1["sr_y"], ev1["sr_b"]
    res["ess"] = float(2.0 / (1.0 + res["w_corr"]))

    body = json.dumps(res, indent=1, sort_keys=True, default=float)
    res["md5"] = hashlib.md5(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        fh.write(json.dumps(res, indent=1, sort_keys=True, default=float))
    print(json.dumps({k: res[k] for k in ("meta", "rows", "identity_hold", "identity_equal_w",
                                          "repro_r209", "always_gold_gap", "B0", "oracle")},
                     indent=1, sort_keys=True, default=float))
    print("placebo", res["placebo"])
    print("mech", res["mech"])
    print("sens", res["sensitivity"])
    print("w_corr %.6f md5 %s" % (res["w_corr"], res["md5"]))


if __name__ == "__main__":
    main()
