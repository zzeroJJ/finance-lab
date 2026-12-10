"""r188: 현금에 미국 T-bill 이자를 붙인 11개국 패널을 초과수익 샤프로 다시 판정한다.

사전등록 projects/recession/prereg.md ## r188.
패널 계좌(초과수익, %p/월): e_t = wbar_t*(x_t - rf_t) - 0.10*|dwbar|
B0:                        e_b,t = x_t - rf_t
주 통계량: f = SR_ex(패널 규칙) - SR_ex(패널 B0),  SR_ex(a)=sqrt(12)*mean(a)/sd(a)
판정: A f>0, B p_boot<.05/3, C 반쪽 둘 다>0, D MDE80<=0.10 (Holm m=3)
"""
import csv
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
sys.path.insert(0, HERE)
import world as W  # noqa: E402
import decade as D  # noqa: E402
from cash_leg import acct, cagr, match_g, mdd  # noqa: E402
import cash_leg as CL  # noqa: E402

RAW = W.RAW
COST = 0.10            # 편도 10bp, %p/노출 단위
BLOCK = 120
REPS = 2000
SEED = 188000
Z80 = 2.8016
START = W.mk("1954-01-01")
END = W.mk("2026-09-01")     # 배타. 마지막 창 달 2026-08
OUT = os.path.join(ROOT, "log", "recession-bot", "panel_ex_r188.json")

ROWS = {
    "R1_ma10": dict(span=10, partial=1.0, seed=188000),
    "R2_ma6": dict(span=6, partial=1.0, seed=188010),
    "R3_ma10_p50": dict(span=10, partial=0.5, seed=188020),
}
REF = dict(span=10, partial=1.0)


def load_rf():
    return CL.load_rf_monthly()


def country_sers():
    out = {}
    for c in W.MONTHLY:
        px = W.px_monthly(os.path.join(W.BUNDLE, c + ".csv"))
        out[c] = W.with_returns(W.series(px))
    return out


def panel_weights_of(sers, span, partial):
    """국가별 노출(0/1 또는 부분)을 월별 평균한 연속 비중."""
    pairs = []
    for c in W.MONTHLY:
        s = sers[c]
        f = D.signal(s["price"], span)
        w = D.weights(f, mode="MA")
        if partial != 1.0:
            w = 1.0 - partial * (1.0 - w)
        pairs.append((s["month"], w))
    return W.panel_weights(pairs)


def align(ps, mw, rf, lo=START, hi=END):
    wlook = {int(k): float(v) for k, v in zip(*mw)}
    keep = [i for i, mm in enumerate(ps["month"])
            if lo <= int(mm) < hi and int(mm) in wlook and int(mm) in rf]
    month = np.array([int(ps["month"][i]) for i in keep])
    return {"month": month,
            "x": np.array([ps["x"][i] for i in keep]),
            "w": np.array([wlook[m] for m in month]),
            "rf": np.array([rf[m] for m in month])}


def sr_ex(e):
    s = e.std(ddof=1)
    return float(np.sqrt(12.0) * e.mean() / s) if s > 0 else 0.0


def sr_raw(r):
    s = r.std(ddof=1)
    return float(np.sqrt(12.0) * r.mean() / s) if s > 0 else 0.0


def ex_rule(A, w, cost=COST):
    prev = np.concatenate(([w[0]], w[:-1]))
    return w * (A["x"] - A["rf"]) - cost * np.abs(w - prev)


def ex_b0(A):
    return A["x"] - A["rf"]


