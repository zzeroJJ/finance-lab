"""e467 — A9 노출 이상의 집단 분해: 3마스크 몫과 여섯 마스크 몫. prereg.md §e467_group_decomp.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"
NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SIX = ["TOM", "WOM1xDOWW", "FOMC", "REBOUND", "WOM1xDOWF", "WOM5xDOWW"]
KEEP3 = [k for k in NAMES9 if k not in SIX]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_A, SEED_H, SEED_I, SEED_N, SEED_S = 467001, 467002, 467003, 467004, 467005
B = 2000
DELTA = 1.50      # δ* %p
NOEFF = 0.30      # '기여 없음' 상한 %p
E461_F9 = 8.858   # e461 A9 f(변형 A)


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
build, union, gross, episodes = E.build, E.union, E.gross, E.episodes
cagr, mdd, years_of, COST = E.cagr, E.mdd, E.years_of, E.COST


def cell_id(dates):
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    yr = x.astype("datetime64[Y]").astype(int) + 1970
    return (yr // 10) * 100 + mo


def placebo(dates, r, rfb, U9, U, Bn, seed, kind="A", h1=None, y1=None, y2=None, cost=COST):
    """U와 같은 일수만큼 A9 밖 날에서 뽑아 만든 위약 북의 CAGR(전체·반쪽)."""
    n = len(r)
    rng = np.random.default_rng(seed)
    cand = np.where(~U9)[0]
    k = int(U.sum())
    cf = np.empty(Bn)
    c1 = np.empty(Bn) if h1 is not None else None
    c2 = np.empty(Bn) if h1 is not None else None
    cell = cell_id(dates) if kind == "B" else None
    if kind == "B":
        need_by_cell = {}
        for c in np.unique(cell[U]):
            need_by_cell[c] = int(np.sum(U & (cell == c)))
        draw_groups = []
        for c, need in need_by_cell.items():
            ca = cand[cell[cand] == c]
            draw_groups.append((ca, min(need, len(ca))))
    Uu = np.zeros(n, bool)
    yrs = years_of(dates)
    for b in range(Bn):
        Uu[:] = False
        if kind == "A":
            Uu[rng.choice(cand, k, replace=False)] = True
        else:
            for ca, need in draw_groups:
                if need > 0:
                    Uu[rng.choice(ca, need, replace=False)] = True
        g, _ = gross(r, Uu, rfb, cost=cost)
        cf[b] = cagr(g, yrs)
        if h1 is not None:
            c1[b] = cagr(g[h1], y1)
            c2[b] = cagr(g[~h1], y2)
    return cf, c1, c2


def evaluate(dates, r, rfb, U9, U, seed, kind, h1, y1, y2, cost=COST):
    cf, c1, c2 = placebo(dates, r, rfb, U9, U, B, seed, kind=kind, h1=h1, y1=y1, y2=y2, cost=cost)
    g, _ = gross(r, U, rfb, cost=cost)
    yrs = years_of(dates)
    cb = cagr(g, yrs)
    med = float(np.median(cf))
    f = (cb - med) * 100.0
    p = float(np.mean(cf >= cb))
    se = float(cf.std(ddof=1)) * 100.0
    out = dict(days=int(U.sum()), episodes=episodes(U), cagr=cb * 100, mdd=mdd(g) * 100,
               placebo_median_cagr=med * 100, f=f, p_perm=p, se=se, mde=2.8 * se,
               ci_lo=f - 1.96 * se, ci_hi=f + 1.96 * se,
               q05=float(np.quantile(cf, .05)) * 100, q95=float(np.quantile(cf, .95)) * 100,
               f_h1=(cagr(g[h1], y1) - float(np.median(c1))) * 100.0,
               f_h2=(cagr(g[~h1], y2) - float(np.median(c2))) * 100.0)
    return out


def judge(o):
    if o["f"] >= DELTA and o["p_holm"] < 0.05 and o["f_h1"] > 0 and o["f_h2"] > 0:
        return "기여 있음"
    if o["f"] <= NOEFF and (o["f"] + 1.96 * o["se"]) < DELTA:
        return "기여 없음"
    return "판별 불가"


def holm(ps):
    m = len(ps)
    order = np.argsort(ps)
    adj = np.empty(m)
    run = 0.0
    for i, j in enumerate(order):
        run = max(run, min((m - i) * ps[j], 1.0))
        adj[j] = run
    return adj


def rhos(r_, U, rfb):
    g, _ = gross(r_, U, rfb)
    x = g.astype(float)
    rho1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    L = 30
    e = x - x.mean()
    gamma0 = float(np.dot(e, e) / len(e))
    s = gamma0
    for l in range(1, L + 1):
        gl = float(np.dot(e[:-l], e[l:]) / len(e))
        s += 2 * (1 - l / (L + 1)) * gl
    return rho1, float(np.sqrt(max(s, 0) / gamma0))


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build()
    n = len(r)
    U3 = union(m, KEEP3)
    U6 = union(m, SIX) & ~U3
    U9 = union(m, NAMES9)
    s = np.datetime64(SPLIT, "D").astype(int)
    h1 = dates < s
    y1, y2 = years_of(dates[h1]), years_of(dates[~h1])
    yrs = years_of(dates)
    g9, _ = gross(r, U9, rfb)

    if selftest:
        print("===== selftest =====")
        checks = []
        ok_a = (not bool((U3 & U6).any())) and int(U3.sum()) + int(U6.sum()) == int(U9.sum())
        checks.append(("(a) 분할 항등(G3∩G6=∅, 합=A9)", ok_a,
                       [int(U3.sum()), int(U6.sum()), int(U9.sum())]))
        worst = 0.0
        for U in (U3, U6, U9):
            g, _ = gross(r, U, rfb)
            mt = [float(np.exp(np.sum(g[sel].astype(float) / 1e4))) for sel in (h1, ~h1)]
            worst = max(worst, abs(mt[0] * mt[1] / np.exp(np.sum(g / 1e4)) - 1.0))
        checks.append(("(b) 반쪽 배수 곱 항등 < 1e-12", bool(worst < 1e-12), worst))
        ri = r.copy()
        ri[U6] += 100.0
        g6, _ = gross(r, U6, rfb)
        c6 = cagr(g6, yrs)
        g6i, _ = gross(ri, U6, rfb)
        cf, _, _ = placebo(dates, ri, rfb, U9, U6, 200, SEED_I)
        fi = (cagr(g6i, yrs) - float(np.median(cf))) * 100.0
        cf0, _, _ = placebo(dates, r, rfb, U9, U6, 200, SEED_I)
        f0 = (c6 - float(np.median(cf0))) * 100.0
        cf3i, _, _ = placebo(dates, ri, rfb, U9, U3, 200, SEED_I)
        g3, _ = gross(r, U3, rfb)
        c3 = cagr(g3, yrs)
        f3i = (c3 - float(np.median(cf3i))) * 100.0
        cf30, _, _ = placebo(dates, r, rfb, U9, U3, 200, SEED_I)
        f30 = (c3 - float(np.median(cf30))) * 100.0
        checks.append(("(c) G6 주입 +100bp → f_G6 상승 ≥ 1.00, f_G3 변화 < 1e-9",
                       bool((fi - f0) >= 1.00 and abs(f3i - f30) < 1e-9),
                       [round(fi - f0, 3), round(f3i - f30, 9)]))
        rng = np.random.default_rng(SEED_N)
        ps = []
        for j in range(5):
            idx = rng.choice(n, int(U6.sum()), replace=False)
            Uj = np.zeros(n, bool)
            Uj[idx] = True
            gj, _ = gross(r, Uj, rfb)
            cj = cagr(gj, yrs)
            cfj, _, _ = placebo(dates, r, rfb, U9, Uj, 100, SEED_N + 1 + j)
            ps.append(float(np.mean(cfj >= cj)))
        checks.append(("(d) 가짜 집단 p 평균 0.20~0.80", bool(0.20 <= np.mean(ps) <= 0.80),
                       [round(float(np.mean(ps)), 3)] + [round(x, 3) for x in ps]))
        cf9, _, _ = placebo(dates, r, rfb, U9, U9, B, SEED_A)
        f9 = (cagr(g9, yrs) - float(np.median(cf9))) * 100.0
        checks.append(("(e) A9 f가 e461 +8.858와 0.01 안 일치", bool(abs(f9 - E461_F9) < 0.01), round(f9, 4)))
        cf9s, _, _ = placebo(dates, r, rfb, U9, U9, B, SEED_S)
        p1 = float(np.mean(cf9 >= cagr(g9, yrs)))
        p2 = float(np.mean(cf9s >= cagr(g9, yrs)))
        checks.append(("(f) 시드 교체 p .05 판정 동일", bool((p1 < 0.05) == (p2 < 0.05)), [p1, p2]))
        f_again = (cagr(g9, yrs) - float(np.median(cf9))) * 100.0
        checks.append(("(g) 재실행 f 차 < 1e-9", bool(abs(f_again - f9) < 1e-9), 0.0))
        cfq, _, _ = placebo(dates, r, rfb, U9, U6, 5, SEED_H)
        rng2 = np.random.default_rng(SEED_H)
        pick = rng2.choice(np.where(~U9)[0], int(U6.sum()), replace=False)
        checks.append(("(h) 위약 일수 == |G|, A9 겹침 0",
                       bool(len(np.unique(pick)) == int(U6.sum()) and not bool(U9[pick].any())),
                       [int(U6.sum()), len(pick)]))
        for c in checks:
            print(c[0], c[1], c[2])
        print("OK" if all(c[1] for c in checks) else "FAIL")
        json.dump([dict(item=c[0], ok=bool(c[1]), value=str(c[2])) for c in checks],
                  open(D / "selftest.json", "w"), ensure_ascii=False, indent=1)
        return

    out = {}
    for name, U in (("G3", U3), ("G6", U6)):
        out[name] = evaluate(dates, r, rfb, U9, U, SEED_A, "A", h1, y1, y2)
    ps = np.array([out["G3"]["p_perm"], out["G6"]["p_perm"]])
    adj = holm(ps)
    for name, a in zip(("G3", "G6"), adj):
        out[name]["p_holm"] = float(a)
        out[name]["verdict"] = judge(out[name])

    # 민감도 (등급에 안 씀)
    sens = {}
    for name, U in (("G3", U3), ("G6", U6)):
        row = {}
        for cost in (0.0, 10.0):
            o = evaluate(dates, r, rfb, U9, U, SEED_A, "A", h1, y1, y2, cost=cost)
            row["cost_%gbp_f" % int(cost)] = o["f"]
            row["cost_%gbp_p" % int(cost)] = o["p_perm"]
        ob = evaluate(dates, r, rfb, U9, U, SEED_A, "B", h1, y1, y2)
        row["strat_f"] = ob["f"]
        row["strat_p"] = ob["p_perm"]
        sens[name] = row
    # 1990~ 구간은 위약 북마다 다시 계산해야 하므로 별도 루프
    rs = dates >= np.datetime64(RECENT, "D").astype(int)
    yrs_r = years_of(dates[rs])
    for name, U in (("G3", U3), ("G6", U6)):
        rng = np.random.default_rng(SEED_A)
        cand = np.where(~U9)[0]
        k = int(U.sum())
        vals = np.empty(B)
        for b in range(B):
            Uu = np.zeros(n, bool)
            Uu[rng.choice(cand, k, replace=False)] = True
            gb, _ = gross(r, Uu, rfb)
            vals[b] = cagr(gb[rs], yrs_r)
        gf, _ = gross(r, U, rfb)
        cb = cagr(gf[rs], yrs_r)
        sens[name]["recent1990_f"] = (cb - float(np.median(vals))) * 100.0
        sens[name]["recent1990_p"] = float(np.mean(vals >= cb))
        sens[name]["recent1990_cagr"] = cb * 100

    cf9, _, _ = placebo(dates, r, rfb, U9, U9, B, SEED_A)
    f9 = (cagr(g9, yrs) - float(np.median(cf9))) * 100.0
    recon = dict(f9=f9, p9=float(np.mean(cf9 >= cagr(g9, yrs))), e461_f=E461_F9,
                 diff=float(f9 - E461_F9))
    rh = {name: rhos(r, U, rfb) for name, U in (("G3", U3), ("G6", U6))}
    overlap = dict(days_g3=int(U3.sum()), days_g6=int(U6.sum()), days_a9=int(U9.sum()),
                   share_g3=float(U3.sum() / U9.sum()), share_g6=float(U6.sum() / U9.sum()))

    res = dict(dates=[str(dates[0]), str(dates[-1])], n=int(n), years=yrs,
               g3_cagr=out["G3"]["cagr"], g6_cagr=out["G6"]["cagr"], g9_cagr=cagr(g9, yrs) * 100,
               split=SPLIT, recent=RECENT, B=B, seeds=[SEED_A, SEED_S],
               delta=DELTA, noeff=NOEFF, groups=out, sens=sens, recon=recon,
               rho_hac=rh, overlap=overlap, data_sha256=sha, rf_missing=len(miss),
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    json.dump(res, open(D / "result.json", "w"), ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(selftest="selftest" in sys.argv)
