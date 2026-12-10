"""r191: 배당 조정 16개국 ETF 패널에서 이평선 청산 규칙은 같은 낙폭의 상시 노출 c** 보다 복리를 더 남기는가.

사전등록 projects/recession/prereg.md ## r191.
규칙 계좌(총수익, %p/월): r_t = rf_t + wbar_t*(x_t - rf_t) - 0.10*|dwbar|
상시 c 계좌:              r_c,t = rf_t + c*(x_t - rf_t),  c 격자 0.00~1.00 (0.01)
c** = argmin_c |MDD(c) - MDD(규칙)|, 동률이면 큰 c
주 통계량: f = CAGR(규칙) - CAGR(c**)  [%p/년]
판정: A f>0, B p_boot<.01667, C 반쪽 둘 다>0, D MDE80<=1.00 (Holm m=3)
"""
import json
import math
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
import panel_etf as PEt  # noqa: E402

COST = 0.10
BLOCK = 120
REPS = 2000
Z80 = 2.8016
DELTA = 1.00           # %p/년
GRID = np.round(np.arange(0.0, 1.00001, 0.01), 2)
OUT = os.path.join(ROOT, "log", "recession-bot", "dd_frontier_r191.json")
MONTHLY16 = PEt.MONTHLY16
EXTRA3 = PEt.EXTRA3
ROWS = {
    "R1_ma10": dict(span=10, partial=1.0, seed=191000),
    "R2_ma6": dict(span=6, partial=1.0, seed=191010),
    "R3_ma10_p50": dict(span=10, partial=0.5, seed=191020),
}


def acc_rule(A, w=None, cost=COST):
    w = A["w"] if w is None else w
    prev = np.concatenate(([w[0]], w[:-1]))
    return A["rf"] + w * (A["x"] - A["rf"]) - cost * np.abs(w - prev)


def acc_c(A, c):
    return A["rf"] + c * (A["x"] - A["rf"])


def mdd_of(r):
    c = np.cumprod(1.0 + r / 100.0)
    return float((c / np.maximum.accumulate(c) - 1.0).min() * 100.0)


def pick_c(A, w):
    mr = mdd_of(acc_rule(A, w))
    best, bestc = None, None
    for c in GRID:
        d = abs(mdd_of(acc_c(A, c)) - mr)
        if best is None or d <= best + 1e-15:   # 동률이면 큰 c
            best, bestc = d, float(c)
    return bestc, mr, best


def fmain(A, w):
    c, mr, _ = pick_c(A, w)
    r = acc_rule(A, w)
    rc = acc_c(A, c)
    return float(CL.cagr(r) - CL.cagr(rc)), c, float(CL.cagr(r)), float(CL.cagr(rc)), mr, mdd_of(rc)


