"""r194: 이평선10 청산 규칙의 현금 다리를 T-bill 대신 금(LBMA PM)으로.

사전등록 projects/recession/prereg.md ## r194.
e_b = w*(x-rf) - 0.10|dw|                    (빌 다리)
e_g = w*(x-rf) + (1-w)*(r_gold-rf) - 0.10|dw| (금 다리)
f = SR_ex(e_g) - SR_ex(e_b)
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
import bond_leg as B  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 0.10
START = "1968-05"
END = "2026-01"

ROWS = {
    "R1": dict(span=10, partial=1.0, seed=194100),
    "R2": dict(span=10, partial=0.5, seed=194101),
}


def gold_monthly(mode="end"):
    """LBMA PM 금값 일별 -> 월별 대표값(월말 또는 월평균)."""
    by_m = {}
    with open(os.path.join(RAW, "lbma_gold_pm_1d.csv"), encoding="utf-8") as fh:
        head = fh.readline().strip().split(",")
        ic = head.index("close")
        for line in fh:
            c = line.strip().split(",")
            if len(c) <= ic or not c[ic]:
                continue
            try:
                v = float(c[ic])
            except ValueError:
                continue
            by_m.setdefault(P.mk(c[0]), []).append(v)
    if mode == "end":
        return {k: v[-1] for k, v in by_m.items()}, {k: len(v) for k, v in by_m.items()}
    return {k: float(np.mean(v)) for k, v in by_m.items()}, {k: len(v) for k, v in by_m.items()}


def gold_ret(px, months):
    out = np.full(len(months), np.nan)
    for i, m in enumerate(months):
        m = int(m)
        if m in px and (m - 1) in px and px[m - 1] > 0:
            out[i] = 100.0 * np.log(px[m] / px[m - 1])
    return out


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s else 0.0


def legs(ser, w, cost=COST):
    x = ser["x"]
    rf = ser["cash"]
    g = ser["gold"]
    prev = np.concatenate(([w[0]], w[:-1]))
    dw = cost * np.abs(w - prev)
    eb = w * (x - rf) - dw
    eg = w * (x - rf) + (1.0 - w) * (g - rf) - dw
    return eb, eg


def cboot(er, eb, block=BLOCK, reps=REPS, seed=0):
    n = len(er)
    nb = n // block
    if nb < 2:
        nb = max(1, n)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        st = rng.integers(0, n, nb)
        idx = (st[:, None] + np.arange(block)[None, :]) % n
        idx = idx.ravel()
        out[j] = sr_ex(er[idx]) - sr_ex(eb[idx])
    return out


def evaluate(ser, w, cost=COST, block=BLOCK, seed=0, reps=REPS):
    eb, eg = legs(ser, w, cost=cost)
    f = sr_ex(eg) - sr_ex(eb)
    out = cboot(eg, eb, block=block, reps=reps, seed=seed)
    se = float(out.std(ddof=1))
    h = len(eg) // 2
    return dict(n=int(len(eg)), f=f, p=float((out <= 0.0).mean()), se=se, mde80=Z80 * se,
                sr_ex_gold=sr_ex(eg), sr_ex_bill=sr_ex(eb),
                half1=sr_ex(eg[:h]) - sr_ex(eb[:h]), half2=sr_ex(eg[h:]) - sr_ex(eb[h:]),
                cagr_gold=P.cagr(eg + ser["cash"]), cagr_bill=P.cagr(eb + ser["cash"]),
                mdd_gold=P.mdd(eg + ser["cash"]), mdd_bill=P.mdd(eb + ser["cash"]),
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


def build(mode="end"):
    ser = P.us()
    px, cnt = gold_monthly(mode)
    months = ser["month"]
    gr = gold_ret(px, months)
    ymo = np.array([P.ym(int(m)) for m in months])
    keep = (~np.isnan(gr)) & (ymo >= START) & (ymo <= END)
    base = dict(month=months, price=ser["price"], x=ser["x"], cash=ser["cash"], gold=gr)
    return base, keep


def repro_bond(base):
    """r193 R1/R2 재현: 국채 다리 f (1962-01~2026-09)."""
    yy = B.dgs10_monthly()
    months = base["month"]
    bond = np.array([B.bond_ret(yy.get(int(m)), yy.get(int(m) + 1))
                     if (int(m) in yy and int(m) + 1 in yy) else np.nan for m in months])
    keep = np.array([(int(m) in yy and int(m) + 1 in yy and P.ym(int(m)) >= "1962-01")
                     for m in months])
    bs = dict(base, bond=bond)
    s = sub(bs, keep)
    out = {}
    for k, sp in ROWS.items():
        w = M.weights_long(base, span=sp["span"], band=0.0, hold=1, delay=1,
                           partial=sp["partial"])[keep]
        eb, ey = B.legs(s, w)
        out[k] = B.sr_ex(ey) - B.sr_ex(eb)
    return out


def main():
    base, keep = build("end")
    samp = sub(base, keep)
    print("sample %s~%s n=%d" % (P.ym(int(samp["month"][0])), P.ym(int(samp["month"][-1])), keep.sum()))

    rep = repro_bond(base)
    print("repro r193 %+.4f / %+.4f" % (rep["R1"], rep["R2"]))
    if abs(rep["R1"] - 0.0424) > 5e-5 or abs(rep["R2"] - 0.0273) > 5e-5:
        print("REPRO FAIL — stop")

    # 항등식
    ident = {}
    gsub = dict(samp, gold=samp["cash"].copy())
    w1 = M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0)[keep]
    e1, e2 = legs(gsub, w1)
    ident["gold_eq_rf"] = float(abs(sr_ex(e2) - sr_ex(e1)))
    e1, e2 = legs(samp, np.ones(int(keep.sum())))
    ident["w_eq_1"] = float(abs(sr_ex(e2) - sr_ex(e1)))
    print("identity", ident)

    res = {"meta": dict(n=int(keep.sum()), start=P.ym(int(samp["month"][0])),
                        end=P.ym(int(samp["month"][-1])), cost=COST, block=BLOCK, reps=REPS,
                        delta_star=DELTA, start_lock=START, end_lock=END,
                        gold_mean=float(np.nanmean(samp["gold"])),
                        rf_mean=float(np.mean(samp["cash"]))),
           "repro": rep, "identity": ident}

    rows = {}
    for k, sp in ROWS.items():
        w = M.weights_long(base, span=sp["span"], band=0.0, hold=1, delay=1,
                           partial=sp["partial"])[keep]
        ev = evaluate(samp, w, seed=sp["seed"])
        v, cond = verdict(ev)
        ev["verdict"], ev["cond"] = v, cond
        rows[k] = ev
        print("%s f %+.4f p %.4f halves %+.4f/%+.4f SRex %+.4f/%+.4f MDE %.4f "
              "cagr %.2f/%.2f mdd %.2f/%.2f expo %.3f -> %s"
              % (k, ev["f"], ev["p"], ev["half1"], ev["half2"], ev["sr_ex_gold"],
                 ev["sr_ex_bill"], ev["mde80"], ev["cagr_gold"], ev["cagr_bill"],
                 ev["mdd_gold"], ev["mdd_bill"], ev["expo"], v))
    order = sorted(rows, key=lambda k: rows[k]["p"])
    run = 0.0
    for i, k in enumerate(order):
        run = min(1.0, max(run, (len(order) - i) * rows[k]["p"]))
        rows[k]["holm"] = run

    # ESS
    e = {}
    for k in ROWS:
        w = M.weights_long(base, span=10, band=0.0, hold=1, delay=1,
                           partial=ROWS[k]["partial"])[keep]
        e[k] = legs(samp, w)[1]
    corr = float(np.corrcoef(e["R1"], e["R2"])[0, 1])
    m = len(order)
    ess = m / (1 + (m - 1) * corr) if corr > -1 else float(m)
    res["rows"] = rows
    res["ess"] = dict(corr=corr, ess=ess)
    print("ESS %.3f (corr %.4f)" % (ess, corr))

    # 위양성
    fp = []
    for sh in range(1, 41):
        w = np.roll(M.weights_long(base, span=10, band=0.0, hold=1, delay=1, partial=1.0), sh)[keep]
        ev = evaluate(samp, w, seed=194500 + sh, reps=400)
        fp.append(bool(ev["f"] > 0 and ev["p"] < .025))
    res["false_positive"] = dict(rate=float(np.mean(fp)), hits=int(np.sum(fp)))
    print("false positive", res["false_positive"])

    # 검출: 금 상시 대 빌 상시 (w=0)
    z = np.zeros(int(keep.sum()))
    eb, eg = legs(samp, z)
    out = cboot(eg, eb, seed=194900)
    det = dict(f=sr_ex(eg) - sr_ex(eb), sr_gold=sr_ex(eg), sr_bill=sr_ex(eb),
               p=float((out <= 0.0).mean()))
    res["detect"] = det
    print("detect w=0 f %+.4f p %.4f (gold ex SR %.4f)" % (det["f"], det["p"], det["sr_gold"]))

    # 결정성
    a = evaluate(samp, w1, seed=194100)
    b = evaluate(samp, w1, seed=194100)
    res["determinism"] = float(max(abs(a["f"] - b["f"]), abs(a["p"] - b["p"])))

    # 강건성
    rob = {}
    ms = np.array([P.ym(int(x)) for x in samp["month"]])
    for k, sp in ROWS.items():
        w = M.weights_long(base, span=sp["span"], band=0.0, hold=1, delay=1,
                           partial=sp["partial"])[keep]
        r = {}
        for c in (0.0, 0.25, 0.50):
            ev = evaluate(samp, w, cost=c, seed=sp["seed"], reps=800)
            r["cost%.2f" % c] = dict(f=ev["f"], p=ev["p"])
        for blk in (36, 60):
            ev = evaluate(samp, w, block=blk, seed=sp["seed"], reps=800)
            r["blk%d" % blk] = dict(f=ev["f"], p=ev["p"])
        for lab, cond in (("gt1971", ms >= "1971-09"), ("ge1980", ms >= "1980-01"),
                          ("ex0809", ~((ms >= "2008-01") & (ms <= "2009-12"))),
                          ("ge2000", ms >= "2000-01")):
            ev = evaluate(sub(samp, cond), w[cond], seed=sp["seed"], reps=800)
            r[lab] = dict(f=ev["f"], p=ev["p"], n=ev["n"])
        rob[k] = r
    res["robust"] = rob
    print(json.dumps({k: {kk: (round(vv["f"], 4) if isinstance(vv, dict) else vv)
                          for kk, vv in v.items()} for k, v in rob.items()}, ensure_ascii=False))

    # 월평균 금 관측 판
    base2, keep2 = build("mean")
    samp2 = sub(base2, keep2)
    meanv = {}
    for k, sp in ROWS.items():
        w = M.weights_long(base2, span=sp["span"], band=0.0, hold=1, delay=1,
                           partial=sp["partial"])[keep2]
        ev = evaluate(samp2, w, seed=sp["seed"], reps=800)
        meanv[k] = dict(f=ev["f"], p=ev["p"], n=ev["n"])
    res["gold_mean_month"] = meanv
    print("month-mean gold", json.dumps(meanv, ensure_ascii=False))

    # 10년 단위
    dec = {}
    for k, sp in ROWS.items():
        w = M.weights_long(base, span=sp["span"], band=0.0, hold=1, delay=1,
                           partial=sp["partial"])[keep]
        d = {}
        for d0 in range(1960, 2030, 10):
            cond = (ms >= "%d-01" % d0) & (ms < "%d-01" % (d0 + 10))
            if cond.sum() < 30:
                continue
            ev = evaluate(sub(samp, cond), w[cond], seed=sp["seed"], reps=400)
            d["%ds" % d0] = dict(f=ev["f"], p=ev["p"], n=ev["n"])
        dec[k] = d
    res["decade"] = dec
    print("decade", json.dumps({k: {kk: round(vv["f"], 3) for kk, vv in v.items()}
                                for k, v in dec.items()}, ensure_ascii=False))

    # 청산 달 서술
    ex_m = (w1 < 1.0)
    gex = samp["gold"] - samp["cash"]
    res["exit_months"] = dict(share=float(ex_m.mean()), n=int(ex_m.sum()),
                              gold_ex_mean=float(gex[ex_m].mean()),
                              gold_ex_mean_in=float(gex[~ex_m].mean()),
                              gold_ex_diff=float(gex[ex_m].mean() - gex[~ex_m].mean()),
                              gold_raw_exit=float(samp["gold"][ex_m].mean()),
                              gold_raw_in=float(samp["gold"][~ex_m].mean()))
    print("exit months", json.dumps(res["exit_months"], ensure_ascii=False))

    out_dir = os.path.join(HERE, "..", "experiments", "r194")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "r194_out.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("saved")


if __name__ == "__main__":
    main()
