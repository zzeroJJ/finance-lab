"""r193: 이평선10 청산 규칙의 현금 다리를 T-bill 대신 10년 국채(상수만기 롤)로.

사전등록 projects/recession/prereg.md ## r193.
e_b = w*(x-rf) - 0.10|dw|                      (빌 다리)
e_y = w*(x-rf) + (1-w)*(r_bond-rf) - 0.10|dw|  (국채 다리)
f = SR_ex(e_y) - SR_ex(e_b)
판정: A f>0, B p_boot<.025(Holm m=2), C 반쪽 둘 다>0, D MDE80<=0.10
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
RAW = os.path.join(ROOT, "data", "raw")
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1962-01"

ROWS = {
    "R1": dict(span=10, partial=1.0, seed=193100),
    "R2": dict(span=10, partial=0.5, seed=193101),
}


def dgs10_monthly():
    by_m = {}
    with open(os.path.join(RAW, "DGS10.csv"), encoding="utf-8") as fh:
        next(fh)
        for line in fh:
            c = line.strip().split(",")
            if len(c) < 2 or not c[1]:
                continue
            try:
                v = float(c[1])
            except ValueError:
                continue
            by_m.setdefault(P.mk(c[0]), []).append(v)
    return {k: float(np.mean(v)) for k, v in by_m.items()}


def bond_ret(y0, y1):
    """par 10y 반년 쿠폰 채권 1개월 보유 총수익(%p/월). y는 %/년."""
    c = y0 / 2.0
    i = y1 / 200.0
    pv = 0.0
    for k in range(1, 21):
        pv += c / (1.0 + i) ** (0.8333 + (k - 1))
    pv += 100.0 / (1.0 + i) ** 19.8333
    # 매입 시점 dirty 가격이 100(직전 쿠폰 직후)이므로 경과이자를 따로 더하지 않는다.
    # 단위는 %p/월, 다른 계열(x, cash)과 같게 맞춘다.
    return 100.0 * (pv / 100.0 - 1.0)


def bond_ret_const(y):
    return bond_ret(y, y)


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def legs(ser, w, cost=COST, bond=None):
    x = ser["x"]
    rf = ser["cash"]
    b = ser["bond"] if bond is None else bond
    prev = np.concatenate(([w[0]], w[:-1]))
    dw = cost * np.abs(w - prev)
    eb = w * (x - rf) - dw
    ey = w * (x - rf) + (1.0 - w) * (b - rf) - dw
    return eb, ey


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(ser, w, cost=COST, block=BLOCK, seed=0, reps=REPS):
    eb, ey = legs(ser, w, cost=cost)
    f = sr_ex(ey) - sr_ex(eb)
    out = cboot(ey, eb, block=block, reps=reps, seed=seed)
    se = float(out.std(ddof=1))
    h = len(ey) // 2
    return dict(n=int(len(ey)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex_bond=sr_ex(ey), sr_ex_bill=sr_ex(eb),
                half1=sr_ex(ey[:h]) - sr_ex(eb[:h]), half2=sr_ex(ey[h:]) - sr_ex(eb[h:]),
                cagr_bond=P.cagr(ey + ser["cash"]), cagr_bill=P.cagr(eb + ser["cash"]),
                mdd_bond=P.mdd(ey + ser["cash"]), mdd_bill=P.mdd(eb + ser["cash"]),
                expo=float(w.mean()))


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .025
    C = ev["half1"] > 0 and ev["half2"] > 0
    D = ev["mde80"] <= DELTA
    if A and B and C and D:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif not A:
        v = "정보 없음"
    else:
        v = "미확정"
    return v, dict(A=bool(A), B=bool(B), C=bool(C), D=bool(D))


def sub(ser, keep):
    return {k: v[keep] for k, v in ser.items()}


def main():
    ser = P.us()
    yy = dgs10_monthly()
    months = ser["month"]
    bond = np.array([bond_ret(yy.get(int(m)), yy.get(int(m) + 1))
                     if (int(m) in yy and int(m) + 1 in yy) else np.nan for m in months])
    keep = np.array([(int(m) in yy and int(m) + 1 in yy and P.ym(int(m)) >= START) for m in months])
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], bond=bond)

    # 재현: 전체 창(1927-12~2026-09)에서 빌 다리 f_ex
    wfull = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)
    wfull5 = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=0.5)
    rep = {}
    for lab, w in (("r019", wfull), ("r154", wfull5)):
        eb, _ = legs(base, w)
        rep[lab] = sr_ex(eb) - sr_ex(base["x"] - base["cash"])
    print("repro r019 %+.4f r154 %+.4f" % (rep["r019"], rep["r154"]))

    # 항등식: y 상수
    ybar = float(np.mean([v for k, v in yy.items() if P.ym(k) >= START]))
    bconst = np.full(len(months), bond_ret_const(ybar))
    ident = {}
    bsub = dict(base, bond=bconst)
    w_b = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)[keep]
    e1, e2 = legs(sub(bsub, keep), w_b)
    ident["const_y"] = float(abs(sr_ex(e2) - sr_ex(e1)))
    rr = sub(base, keep)["bond"]
    ident["const_y_gap_pct"] = float(np.max(np.abs(bconst[keep] - ybar / 12.0)))
    e1r, e2r = legs(sub(dict(base, bond=base["cash"]), keep), w_b)
    ident["bond_eq_rf"] = float(abs(sr_ex(e2r) - sr_ex(e1r)))
    zeros = np.zeros(int(keep.sum()))
    e1, e2 = legs(sub(base, keep), zeros + 1.0)
    ident["w_eq_1"] = float(abs(sr_ex(e2) - sr_ex(e1)))
    print("identity", ident)

    samp = sub(base, keep)
    res = {"meta": dict(n=int(keep.sum()), start=P.ym(int(samp["month"][0])), end=P.ym(int(samp["month"][-1])),
                        cost=COST, block=BLOCK, reps=REPS, delta_star=DELTA, start_lock=START,
                        y_mean=ybar, bond_mean=float(np.nanmean(samp["bond"]))),
           "repro": rep, "identity": ident}

    rows = {}
    for k, spec in ROWS.items():
        w = M.weights_long(base, span=spec["span"], band=0.0, hold=1, delay=1, partial=spec["partial"])[keep]
        ev = evaluate(samp, w, seed=spec["seed"])
        v, cond = verdict(ev)
        ev["verdict"], ev["cond"] = v, cond
        rows[k] = ev
        print("%s f %+.4f p %.4f halves %+.4f/%+.4f SR %+.4f/%+.4f MDE %.4f cagr %.2f/%.2f mdd %.2f/%.2f -> %s"
              % (k, ev["f"], ev["p"], ev["half1"], ev["half2"], ev["sr_ex_bond"], ev["sr_ex_bill"],
                 ev["mde80"], ev["cagr_bond"], ev["cagr_bill"], ev["mdd_bond"], ev["mdd_bill"], v))
    order = sorted(rows, key=lambda k: rows[k]["p"])
    run = 0.0
    for i, k in enumerate(order):
        run = min(1.0, max(run, (len(order) - i) * rows[k]["p"]))
        rows[k]["holm"] = run
    # ESS: 두 행의 상관으로 근사
    e = {k: legs(samp, M.weights_long(base, span=10, band=0.0, hold=1, delay=1,
                                     partial=ROWS[k]["partial"])[keep])[1] for k in ROWS}
    corr = float(np.corrcoef(e["R1"], e["R2"])[0, 1])
    m = len(order)
    ess = m / (1 + (m - 1) * corr)
    res["rows"] = rows
    res["ess"] = dict(corr=corr, ess=ess)
    print("ESS %.3f (corr %.4f)" % (ess, corr))

    # 위양성: 순환 이동 가짜 규칙
    fp = []
    for sh in range(1, 41):
        w = np.roll(M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0), sh)[keep]
        ev = evaluate(samp, w, seed=193500 + sh, reps=400)
        fp.append(bool(ev["f"] > 0 and ev["p"] < .025))
    res["false_positive"] = dict(rate=float(np.mean(fp)), hits=int(np.sum(fp)))

    # 검출: 국채 상시 대 빌 상시 (w=0)
    e1, e2 = legs(samp, np.zeros(int(keep.sum())))
    det = dict(f=sr_ex(e2) - sr_ex(e1), sr_bond=sr_ex(e2), sr_bill=sr_ex(e1))
    out = cboot(e2, e1, seed=193900)
    det["p"] = float((out <= 0.0).mean())
    res["detect"] = det
    print("detect w=0 f %+.4f p %.4f" % (det["f"], det["p"]))

    # 결정성
    w = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)[keep]
    a = evaluate(samp, w, seed=193100)
    b = evaluate(samp, w, seed=193100)
    res["determinism"] = float(max(abs(a["f"] - b["f"]), abs(a["p"] - b["p"])))

    # 강건성
    rob = {}
    for k, spec in ROWS.items():
        w = M.weights_long(base, span=spec["span"], band=0.0, hold=1, delay=1, partial=spec["partial"])[keep]
        r = {}
        for c in (0.0, 0.25, 0.50):
            e = evaluate(samp, w, cost=c, seed=spec["seed"], reps=800)
            r["cost%.2f" % c] = dict(f=e["f"], p=e["p"])
        for blk in (36, 60):
            e = evaluate(samp, w, block=blk, seed=spec["seed"], reps=800)
            r["blk%d" % blk] = dict(f=e["f"], p=e["p"])
        ms = np.array([P.ym(int(x)) for x in samp["month"]])
        for lab, cond in (("ex0809", ~((ms >= "2008-01") & (ms <= "2009-12"))),
                          ("ge1990", ms >= "1990-01"), ("ge2000", ms >= "2000-01")):
            s2 = sub(samp, cond)
            w2 = M.weights_long(dict(base, **{kk: base[kk] for kk in ()}) | {}, span=spec["span"], band=0.0,
                                hold=1, delay=1, partial=spec["partial"])[keep][cond]
            e = evaluate(s2, w2, seed=spec["seed"], reps=800)
            r[lab] = dict(f=e["f"], p=e["p"], n=e["n"])
        rob[k] = r
    res["robust"] = rob
    print(json.dumps({k: {kk: (round(vv["f"], 4) if isinstance(vv, dict) else vv) for kk, vv in v.items()}
                      for k, v in rob.items()}, ensure_ascii=False))

    # 서술: 청산 달의 국채 수익
    w = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)[keep]
    ex_m = (w < 1.0)
    res["exit_months"] = dict(share=float(ex_m.mean()),
                              bond_mean=float(samp["bond"][ex_m].mean()),
                              bond_mean_in=float(samp["bond"][~ex_m].mean()),
                              n=int(ex_m.sum()))
    print("exit months", res["exit_months"])

    with open(os.path.join(HERE, "..", "experiments", "r193", "r193_out.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("saved")


if __name__ == "__main__":
    main()
