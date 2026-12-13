"""r203: 국채 다리(r193)의 초과 샤프 우위가 CPI 조정 실질 기준에서도 남는가.

사전등록 projects/recession/prereg.md ## r203.
명목 초과수익 e (%p/월) -> 실질 z = e/(1+pi/100)
f_real = SR_ex(z_국채) - SR_ex(z_빌)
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
import bond_leg as B  # noqa: E402  (dgs10_monthly, bond_ret, legs, sr_ex, cboot)
import real_terms as R  # noqa: E402  (cpi_shiller, infl, real_excess)

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1962-01"

ROWS = {
    "R1": dict(span=10, partial=1.0, seed=203100),
    "R2": dict(span=10, partial=0.5, seed=203101),
}
R193 = {"R1": 0.0424, "R2": 0.0273}


def judge(zy, zb, seed, block=BLOCK, reps=REPS):
    f = B.sr_ex(zy) - B.sr_ex(zb)
    out = B.cboot(zy, zb, block=block, reps=reps, seed=seed)
    se = float(out.std(ddof=1))
    h = len(zy) // 2
    return dict(n=int(len(zy)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_y=B.sr_ex(zy), sr_b=B.sr_ex(zb),
                half1=B.sr_ex(zy[:h]) - B.sr_ex(zb[:h]),
                half2=B.sr_ex(zy[h:]) - B.sr_ex(zb[h:]),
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


def real_cagr_mdd(total, pi):
    z = 100.0 * ((1.0 + total / 100.0) / (1.0 + pi / 100.0) - 1.0)
    eq = np.cumprod(1.0 + z / 100.0)
    n = len(z)
    cagr = 100.0 * (eq[-1] ** (12.0 / n) - 1.0)
    peak = np.maximum.accumulate(eq)
    return float(cagr), float(100.0 * (eq / peak - 1.0).min())


def main():
    ser = P.us()
    yy = B.dgs10_monthly()
    months = ser["month"]
    bond = np.array([B.bond_ret(yy.get(int(m)), yy.get(int(m) + 1))
                     if (int(m) in yy and int(m) + 1 in yy) else np.nan for m in months])
    keep = np.array([(int(m) in yy and int(m) + 1 in yy and P.ym(int(m)) >= START)
                     for m in months])
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], bond=bond)
    samp = B.sub(base, keep)
    pi_all = R.infl(months, R.cpi_shiller())
    pi = pi_all[keep]
    print("n %d %s~%s pi mean %.4f sd %.4f" % (keep.sum(), P.ym(int(samp["month"][0])),
                                                P.ym(int(samp["month"][-1])), pi.mean(), pi.std(ddof=1)))

    res = {"id": "r203", "window": "%s~%s" % (P.ym(int(samp["month"][0])), P.ym(int(samp["month"][-1]))),
           "n": int(keep.sum()), "window_end": P.ym(int(samp["month"][-1])), "cost_bp": COST,
           "block": BLOCK, "reps": REPS, "delta_star": DELTA, "start_lock": START,
           "cpi": "shiller_ie_data_monthly.cpi", "pi_mean": float(pi.mean()),
           "pi_sd": float(pi.std(ddof=1))}

    # 명목 재현 (r193)
    rep = {}
    for k, spec in ROWS.items():
        w = M.weights_long(base, span=spec["span"], band=0.0, hold=1, delay=1,
                           partial=spec["partial"])[keep]
        eb, ey = B.legs(samp, w)
        rep[k] = dict(f=B.sr_ex(ey) - B.sr_ex(eb), sr_y=B.sr_ex(ey), sr_b=B.sr_ex(eb))
    res["repro_nominal"] = rep
    print("repro nominal R1 %+.4f (r193 +0.0424) R2 %+.4f (r193 +0.0273)"
          % (rep["R1"]["f"], rep["R2"]["f"]))

    # 자기검정
    ident = {}
    w1 = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)[keep]
    eb, ey = B.legs(samp, w1)
    f_nom = B.sr_ex(ey) - B.sr_ex(eb)
    f_pi0 = B.sr_ex(R.real_excess(ey, np.zeros_like(pi))) - B.sr_ex(R.real_excess(eb, np.zeros_like(pi)))
    ident["pi_zero"] = float(abs(f_pi0 - f_nom))
    f_pibar = B.sr_ex(R.real_excess(ey, np.full_like(pi, pi.mean()))) - \
        B.sr_ex(R.real_excess(eb, np.full_like(pi, pi.mean())))
    ident["pi_const"] = float(abs(f_pibar - f_nom))
    b_eq = dict(samp, bond=samp["cash"])
    eb2, ey2 = B.legs(b_eq, w1)
    ident["bond_eq_rf"] = float(abs(B.sr_ex(R.real_excess(ey2, pi)) - B.sr_ex(R.real_excess(eb2, pi))))
    zeros = np.zeros(int(keep.sum()))
    eb3, ey3 = B.legs(samp, zeros + 1.0)
    ident["w_eq_1"] = float(abs(B.sr_ex(R.real_excess(ey3, pi)) - B.sr_ex(R.real_excess(eb3, pi))))
    res["identity"] = ident
    print("identity", ident)

    rows = {}
    for k, spec in ROWS.items():
        w = M.weights_long(base, span=spec["span"], band=0.0, hold=1, delay=1,
                           partial=spec["partial"])[keep]
        eb, ey = B.legs(samp, w)
        zy, zb = R.real_excess(ey, pi), R.real_excess(eb, pi)
        ev = judge(zy, zb, spec["seed"])
        v, cond = verdict(ev)
        ev["verdict"], ev["cond"] = v, cond
        ev["f_nominal"] = B.sr_ex(ey) - B.sr_ex(eb)
        ev["expo"] = float(w.mean())
        cy, my = real_cagr_mdd(ey + samp["cash"], pi)
        cb, mb = real_cagr_mdd(eb + samp["cash"], pi)
        ev.update(real_cagr_y=cy, real_mdd_y=my, real_cagr_b=cb, real_mdd_b=mb)
        rows[k] = ev
        print("%s f_real %+.4f (nom %+.4f) p %.4f halves %+.4f/%+.4f MDE %.4f SR %+.4f/%+.4f "
              "real CAGR %.3f/%.3f real MDD %.2f/%.2f -> %s"
              % (k, ev["f"], ev["f_nominal"], ev["p"], ev["half1"], ev["half2"], ev["mde80"],
                 ev["sr_y"], ev["sr_b"], cy, cb, my, mb, v))
    order = sorted(rows, key=lambda k: rows[k]["p"])
    run = 0.0
    for i, k in enumerate(order):
        run = min(1.0, max(run, (len(order) - i) * rows[k]["p"]))
        rows[k]["holm"] = run
    e = {k: B.legs(samp, M.weights_long(base, span=10, band=0.0, hold=1, delay=1,
                                        partial=ROWS[k]["partial"])[keep])[1] for k in ROWS}
    corr = float(np.corrcoef(e["R1"], e["R2"])[0, 1])
    m = len(order)
    res["rows"] = rows
    res["ess"] = dict(corr=corr, ess=m / (1 + (m - 1) * corr))
    print("ESS %.3f (corr %.4f)" % (res["ess"]["ess"], corr))

    # 반쪽 경계 날짜
    h = int(keep.sum()) // 2
    res["halves"] = [P.ym(int(samp["month"][0])), P.ym(int(samp["month"][h - 1])),
                     P.ym(int(samp["month"][h])), P.ym(int(samp["month"][-1]))]

    # 검출: 국채 초과수익 +0.30%p/월 오라클
    w = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)[keep]
    bump = dict(samp, bond=samp["bond"] + 0.30)
    eb4, ey4 = B.legs(bump, w)
    orc = judge(R.real_excess(ey4, pi), R.real_excess(eb4, pi), 203900, reps=800)
    res["oracle"] = orc
    print("oracle f %+.4f p %.4f" % (orc["f"], orc["p"]))

    # 결정성
    eb5, ey5 = B.legs(samp, w)
    a = judge(R.real_excess(ey5, pi), R.real_excess(eb5, pi), 203100)
    b = judge(R.real_excess(ey5, pi), R.real_excess(eb5, pi), 203100)
    res["determinism"] = float(max(abs(a["f"] - b["f"]), abs(a["p"] - b["p"])))
    print("determinism", res["determinism"])

    # 강건성
    rob = {}
    ms = np.array([P.ym(int(x)) for x in samp["month"]])
    for k, spec in ROWS.items():
        wk = M.weights_long(base, span=spec["span"], band=0.0, hold=1, delay=1,
                            partial=spec["partial"])[keep]
        eb, ey = B.legs(samp, wk)
        r = {}
        for c in (0.0, 0.25, 0.50):
            ebc, eyc = B.legs(samp, wk, cost=c)
            ev = judge(R.real_excess(eyc, pi), R.real_excess(ebc, pi), spec["seed"], reps=800)
            r["cost%.2f" % c] = dict(f=ev["f"], p=ev["p"])
        for lab, cond in (("y1973_82", (ms >= "1973-01") & (ms <= "1982-12")),
                          ("ge1990", ms >= "1990-01"), ("lt1990", ms < "1990-01")):
            ev = judge(R.real_excess(ey[cond], pi[cond]), R.real_excess(eb[cond], pi[cond]),
                       spec["seed"] + 7, reps=800)
            r[lab] = dict(f=ev["f"], p=ev["p"], n=ev["n"])
        rob[k] = r
    res["robust"] = rob
    print(json.dumps({k: {kk: round(vv["f"], 4) for kk, vv in v.items()}
                      for k, v in rob.items()}, ensure_ascii=False))

    # 서술: 인플레이션 상위 20% 달의 국채 초과수익
    q = float(np.quantile(pi, .80))
    hi = pi >= q
    ex = (samp["bond"] - samp["cash"])
    res["inflation_split"] = dict(pi_q80=q, hi_share=float(hi.mean()),
                                  bond_ex_hi=float(ex[hi].mean()),
                                  bond_ex_lo=float(ex[~hi].mean()),
                                  n_hi=int(hi.sum()), n_lo=int((~hi).sum()))
    print("inflation split", res["inflation_split"])

    os.makedirs(os.path.join(HERE, "..", "experiments", "r203"), exist_ok=True)
    with open(os.path.join(HERE, "..", "experiments", "r203", "r203_out.json"), "w",
              encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    with open(os.path.join(ROOT, "log", "recession-bot", "bond_real_r203.json"), "w",
              encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("saved")


if __name__ == "__main__":
    main()
