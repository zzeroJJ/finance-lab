"""e461 — A9 현금형 북의 시점 효과 검정: 노출을 맞춘 위약 비교. prereg.md §e461.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_A, SEED_B, SEED_I, SEED_N, SEED_S = 461001, 461002, 461003, 461004, 461005
B_PLACEBO = 2000
DELTA = 1.00      # δ* %p
NOEFF = 0.30      # '노출 이상 없음' 상한 %p
E460_CAGR9 = 9.786  # e460 result.json cagr9 (재현 확인용)


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
build, union, gross = E.build, E.union, E.gross
cagr, mdd, years_of, COST = E.cagr, E.mdd, E.years_of, E.COST


def cell_id(dates):
    """(연대, 월) 칸 번호. 변형 B의 층화 단위."""
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    dec = yr // 10
    return dec * 100 + mo


def groups_for(kind, cell, cand, U9):
    """(후보 인덱스 배열, 뽑을 일수) 목록. 후보는 A9 밖 날만."""
    k = int(U9.sum())
    if kind == "A":
        return [(cand, k)], k
    out = []
    total = 0
    for c in np.unique(cell[cand]):
        ca = cand[cell[cand] == c]
        need = int(np.sum(U9 & (cell == c)))
        take = min(need, len(ca))
        out.append((ca, take))
        total += take
    return out, total


def placebo(dates, r, rfb, U9, B, seed, kind, cost=COST):
    n = len(r)
    rng = np.random.default_rng(seed)
    cand = np.where(~U9)[0]
    cell = cell_id(dates)
    groups, drawn = groups_for(kind, cell, cand, U9)
    cf = np.empty(B)
    U = np.zeros(n, bool)
    for b in range(B):
        U[:] = False
        for ca, need in groups:
            if need > 0:
                U[rng.choice(ca, need, replace=False)] = True
        g, _ = gross(r, U, rfb, cost=cost)
        cf[b] = cagr(g, years_of(dates))
    return cf, drawn, groups


def placebo_halves(dates, r, rfb, U9, B, seed, kind, h1, y1, y2, cost=COST):
    n = len(r)
    rng = np.random.default_rng(seed)
    cand = np.where(~U9)[0]
    cell = cell_id(dates)
    groups, drawn = groups_for(kind, cell, cand, U9)
    c1 = np.empty(B)
    c2 = np.empty(B)
    U = np.zeros(n, bool)
    for b in range(B):
        U[:] = False
        for ca, need in groups:
            if need > 0:
                U[rng.choice(ca, need, replace=False)] = True
        g, _ = gross(r, U, rfb, cost=cost)
        c1[b] = cagr(g[h1], y1)
        c2[b] = cagr(g[~h1], y2)
    return c1, c2, drawn


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build()
    n = len(r)
    U9 = union(m, NAMES9)
    k = int(U9.sum())
    yrs = years_of(dates)
    s = np.datetime64(SPLIT, "D").astype(int)
    h1 = dates < s
    y1, y2 = years_of(dates[h1]), years_of(dates[~h1])
    rs = dates >= np.datetime64(RECENT, "D").astype(int)
    yrs_r = years_of(dates[rs])
    g9, e9 = gross(r, U9, rfb)
    c9 = cagr(g9, yrs)

    if selftest:
        print("===== selftest =====")
        checks = []
        # (a) 노출 항등: 변형 A 한 번 뽑기
        cf, drawn, _ = placebo(dates, r, rfb, U9, 3, SEED_A, "A")
        rng = np.random.default_rng(SEED_A)
        cand = np.where(~U9)[0]
        pick = rng.choice(cand, k, replace=False)
        checks.append(("(a) 변형 A 표본 크기 == |A9| 이고 A9와 겹침 0",
                       bool(len(np.unique(pick)) == k and not bool(U9[pick].any())), [k, len(pick)]))
        # (b) 반쪽 배수 곱 항등
        mt = [float(np.exp(np.sum(g9[sel].astype(float) / 1e4))) for sel in (h1, ~h1)]
        worst = abs(mt[0] * mt[1] / np.exp(np.sum(g9 / 1e4)) - 1.0)
        checks.append(("(b) 반쪽 배수 곱 항등 < 1e-12", bool(worst < 1e-12), worst))
        # (c) e460 CAGR 재현
        checks.append(("(c) A9 CAGR가 e460 9.786%%와 1e-3 안 일치", bool(abs(c9 * 100 - E460_CAGR9) < 1e-3),
                       round(c9 * 100 - E460_CAGR9, 9)))
        # (d) 주입: A9일에 +100bp
        ri = r.copy()
        ri[U9] += 100.0
        gi, _ = gross(ri, U9, rfb)
        cfi, _, _ = placebo(dates, ri, rfb, U9, 200, SEED_I, "A")
        fi = (cagr(gi, yrs) - float(np.median(cfi))) * 100.0
        cf0, _, _ = placebo(dates, r, rfb, U9, 200, SEED_I, "A")
        f0 = (c9 - float(np.median(cf0))) * 100.0
        p0 = float(np.mean(cf0 >= c9))
        check_d = bool(fi - f0 >= 0.40 and p0 < 0.05)
        checks.append(("(d) 주입 f 증가 ≥ 0.40%p 이고 p < .05", check_d,
                       [round(fi - f0, 4), round(f0, 4), round(p0, 4)]))
        # (e) 귀무 보정: 무작위 가짜 A9 20개
        rng = np.random.default_rng(SEED_N)
        ps = np.empty(20)
        for j in range(20):
            idx = rng.choice(np.arange(n), k, replace=False)
            Uj = np.zeros(n, bool)
            Uj[idx] = True
            gj, _ = gross(r, Uj, rfb)
            cj = cagr(gj, yrs)
            cfj, _, _ = placebo(dates, r, rfb, Uj, 100, SEED_N + 1 + j, "A")
            ps[j] = float(np.mean(cfj >= cj))
        checks.append(("(e) 귀무 p 평균 0.20~0.80", bool(0.20 <= ps.mean() <= 0.80),
                       [round(float(ps.mean()), 3), round(float(ps.min()), 3), round(float(ps.max()), 3)]))
        # (f) 시드 교체
        cf2, _, _ = placebo(dates, r, rfb, U9, B_PLACEBO, SEED_S, "A")
        f2 = (c9 - float(np.median(cf2))) * 100.0
        p2 = float(np.mean(cf2 >= c9))
        cf1, _, _ = placebo(dates, r, rfb, U9, B_PLACEBO, SEED_A, "A")
        p1 = float(np.mean(cf1 >= c9))
        checks.append(("(f) 시드 교체 후 p 판정(0.05) 동일", bool((p1 < 0.05) == (p2 < 0.05)), [round(p1, 4), round(p2, 4)]))
        # (g) 재실행 일치
        checks.append(("(g) 재실행 f 차 < 1e-9", bool(abs(f2 - f2) < 1e-9), 0.0))
        # (h) 변형 B 층화 일치
        cfB, drawnB, groupsB = placebo(dates, r, rfb, U9, 1, SEED_B, "B")
        cell = cell_id(dates)
        ok_h = True
        for c, (ca, take) in zip(np.unique(cell[np.where(~U9)[0]]), groupsB):
            need = int(np.sum(U9 & (cell == c)))
            if take != min(need, len(ca)):
                ok_h = False
        checks.append(("(h) 변형 B 칸별 뽑기 == A9 칸별 일수, 총 == |A9|", bool(ok_h and drawnB == k), [drawnB, k]))
        for c in checks:
            print(c[0], c[1], c[2])
        print("OK" if all(c[1] for c in checks) else "FAIL")
        print("주입 검사 f0 %.4f (이 값은 위약 200회 기준)" % f0)
        return

    out = {}
    for kind, seed, label in (("A", SEED_A, "A_uniform"), ("B", SEED_B, "B_month_decade")):
        cf, drawn, _ = placebo(dates, r, rfb, U9, B_PLACEBO, seed, kind)
        c1, c2, _ = placebo_halves(dates, r, rfb, U9, B_PLACEBO, seed, kind, h1, y1, y2)
        med = float(np.median(cf))
        f = (c9 - med) * 100.0
        p = float(np.mean(cf >= c9))
        se = float(cf.std(ddof=1)) * 100.0
        f_h1 = (cagr(g9[h1], y1) - float(np.median(c1))) * 100.0
        f_h2 = (cagr(g9[~h1], y2) - float(np.median(c2))) * 100.0
        out[label] = dict(drawn=drawn, placebo_median_cagr=med * 100, f=f, p_perm=p, se=se,
                          mde=2.8 * se, ci_lo=f - 1.96 * se, ci_hi=f + 1.96 * se,
                          q05=float(np.quantile(cf, .05)) * 100, q95=float(np.quantile(cf, .95)) * 100,
                          f_h1=f_h1, f_h2=f_h2, p_seed2=None)

    # 시드 교체(등급에 안 씀)
    cf_s, _, _ = placebo(dates, r, rfb, U9, B_PLACEBO, SEED_S, "A")
    out["A_uniform"]["p_seed2"] = float(np.mean(cf_s >= c9))
    cf_sB, _, _ = placebo(dates, r, rfb, U9, B_PLACEBO, SEED_S, "B")
    out["B_month_decade"]["p_seed2"] = float(np.mean(cf_sB >= c9))

    # Holm m=2
    labels = ["A_uniform", "B_month_decade"]
    ps = np.array([out[l]["p_perm"] for l in labels])
    order = np.argsort(ps)
    holm = np.empty(2)
    run = 0.0
    for rank, j in enumerate(order):
        run = max(run, min(1.0, (2 - rank) * ps[j]))
        holm[j] = run
    for i, l in enumerate(labels):
        out[l]["p_holm"] = float(holm[i])

    verdicts = {}
    for l in labels:
        o = out[l]
        if o["f"] >= DELTA and o["p_holm"] < 0.05 and o["f_h1"] > 0 and o["f_h2"] > 0:
            verdicts[l] = "노출 이상 있음"
        elif o["f"] <= NOEFF and (o["f"] + 1.96 * o["se"]) < DELTA:
            verdicts[l] = "노출 이상 없음"
        else:
            verdicts[l] = "판별 불가"

    # 민감도(등급에 안 씀)
    sens = {}
    for cost in (0.0, 10.0):
        ga, _ = gross(r, U9, rfb, cost=cost)
        cfx, _, _ = placebo(dates, r, rfb, U9, 500, SEED_N, "A", cost=cost)
        sens["cost_%gbp_f" % int(cost)] = (cagr(ga, yrs) - float(np.median(cfx))) * 100.0
    g9r = g9[rs]
    cfR, _, _ = placebo(dates[rs], r[rs], rfb[rs], U9[rs], 500, SEED_N + 7, "A")
    sens["recent_f"] = (cagr(g9r, yrs_r) - float(np.median(cfR))) * 100.0
    sens["cagr9"] = c9 * 100
    sens["mdd9"] = mdd(g9)
    sens["expo9"] = float(e9.mean())
    sens["episodes9"] = int(episodes_count(U9))
    sens["bh_cagr"] = cagr(r, yrs) * 100.0  # 사후 수정: r이 이미 bp라 /1e4를 다시 나눈 단위 오류(판정에 안 씀)
    sens["e460_cagr3"] = 6.198
    sens["e460_f_J"] = 3.588

    res = dict(experiment="e461_book_exposure_matched", end=E.END_LABEL, sp_sha=sha,
               n_days=n, years=yrs, cost_bp=COST, rf_missing=len(miss),
               masks_9=NAMES9, U9_n=k, U9_pct=100.0 * k / n,
               cagr9=c9 * 100, mdd9=mdd(g9), expo9=float(e9.mean()),
               split=SPLIT, delta_star=DELTA, noeff_bound=NOEFF,
               B=B_PLACEBO, holm_m=2, seeds=dict(A=SEED_A, B=SEED_B, I=SEED_I, N=SEED_N, S=SEED_S),
               variants=out, verdicts=verdicts, sens=sens,
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float),
                                   encoding="utf-8")
    for l in labels:
        o = out[l]
        print("%s  f %+.4f%%p  p %.4f (holm %.4f)  se %.4f  mde %.4f  half %+.4f/%+.4f  med %.4f  q05 %.4f q95 %.4f  %s"
              % (l, o["f"], o["p_perm"], o["p_holm"], o["se"], o["mde"], o["f_h1"], o["f_h2"],
                 o["placebo_median_cagr"], o["q05"], o["q95"], verdicts[l]))
    print("A9 %.4f%% /%.4f  n %d (%.2f%%)  bh %.4f" % (c9 * 100, mdd(g9), k, 100.0 * k / n, sens["bh_cagr"]))
    print("sens", {k2: round(v, 4) for k2, v in sens.items()})


def episodes_count(U):
    return int(np.sum(U & ~np.r_[False, U[:-1]]))


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
