"""r176 실행: 논문 후보 셋의 회전 기반 비용 장부."""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import cost_ledger as C  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(HERE)))
OUT = os.path.join(ROOT, "log", "recession-bot")
GRID = [0, 5, 10, 25, 50, 100]
MAIN = 25
DELTA = 0.10


def boot_dist(r, b, block, seed, reps=P.REPS):
    n = len(r)
    nb = n // block
    rt = r[: nb * block].reshape(nb, block)
    bt = b[: nb * block].reshape(nb, block)
    rng = np.random.default_rng(seed)
    out = np.empty(reps)
    for j in range(reps):
        pick = rng.integers(0, nb, nb)
        out[j] = P.sr(rt[pick].ravel()) - P.sr(bt[pick].ravel())
    return out


def holm(ps):
    return P.holm(ps)


def persistence(d):
    rho1 = float(np.corrcoef(d[:-1], d[1:])[0, 1])
    n = len(d)
    # Newey-West, L=12
    L = 12
    mu = d.mean()
    v = d - mu
    s0 = float((v * v).mean())
    s = s0
    for l in range(1, L + 1):
        w = 1.0 - l / (L + 1.0)
        s += 2.0 * w * float((v[l:] * v[:-l]).mean())
    se_iid = float(np.sqrt(s0 / n))
    se_hac = float(np.sqrt(max(s, 1e-18) / n))
    return dict(rho1=rho1, se_ratio=se_hac / se_iid if se_iid else float("nan"))