def boot(er, eb, block=BLOCK, reps=REPS, seed=SEED):
    n = len(er)
    nb = n // block
    rt = er[: nb * block].reshape(nb, block)
    bt = eb[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = sr_ex(rt[pick].ravel()) - sr_ex(bt[pick].ravel())
    return out


def evaluate(A, w, cost=COST, seed=SEED, block=BLOCK, reps=REPS):
    er = ex_rule(A, w, cost)
    eb = ex_b0(A)
    f = sr_ex(er) - sr_ex(eb)
    bs = boot(er, eb, block=block, reps=reps, seed=seed)
    se = float(bs.std(ddof=1))
    h = len(er) // 2
    prev = np.concatenate(([w[0]], w[:-1]))
    return dict(
        n=int(len(er)), start=W.ym(int(A["month"][0])), end=W.ym(int(A["month"][-1])),
        f=float(f), p=float((bs <= 0.0).mean()), se=se, mde80=float(Z80 * se),
        sr_ex=sr_ex(er), sr_ex_b0=sr_ex(eb),
        half1=float(sr_ex(er[:h]) - sr_ex(eb[:h])),
        half2=float(sr_ex(er[h:]) - sr_ex(eb[h:])),
        expo=float(w.mean()), turnover=float(np.mean(np.abs(w - prev))),
        cagr=cagr(er), cagr_b0=cagr(eb), mdd=mdd(er), mdd_b0=mdd(eb),
        q025=float(np.quantile(bs, .025)), q975=float(np.quantile(bs, .975)),
        rf_mean=float(A["rf"].mean()),
    )


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .05 / 3.0
    C = ev["half1"] > 0 and ev["half2"] > 0
    Dd = ev["mde80"] <= 0.10
    if A and B and C and Dd:
        v = "정보 있음"
    elif A and B and C:
        v = "정보 있음(판별 불가)"
    elif A:
        v = "미확정"
    else:
        v = "정보 없음"
    return v, dict(A=bool(A), B=bool(B), C=bool(C), D=bool(Dd))


def holm(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i])
    adj = [0.0] * m
    run = 0.0
    for rank, i in enumerate(order):
        run = min(1.0, max(run, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def main():
    rf = load_rf()
    sers = country_sers()
    ps = W.panel_series([sers[c] for c in W.MONTHLY])
    res = {"meta": dict(n_month=len(ps["month"]), cost=COST, block=BLOCK, reps=REPS,
                        seed=SEED, delta_star=0.10, n_trials=len(ROWS))}

    wref = None
    panels = {}
    for k, spec in ROWS.items():
        mw = panel_weights_of(sers, spec["span"], spec["partial"])
        A = align(ps, mw, rf)
        panels[k] = A
        if k == "R1_ma10":
            wref = A["w"]
    A = panels["R1_ma10"]
    print("panel %s~%s n=%d  rf mean %.4f  expo R1 %.3f"
          % (W.ym(int(A["month"][0])), W.ym(int(A["month"][-1])), len(A["x"]),
             A["rf"].mean(), A["w"].mean()))

    # 0) 재현: r172 의 계좌 샤프 f -0.2407, SR 1.1308, c** g 0.342 SR 1.3715
    r_rule = acct(A, A["w"], A["rf"])
    g, r_c = match_g(A, r_rule, A["rf"])
    f_acc = sr_raw(r_rule) - sr_raw(r_c)
    repro = dict(r172_f=f_acc, r172_sr=sr_raw(r_rule), r172_sr_c=sr_raw(r_c), g=g,
                 r172_ref=dict(f=-0.2407, sr=1.1308, sr_c=1.3715, g=0.342))
    repro["ok"] = (round(f_acc, 4) == -0.2407 and round(sr_raw(r_rule), 4) == 1.1308
                   and round(sr_raw(r_c), 4) == 1.3715 and round(g, 3) == 0.342)
    print("repro r172: f %+.4f SR %.4f c** %.4f g %.3f -> %s"
          % (f_acc, sr_raw(r_rule), sr_raw(r_c), g, "OK" if repro["ok"] else "FAIL"))
    res["repro"] = repro

    # 항등식: 상수 배율의 SR_ex 불변
    ident = float(abs(sr_ex(0.375 * (A["x"] - A["rf"])) - sr_ex(ex_b0(A))))
    print("identity |SR_ex(g r) - SR_ex(r)| = %.2e" % ident)
    res["identity"] = ident

    # 1) 주 판정 3행
    out = {}
    for k, spec in ROWS.items():
        ev = evaluate(panels[k], panels[k]["w"], seed=spec["seed"])
        out[k] = ev
    adj = holm([out[k]["p"] for k in ROWS])
    for (k, spec), a in zip(ROWS.items(), adj):
        out[k]["holm"] = float(a)
        out[k]["verdict"], out[k]["cond"] = verdict(out[k])
        print("%s span%d partial%.2f f %+.4f p %.4f holm %.4f halves %+.4f/%+.4f "
              "SR_ex %.4f B0 %.4f MDE80 %.4f expo %.3f turn %.4f mdd %.2f cagr %.2f -> %s"
              % (k, spec["span"], spec["partial"], out[k]["f"], out[k]["p"], a,
                 out[k]["half1"], out[k]["half2"], out[k]["sr_ex"], out[k]["sr_ex_b0"],
                 out[k]["mde80"], out[k]["expo"], out[k]["turnover"], out[k]["mdd"],
                 out[k]["cagr"], out[k]["verdict"]))
    res["rows"] = out

    # ESS (노출 강도만 다른 세 계열의 상관)
    ers = {k: ex_rule(panels[k], panels[k]["w"]) for k in ROWS}
    keys = list(ROWS)
    cs = [float(np.corrcoef(ers[keys[i]], ers[keys[j]])[0, 1])
          for i in range(len(keys)) for j in range(i + 1, len(keys))]
    rbar = float(np.mean(cs))
    m = len(cs)
    ess = max(1.0, min(m, m / (1.0 + (m - 1.0) * max(0.0, rbar))))
    print("corr %s  ESS %.3f" % (["%.4f" % c for c in cs], ess))
    res["ess"] = dict(corr=cs, ess=float(ess))

    # 2) 강건성 (판정 밖)
    rob = {}
    for k, spec in ROWS.items():
        A_ = panels[k]
        w = A_["w"]
        r = {}
        for blk in (36, 60):
            e = evaluate(A_, w, block=blk, seed=SEED)
            r["blk%d" % blk] = dict(f=e["f"], p=e["p"], mde80=e["mde80"])
        for c in (0.0, 0.25, 0.50):
            e = evaluate(A_, w, cost=c, seed=SEED)
            r["cost%.2f" % c] = dict(f=e["f"], p=e["p"], sr_ex=e["sr_ex"])
        for lab, lvl in (("rf0", 0.0), ("rf2", 2.0 / 12.0), ("rf4", 4.0 / 12.0)):
            A2 = dict(A_, rf=np.full(len(w), lvl))
            e = evaluate(A2, w, seed=SEED)
            r[lab] = dict(f=e["f"], p=e["p"], sr_ex=e["sr_ex"])
        # 부분표본
        mon = A_["month"]
        toks = np.array([W.ym(int(mm)) for mm in mon])
        for lab, lo, hi in (("pre1989", "1954-01", "1989-01"),
                            ("post1989", "1989-01", "9999-01")):
            keep = np.array([(t >= lo and t < hi) for t in toks])
            A2 = {kk: A_[kk][keep] for kk in ("month", "x", "w", "rf")}
            e = evaluate(A2, A2["w"], seed=SEED)
            r[lab] = dict(f=e["f"], p=e["p"], n=e["n"], start=e["start"], end=e["end"])
        r["half"] = dict(half1=out[k]["half1"], half2=out[k]["half2"])
        rob[k] = r
    # 국가별
    per = {}
    for k, spec in ROWS.items():
        vals = []
        for c in W.MONTHLY:
            s = sers[c]
            f = D.signal(s["price"], spec["span"])
            w = D.weights(f, mode="MA")
            if spec["partial"] != 1.0:
                w = 1.0 - spec["partial"] * (1.0 - w)
            wl = {int(a): float(b) for a, b in zip(s["month"], w)}
            keep = [i for i, mm in enumerate(s["month"])
                    if START <= int(mm) < END and int(mm) in wl and int(mm) in rf]
            if len(keep) < 300:
                continue
            month = np.array([int(s["month"][i]) for i in keep])
            A2 = dict(month=month, x=np.array([s["x"][i] for i in keep]),
                      w=np.array([wl[m2] for m2 in month]),
                      rf=np.array([rf[m2] for m2 in month]))
            e = evaluate(A2, A2["w"], seed=SEED, reps=300)
            vals.append((c, e["f"], e["n"]))
        per[k] = vals
        pos = sum(1 for _, f_, _ in vals if f_ > 0)
        print("%s per-country positive %d/%d" % (k, pos, len(vals)))
        rob[k]["country"] = dict(positive=pos, n=len(vals),
                                 vals=[dict(c=v[0], f=float(v[1]), n=int(v[2])) for v in vals])
    res["rob"] = rob

    # 3) 자기검정: 위양성(순환 이동 40개) + 오라클 + 결정성
    A_ = panels["R1_ma10"]
    w0 = A_["w"]
    n = len(w0)
    fp = []
    for j in range(40):
        sh = np.roll(w0, 37 * (j + 1))
        e = evaluate(A_, sh, seed=188000 + j, reps=300)
        v, cond = verdict(e)
        fp.append(dict(j=j, f=float(e["f"]), p=float(e["p"]), ab=bool(cond["A"] and cond["B"])))
    fp_rate = float(np.mean([x["ab"] for x in fp]))
    print("false positive A&B rate %.3f (%d/40)  shift f mean %+.4f"
          % (fp_rate, sum(x["ab"] for x in fp), np.mean([x["f"] for x in fp])))
    # 오라클: 완전 예지 동시 노출
    orc_w = np.where(A_["x"] > A_["rf"], 1.0, 0.0)
    orc = evaluate(A_, orc_w, seed=188099)
    print("oracle f %+.4f p %.4f" % (orc["f"], orc["p"]))
    # 결정성
    det = evaluate(A_, w0, seed=SEED)
    det_diff = float(abs(det["f"] - out["R1_ma10"]["f"]) + abs(det["p"] - out["R1_ma10"]["p"]))
    print("determinism diff %.1e" % det_diff)
    res["selftest"] = dict(fp_rate=fp_rate, fp=fp, oracle=dict(f=orc["f"], p=orc["p"], mde80=orc["mde80"]),
                           det_diff=det_diff)

    # 4) 10년 단위
    dec = {}
    for k in ROWS:
        A_ = panels[k]
        w = A_["w"]
        er, eb = ex_rule(A_, w), ex_b0(A_)
        yrs = np.array([int(W.ym(int(mm))[:4]) for mm in A_["month"]])
        tab = []
        for d0 in range(1950, 2030, 10):
            keep = (yrs >= d0) & (yrs < d0 + 10)
            if keep.sum() < 60:
                continue
            tab.append(dict(dec=d0, f=float(sr_ex(er[keep]) - sr_ex(eb[keep])), n=int(keep.sum())))
        dec[k] = tab
    res["decade"] = dec

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1, default=float)
    print("saved", OUT)


if __name__ == "__main__":
    main()