def boot_f(r, rc, block=BLOCK, reps=REPS, seed=191000):
    n = len(r)
    nb = n // block
    rt = r[: nb * block].reshape(nb, block)
    ct = rc[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = CL.cagr(rt[pick].ravel()) - CL.cagr(ct[pick].ravel())
    return out


def evaluate(A, w, block=BLOCK, reps=REPS, seed=191000, cost=COST):
    c, mr, gap = pick_c(A, w)
    r = acc_rule(A, w, cost)
    rc = acc_c(A, c)
    f = float(CL.cagr(r) - CL.cagr(rc))
    bs = boot_f(r, rc, block=block, reps=reps, seed=seed)
    se = float(bs.std(ddof=1))
    n = len(r)
    h = n // 2
    halves = []
    for sl in (slice(0, h), slice(h, n)):
        Ah = {k: (v[sl] if isinstance(v, np.ndarray) else v) for k, v in A.items()}
        wh = w[sl]
        cH, _, _ = pick_c(Ah, wh)
        halves.append(float(CL.cagr(acc_rule(Ah, wh, cost)) - CL.cagr(acc_c(Ah, cH))))
    return dict(n=int(n), f=f, p=float((bs <= 0.0).mean()), se=se, mde80=float(Z80 * se),
                q025=float(np.quantile(bs, .025)), q975=float(np.quantile(bs, .975)),
                c_star=float(c), cagr_rule=float(CL.cagr(r)), cagr_c=float(CL.cagr(rc)),
                cagr_b0=float(CL.cagr(A["x"])), mdd_rule=float(mdd_of(r)),
                mdd_c=float(mdd_of(rc)), mdd_b0=float(mdd_of(A["x"])),
                mdd_gap=float(gap), half1=halves[0], half2=halves[1],
                expo=float(w.mean()), turnover=float(np.mean(np.abs(w - np.concatenate(([w[0]], w[:-1]))))))


def verdict(ev):
    A = ev["f"] > 0
    B = ev["p"] < .05 / 3.0
    C = ev["half1"] > 0 and ev["half2"] > 0
    Dd = ev["mde80"] <= DELTA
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
    adj, run = [0.0] * m, 0.0
    for rank, i in enumerate(order):
        run = min(1.0, max(run, (m - rank) * ps[i]))
        adj[i] = run
    return adj


def main():
    rf = PEt.load_rf()
    sers = PEt.etf_series(MONTHLY16)
    ps = W.panel_series([sers[c] for c in MONTHLY16])
    res = {"meta": dict(cost=COST, block=BLOCK, reps=REPS, delta_star=DELTA, grid_step=0.01,
                        n_trials=3, universe=MONTHLY16, data="country_etf_20261210",
                        start="1997-01", end="2026-10", n_month=len(ps["month"]))}

    panels = {}
    for k, spec in ROWS.items():
        mw = PEt.panel_w(sers, spec["span"], spec["partial"])
        panels[k] = PEt.align(ps, mw, rf)
    A1 = panels["R1_ma10"]
    print("n=%d %s~%s rf %.4f%%/mo" % (len(A1["x"]), W.ym(int(A1["month"][0])),
                                       W.ym(int(A1["month"][-1])), A1["rf"].mean()))

    # 0) 재현: r190 R1 SR_ex 차 +0.0561, r188 R1 +0.2421
    ev190 = PEt.evaluate(A1, A1["w"], seed=190000)
    iser = PE.country_sers()
    ips = W.panel_series([iser[c] for c in W.MONTHLY])
    mw = PE.panel_weights_of(iser, 10, 1.0)
    Ai = PE.align(ips, mw, rf)
    ev188 = PE.evaluate(Ai, Ai["w"], seed=190000)
    repro = dict(r190_f=ev190["f"], r190_ref=0.0561, r190_ok=round(ev190["f"], 4) == 0.0561,
                 r188_f=ev188["f"], r188_ref=0.2421, r188_ok=round(ev188["f"], 4) == 0.2421)
    repro["ok"] = repro["r190_ok"] and repro["r188_ok"]
    print("repro r190 %+.4f (ref +0.0561)  r188 %+.4f (ref +0.2421) -> %s"
          % (ev190["f"], ev188["f"], "OK" if repro["ok"] else "FAIL"))
    res["repro"] = repro
    if not repro["ok"]:
        res["stopped"] = "repro fail"
        json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        return

    # 항등식: c=1.00 계좌 == 상시 보유
    ident = dict(cagr=abs(CL.cagr(acc_c(A1, 1.0)) - CL.cagr(A1["x"])),
                 mdd=abs(mdd_of(acc_c(A1, 1.0)) - mdd_of(A1["x"])))
    ident["max"] = max(ident["cagr"], ident["mdd"])
    print("identity", ident)
    res["identity"] = ident

    # 1) 주 판정
    out = {}
    for k, spec in ROWS.items():
        ev = evaluate(panels[k], panels[k]["w"], seed=spec["seed"])
        v, cond = verdict(ev)
        ev["verdict"], ev["cond"] = v, cond
        out[k] = ev
        print("%s f %+.4f p %.4f MDE %.4f c* %.2f halves %+.3f/%+.3f CAGR %.2f vs %.2f MDD %.2f vs %.2f -> %s %s"
              % (k, ev["f"], ev["p"], ev["mde80"], ev["c_star"], ev["half1"], ev["half2"],
                 ev["cagr_rule"], ev["cagr_c"], ev["mdd_rule"], ev["mdd_c"], v, cond))
    adj = holm([out[k]["p"] for k in ROWS])
    for (k, _), a in zip(ROWS.items(), adj):
        out[k]["holm"] = float(a)
    res["rows"] = out

    # ESS (세 계좌 수익의 평균 상관)
    Rt = np.array([acc_rule(panels[k], panels[k]["w"]) for k in ROWS])
    Cm = np.corrcoef(Rt)
    mc = float((Cm.sum() - len(ROWS)) / (len(ROWS) * (len(ROWS) - 1)))
    ess = len(ROWS) / (1.0 + (len(ROWS) - 1) * mc)
    res["ess"] = dict(mean_corr=mc, ess=ess, dsr_used=bool(ess >= 2.0))
    print("mean corr %.4f ESS %.3f" % (mc, ess))

    # 2) 위양성: 노출 다중집합 보존 무작위 순열 40개
    fp = {}
    for k, spec in ROWS.items():
        A_, w = panels[k], panels[k]["w"]
        hits = 0
        for j in range(40):
            ws = np.random.default_rng(191000 + j).permutation(w)
            r, rc = acc_rule(A_, ws), None
            c, _, _ = pick_c(A_, ws)
            rc = acc_c(A_, c)
            f = CL.cagr(r) - CL.cagr(rc)
            bs = boot_f(r, rc, reps=300, seed=191000 + j)
            hits += int((f > 0) and ((bs <= 0).mean() < .05 / 3.0))
        fp[k] = hits / 40.0
    print("false positive:", fp)
    res["false_positive"] = fp

    # 3) 검출: 완전 예지 오라클
    orc = {}
    for k in ROWS:
        A2 = dict(panels[k])
        wo = (A2["x"] > A2["rf"]).astype(float)
        ev = evaluate(A2, wo, seed=191099)
        orc[k] = dict(f=ev["f"], p=ev["p"], cagr_rule=ev["cagr_rule"], cagr_c=ev["cagr_c"],
                      mdd_rule=ev["mdd_rule"], mdd_c=ev["mdd_c"], c_star=ev["c_star"])
    print("oracle:", {k: (round(v["f"], 4), round(v["p"], 4)) for k, v in orc.items()})
    res["oracle"] = orc

    # 4) 결정성
    det = {}
    for k, spec in ROWS.items():
        e1 = evaluate(panels[k], panels[k]["w"], seed=spec["seed"])
        e2 = evaluate(panels[k], panels[k]["w"], seed=spec["seed"])
        det[k] = float(abs(e1["f"] - e2["f"]) + abs(e1["p"] - e2["p"]))
    res["determinism"] = det
    print("determinism", det)

    # 5) 강건성 (판정 밖)
    rob = {}
    for k, spec in ROWS.items():
        A_, w = panels[k], panels[k]["w"]
        row = {}
        for cc in (0.0, 0.25, 0.50):
            ev = evaluate(A_, w, cost=cc, seed=spec["seed"])
            row["cost_%.2f" % cc] = dict(f=ev["f"], p=ev["p"], c_star=ev["c_star"])
        for b in (36, 60):
            ev = evaluate(A_, w, block=b, seed=spec["seed"] + 7)
            row["block_%d" % b] = dict(f=ev["f"], p=ev["p"])
        for r in (0.0, 2.0, 4.0):
            A2 = dict(A_)
            A2["rf"] = np.full(len(A_["rf"]), r / 12.0)
            ev = evaluate(A2, w, seed=spec["seed"])
            row["rf_%.0f" % r] = dict(f=ev["f"], p=ev["p"], c_star=ev["c_star"])
        # 반쪽 판본: c** 전표본 고정
        cfix, _, _ = pick_c(A_, w)
        h = len(w) // 2
        row["halves_fixed_c"] = [float(CL.cagr(acc_rule({kk: (vv[:h] if isinstance(vv, np.ndarray) else vv) for kk, vv in A_.items()}, w[:h]))
                                      - CL.cagr(acc_c({kk: (vv[:h] if isinstance(vv, np.ndarray) else vv) for kk, vv in A_.items()}, cfix))),
                                 float(CL.cagr(acc_rule({kk: (vv[h:] if isinstance(vv, np.ndarray) else vv) for kk, vv in A_.items()}, w[h:]))
                                      - CL.cagr(acc_c({kk: (vv[h:] if isinstance(vv, np.ndarray) else vv) for kk, vv in A_.items()}, cfix)))]
        # 국가별
        fc = {}
        for c in MONTHLY16:
            s = sers[c]
            sig = D.signal(s["price"], spec["span"])
            wc = D.weights(sig, mode="MA")
            if spec["partial"] != 1.0:
                wc = 1.0 - spec["partial"] * (1.0 - wc)
            look = {int(mm): float(vv) for mm, vv in zip(s["month"], wc)}
            keep = [i for i, mm in enumerate(s["month"])
                    if PEt.START <= int(mm) < PEt.END and int(mm) in look and int(mm) in rf]
            if len(keep) < 120:
                continue
            mm = np.array([int(s["month"][i]) for i in keep])
            Ac = {"month": mm, "x": np.array([s["x"][i] for i in keep]),
                  "w": np.array([look[m] for m in mm]), "rf": np.array([rf[m] for m in mm])}
            fc[c] = fmain(Ac, Ac["w"])[0]
        row["country_f"] = fc
        row["country_pos"] = int(sum(v > 0 for v in fc.values()))
        row["country_n"] = len(fc)
        # 10년 단위 (c** 전표본 고정)
        yrs = np.array([int(W.ym(int(mm))[:4]) for mm in A_["month"]])
        rr, rc = acc_rule(A_, w), acc_c(A_, cfix)
        dec = []
        for d0 in range(1990, 2030, 10):
            keep = (yrs >= d0) & (yrs < d0 + 10)
            if keep.sum() < 60:
                continue
            dec.append(dict(dec=d0, f=float(CL.cagr(rr[keep]) - CL.cagr(rc[keep])), n=int(keep.sum())))
        row["decade"] = dec
        # 부분표본
        sub = {}
        for lab, lo in (("2010-01", "2010-01-01"), ("2000-01", "2000-01-01")):
            keep = A_["month"] >= W.mk(lo)
            sub[lab] = dict(f=float(CL.cagr(rr[keep]) - CL.cagr(rc[keep])), n=int(keep.sum()))
        keep = ~np.isin(yrs, [2008, 2009])
        sub["ex2008_09"] = dict(f=float(CL.cagr(rr[keep]) - CL.cagr(rc[keep])), n=int(keep.sum()))
        row["subsample"] = sub
        rob[k] = row
    res["robust"] = rob

    # 6) 19종 판본 (판정 밖)
    sers19 = PEt.etf_series(MONTHLY16 + EXTRA3)
    ps19 = W.panel_series([sers19[c] for c in MONTHLY16 + EXTRA3])
    r19 = {}
    for k, spec in ROWS.items():
        mw = PEt.panel_w(sers19, spec["span"], spec["partial"])
        A_ = PEt.align(ps19, mw, rf, lo=W.mk("2000-07-01"))
        ev = evaluate(A_, A_["w"], seed=spec["seed"])
        r19[k] = dict(f=ev["f"], p=ev["p"], c_star=ev["c_star"], n=ev["n"],
                      mdd_rule=ev["mdd_rule"], mdd_c=ev["mdd_c"],
                      cagr_rule=ev["cagr_rule"], cagr_c=ev["cagr_c"])
    res["nineteen"] = r19
    print("19:", {k: (round(v["f"], 3), round(v["p"], 4)) for k, v in r19.items()})

    json.dump(res, open(OUT, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("saved", OUT)


if __name__ == "__main__":
    main()