def main():
    accs = {k: f() for k, f in C.BUILDERS.items()}
    res = {}
    for vid, a in accs.items():
        T = C.turnover(a["E"])
        grid = {}
        for c in GRID:
            r, _ = C.account(a["E"], a["X"], a["cash"], c, T)
            d = P.sr(r) - P.sr(a["b"])
            grid[str(c)] = dict(dsr=float(d), sr=float(P.sr(r)),
                                sr_cdd=float(P.evaluate_lite(a["b"], a["cash"], r)) if False else None)
        # 주 판정
        r25, _ = C.account(a["E"], a["X"], a["cash"], MAIN, T)
        ev = C.evaluate(r25, a["b"], a["cash"], a["block"], a["seed"])
        dist = boot_dist(r25, a["b"], a["block"], a["seed"])
        se = float(dist.std(ddof=1))
        ev["mde80"] = 2.8 * se
        ev["ok"] = bool(ev["dsr"] > 0 and ev["p"] < .05 and ev["half1"] > 0
                        and ev["half2"] > 0 and ev["sr"] > ev["sr_cdd"])
        # 격자 (판정 밖)
        cg = np.arange(0, 201, 2)
        dsg = []
        for c in cg:
            r, _ = C.account(a["E"], a["X"], a["cash"], float(c), T)
            dsg.append(P.sr(r) - P.sr(a["b"]))
        dsg = np.array(dsg)
        cstar = C.break_even(dsg, cg)
        # 무비용 재현
        c_zero = 10 if vid == 97 else 0
        rz, _ = C.account(a["E"], a["X"], a["cash"], c_zero, T)
        rep = C.evaluate(rz, a["b"], a["cash"], a["block"], a["seed"])
        # 노출·회전 통계
        stats = dict(turn_mean=float(T.mean()), turn_cost_year=float(T.mean() * 12 * MAIN / 1e4 * 100),
                     expo_mean=float(a["E"].sum(axis=1).mean()))
        res[vid] = dict(id=vid, name=a["name"], n=ev["n"],
                        start=str(int(a["months"][0])), end=str(int(a["months"][-1])),
                        main=ev, se=se, grid=grid, cstar=cstar,
                        reproduce=dict(c=c_zero, dsr=rep["dsr"], p=rep["p"], sr=rep["sr"]),
                        drops=dsg[::10].tolist(), cs_grid=cg[::10].tolist(),
                        **stats,
                        persist=persistence(P.sr.__self__ if False else
                                            (r25 - a["b"])))
        print("r%d %s | ΔSR(25) %+.4f p %.4f h %+.4f/%+.4f SR %.4f c** %.4f MDE %.4f c* %.1f | expo %.3f T %.3f (연 %.2f%%) | 재현 c%d %+.4f"
              % (vid, a["name"], ev["dsr"], ev["p"], ev["half1"], ev["half2"], ev["sr"],
                 ev["sr_cdd"], ev["mde80"], cstar, stats["expo_mean"], stats["turn_mean"],
                 stats["turn_cost_year"], c_zero, rep["dsr"]))

    ps = [res[v]["main"]["p"] for v in res]
    adj = holm(ps)
    for v, a_ in zip(res, adj):
        res[v]["holm"] = float(a_)
        ev = res[v]["main"]
        if ev["dsr"] <= 0:
            verdict = "정보 없음"
        elif ev["ok"]:
            verdict = "정보 있음"
        else:
            verdict = "미확정"
        res[v]["verdict"] = verdict
        res[v]["disc"] = "" if ev["mde80"] <= DELTA else "판별 불가"

    # ---------- §7 자기검정 ----------
    st = {}
    rep_ok = all(abs(res[v]["reproduce"]["dsr"] - t) < 5e-5 for v, t in
                 ((97, 0.2540), (98, 0.3119), (101, 0.4799)))
    mono_ok = all(all(res[v]["grid"][str(GRID[i])]["dsr"] >= res[v]["grid"][str(GRID[i + 1])]["dsr"] - 1e-12
                     for i in range(len(GRID) - 1)) for v in res)
    st["reproduce"] = dict(ok=bool(rep_ok),
                           vals={str(v): res[v]["reproduce"]["dsr"] for v in res})
    st["monotone"] = bool(mono_ok)

    # 검출력: r101 턴오버 2배
    a = accs[101]
    T = C.turnover(a["E"])
    cg = np.arange(0, 401, 2)
    d2 = []
    for c in cg:
        r = (a["E"] * a["X"]).sum(axis=1) + (1 - a["E"].sum(axis=1)) * a["cash"] - (c / 1e4) * (2.0 * T)
        d2.append(P.sr(r) - P.sr(a["b"]))
    cs2 = C.break_even(np.array(d2), cg)
    st["power"] = dict(cstar_base=float(res[101]["cstar"]), cstar_x2=float(cs2),
                       ratio=float(cs2 / res[101]["cstar"]) if res[101]["cstar"] else float("nan"))

    # 위양성: r097 노출 무작위 재배치(회전 분포 보존, 순서 파괴)
    a = accs[97]
    T = C.turnover(a["E"])
    r_fp = []
    rng = np.random.default_rng(176200)
    for k in range(40):
        perm = rng.permutation(len(a["E"]))
        Ep = a["E"][perm]
        Tp = C.turnover(Ep)
        r, _ = C.account(Ep, a["X"], a["cash"], MAIN, Tp)
        ev = C.evaluate(r, a["b"], a["cash"], a["block"], 176300 + k, reps=500)
        r_fp.append(dict(dsr=ev["dsr"], p=ev["p"]))
    fp = float(np.mean([(x["dsr"] > 0 and x["p"] < .05) for x in r_fp]))
    st["false_positive"] = dict(rate=fp, reps=40, dsr_mean=float(np.mean([x["dsr"] for x in r_fp])),
                                dsr_sd=float(np.std([x["dsr"] for x in r_fp], ddof=1)))

    log = dict(experiment="r176", main_bp=MAIN, delta=DELTA, grid=GRID, rows=res,
               selftest=st, fp_runs=r_fp)
    os.makedirs(OUT, exist_ok=True)
    json.dump(log, open(os.path.join(OUT, "r176_cost_ledger.json"), "w"), ensure_ascii=False, indent=1)
    print("verdicts", {v: (res[v]["verdict"], res[v]["disc"]) for v in res})
    print("holm", {v: round(res[v]["holm"], 4) for v in res})
    print("selftest", {k: (v if not isinstance(v, dict) else {kk: vv for kk, vv in v.items() if kk != 'vals'}) for k, v in st.items()})
    print("saved")


main()
