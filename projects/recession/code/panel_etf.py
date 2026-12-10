"""r190: 배당 조정 16개국 ETF 패널에서 이평선 청산 규칙이 초과수익 샤프로 상시를 이기는가.

사전등록 projects/recession/prereg.md ## r190.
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
import cash_leg as CL  # noqa: E402
import panel_ex as PE  # noqa: E402

ETFDIR = os.path.join(W.RAW, "country_etf_20261210")
COST = 0.10
BLOCK = 120
REPS = 2000
SEED = 190000
Z80 = 2.8016
START = W.mk("1997-01-01")
END = W.mk("2026-11-01")      # 배타. 마지막 창 달 2026-10
OUT = os.path.join(ROOT, "log", "recession-bot", "panel_etf_r190.json")

MONTHLY16 = ["EWA", "EWC", "EWD", "EWG", "EWH", "EWI", "EWJ", "EWL",
             "EWM", "EWN", "EWO", "EWP", "EWQ", "EWS", "EWU", "EWW"]
EXTRA3 = ["EWT", "EWY", "EWZ"]

ROWS = {
    "R1_ma10": dict(span=10, partial=1.0, seed=190000),
    "R2_ma6": dict(span=6, partial=1.0, seed=190010),
    "R3_ma10_p50": dict(span=10, partial=0.5, seed=190020),
}


def load_rf():
    return CL.load_rf_monthly()


def etf_series(tickers, lo=W.mk("1996-03-01"), hi=W.mk("2026-11-01")):
    out = {}
    for c in tickers:
        px = W.px_monthly(os.path.join(ETFDIR, c + ".csv"))
        px = {m: v for m, v in px.items() if lo <= m < hi}
        out[c] = W.with_returns(W.series(px))
    return out


def panel_w(sers, span, partial):
    pairs = []
    for c in sers:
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
    acc = A["rf"] + w * (A["x"] - A["rf"]) - cost * np.abs(w - prev)
    return dict(
        n=int(len(er)), start=W.ym(int(A["month"][0])), end=W.ym(int(A["month"][-1])),
        f=float(f), p=float((bs <= 0.0).mean()), se=se, mde80=float(Z80 * se),
        sr_ex=sr_ex(er), sr_ex_b0=sr_ex(eb),
        half1=float(sr_ex(er[:h]) - sr_ex(eb[:h])),
        half2=float(sr_ex(er[h:]) - sr_ex(eb[h:])),
        expo=float(w.mean()), turnover=float(np.mean(np.abs(w - prev))),
        cagr=CL.cagr(acc), cagr_b0=CL.cagr(eb), mdd=CL.mdd(acc), mdd_b0=CL.mdd(eb),
        sr_acc=sr_raw(acc), sr_acc_b0=sr_raw(eb),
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
    sers = etf_series(MONTHLY16)
    ps = W.panel_series([sers[c] for c in MONTHLY16])
    print("panel months %s~%s (%d)" % (W.ym(int(ps["month"][0])), W.ym(int(ps["month"][-1])),
                                       len(ps["month"])))
    res = {"meta": dict(n_month=len(ps["month"]), cost=COST, block=BLOCK, reps=REPS,
                        seed=SEED, delta_star=0.10, n_trials=len(ROWS),
                        universe=MONTHLY16, data="country_etf_20261210",
                        start="1997-01", end="2026-10")}

    panels = {}
    for k, spec in ROWS.items():
        mw = panel_w(sers, spec["span"], spec["partial"])
        panels[k] = align(ps, mw, rf)
    A = panels["R1_ma10"]
    print("n=%d  %s~%s  rf mean %.4f%%/mo  expo R1 %.3f"
          % (len(A["x"]), W.ym(int(A["month"][0])), W.ym(int(A["month"][-1])),
             A["rf"].mean(), A["w"].mean()))

    # 0) 재현: r188 R1 +0.2421, R3 +0.1140 (11개국 지수 패널, 872개월)
    iser = PE.country_sers()
    ips = W.panel_series([iser[c] for c in W.MONTHLY])
    repro = {}
    for k, ref in (("R1_ma10", 0.2421), ("R3_ma10_p50", 0.1140)):
        spec = ROWS[k]
        mw = PE.panel_weights_of(iser, spec["span"], spec["partial"])
        Ai = PE.align(ips, mw, rf)
        ev = PE.evaluate(Ai, Ai["w"], seed=spec["seed"])
        repro[k] = dict(f=ev["f"], p=ev["p"], n=ev["n"], ref=ref,
                        ok=round(ev["f"], 4) == ref)
    repro["ok"] = all(repro[k]["ok"] for k, _ in (("R1_ma10", 0), ("R3_ma10_p50", 0)))
    print("repro r188: R1 %+.4f (ref +0.2421) R3 %+.4f (ref +0.1140) -> %s"
          % (repro["R1_ma10"]["f"], repro["R3_ma10_p50"]["f"], "OK" if repro["ok"] else "FAIL"))
    res["repro"] = repro
    if not repro["ok"]:
        res["stopped"] = "repro fail"
        json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
        return

    # 항등식: 상수 배율의 SR_ex 불변
    ident = float(abs(sr_ex(0.5 * ex_b0(A)) - sr_ex(ex_b0(A))))
    print("identity = %.2e" % ident)
    res["identity"] = ident

    # 1) 주 판정 3행
    out = {}
    for k, spec in ROWS.items():
        ev = evaluate(panels[k], panels[k]["w"], seed=spec["seed"])
        v, cond = verdict(ev)
        ev["verdict"] = v
        ev["cond"] = cond
        out[k] = ev
        print("%s f %+.4f p %.4f SE %.4f MDE %.4f halves %+.4f/%+.4f SR %.4f vs %.4f expo %.3f -> %s %s"
              % (k, ev["f"], ev["p"], ev["se"], ev["mde80"], ev["half1"], ev["half2"],
                 ev["sr_ex"], ev["sr_ex_b0"], ev["expo"], v, cond))
    adj = holm([out[k]["p"] for k in ROWS])
    for (k, _), a in zip(ROWS.items(), adj):
        out[k]["holm"] = float(a)
    print("holm:", {k: round(out[k]["holm"], 4) for k in ROWS})
    res["rows"] = out

    # ESS: 세 초과수익 계열의 평균 상관
    E = np.array([ex_rule(panels[k], panels[k]["w"]) for k in ROWS])
    Cm = np.corrcoef(E)
    mc = float((Cm.sum() - len(ROWS)) / (len(ROWS) * (len(ROWS) - 1)))
    ess = len(ROWS) / (1.0 + (len(ROWS) - 1) * mc)
    print("mean corr %.4f ESS %.3f" % (mc, ess))
    res["ess"] = dict(mean_corr=mc, ess=ess, dsr_used=bool(ess >= 2.0))

    # 2) 위양성: wbar 원형 이동 40개 x 부트 300
    fp = {}
    for k in ROWS:
        w = panels[k]["w"]
        vals = []
        for j in range(40):
            ws = np.roll(w, j + 1)
            A_ = dict(panels[k])
            er = ex_rule(A_, ws)
            eb = ex_b0(A_)
            bs = boot(er, eb, reps=300, seed=SEED + j)
            f = sr_ex(er) - sr_ex(eb)
            vals.append((f > 0) and ((bs <= 0).mean() < .05 / 3.0))
        fp[k] = float(np.mean(vals))
    print("false positive:", fp)
    res["false_positive"] = fp

    # 3) 검출: 완전 예지 오라클
    orc = {}
    for k in ROWS:
        A_ = dict(panels[k])
        wo = (A_["x"] > A_["rf"]).astype(float)
        ev = evaluate(A_, wo, seed=190099)
        orc[k] = dict(f=ev["f"], p=ev["p"])
    print("oracle:", {k: (round(v["f"], 4), round(v["p"], 4)) for k, v in orc.items()})
    res["oracle"] = orc

    # 4) 결정성
    det = {}
    for k in ROWS:
        e1 = evaluate(panels[k], panels[k]["w"], seed=SEED)
        e2 = evaluate(panels[k], panels[k]["w"], seed=SEED)
        det[k] = float(abs(e1["f"] - e2["f"]) + abs(e1["p"] - e2["p"]))
    print("determinism:", det)
    res["determinism"] = det

    # 5) 강건성 (판정 밖)
    rob = {}
    for k, spec in ROWS.items():
        A_ = panels[k]
        w = A_["w"]
        row = {}
        for c in (0.0, 0.25, 0.50):
            ev = evaluate(A_, w, cost=c, seed=spec["seed"])
            row["cost_%.2f" % c] = dict(f=ev["f"], p=ev["p"])
        for b in (36, 60):
            ev = evaluate(A_, w, block=b, seed=spec["seed"] + 7)
            row["block_%d" % b] = dict(f=ev["f"], p=ev["p"])
        for r in (0.0, 2.0, 4.0):
            A2 = dict(A_)
            A2["rf"] = np.full(len(A_["rf"]), r / 12.0)
            ev = evaluate(A2, w, seed=spec["seed"])
            row["rf_%.0f" % r] = dict(f=ev["f"], p=ev["p"])
        # 국가별 f_c
        fc = {}
        for c in MONTHLY16:
            s = sers[c]
            f = D.signal(s["price"], spec["span"])
            wc = D.weights(f, mode="MA")
            if spec["partial"] != 1.0:
                wc = 1.0 - spec["partial"] * (1.0 - wc)
            look = {int(mm): float(vv) for mm, vv in zip(s["month"], wc)}
            keep = [i for i, mm in enumerate(s["month"])
                    if START <= int(mm) < END and int(mm) in look and int(mm) in rf]
            if len(keep) < 120:
                continue
            mm = np.array([int(s["month"][i]) for i in keep])
            Ac = {"month": mm,
                  "x": np.array([s["x"][i] for i in keep]),
                  "w": np.array([look[m] for m in mm]),
                  "rf": np.array([rf[m] for m in mm])}
            fc[c] = float(sr_ex(ex_rule(Ac, Ac["w"])) - sr_ex(ex_b0(Ac)))
        row["country_f"] = fc
        row["country_pos"] = int(sum(v > 0 for v in fc.values()))
        row["country_n"] = len(fc)
        # 10년 단위
        yrs = np.array([int(W.ym(int(mm))[:4]) for mm in A_["month"]])
        er, eb = ex_rule(A_, w), ex_b0(A_)
        dec = []
        for d0 in range(1990, 2030, 10):
            keep = (yrs >= d0) & (yrs < d0 + 10)
            if keep.sum() < 60:
                continue
            dec.append(dict(dec=d0, f=float(sr_ex(er[keep]) - sr_ex(eb[keep])), n=int(keep.sum())))
        row["decade"] = dec
        # 부분표본
        sub = {}
        for lab, lo in (("2000-07", "2000-07-01"), ("2010-01", "2010-01-01")):
            keep = A_["month"] >= W.mk(lo)
            sub[lab] = dict(f=float(sr_ex(er[keep]) - sr_ex(eb[keep])), n=int(keep.sum()))
        keep = ~np.isin(yrs, [2008, 2009])
        sub["ex2008_09"] = dict(f=float(sr_ex(er[keep]) - sr_ex(eb[keep])), n=int(keep.sum()))
        row["subsample"] = sub
        rob[k] = row
    res["robust"] = rob

    # 6) 19종 판본 (판정 밖)
    sers19 = etf_series(MONTHLY16 + EXTRA3)
    ps19 = W.panel_series([sers19[c] for c in MONTHLY16 + EXTRA3])
    v19 = {}
    for k, spec in ROWS.items():
        mw = panel_w(sers19, spec["span"], spec["partial"])
        A19 = align(ps19, mw, rf, lo=W.mk("2000-07-01"), hi=END)
        ev = evaluate(A19, A19["w"], seed=spec["seed"])
        v19[k] = dict(f=ev["f"], p=ev["p"], n=ev["n"], mde80=ev["mde80"],
                      half1=ev["half1"], half2=ev["half2"])
    print("19-country:", {k: (round(v["f"], 4), v["n"]) for k, v in v19.items()})
    res["universe19"] = v19

    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=float)
    print("saved", OUT)


if __name__ == "__main__":
    main()
