"""e462 — 마스크 선택 규칙의 표본 밖 검정. 사전등록 prereg.md §e462.

과거(train) 구간에서만 f 상위 9개 마스크를 골라 그 뒤(test) 구간의 북을 만들고,
같은 노출 일수를 test 구간 밖 날에서 뽑은 위약 북과 비교한다.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E356 = D.parent / "e356_candidates_two_axes"
E458 = D.parent / "e458_phpre_book_marginal"
COST = 2.0
K = 9
FLOOR = 200
DELTA = 1.50
MAX_COVER = 0.70
SEED_NULL, SEED_SWAP = 462004, 462005
VARIANTS = [
    dict(name="S1990", cut="1990-01-01", half="2008-07-01", seed=462001, B=2000),
    dict(name="S1970", cut="1970-01-01", half="1998-01-01", seed=462002, B=2000),
]
A9_NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW",
            "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")
B458 = imp("e458d", E458 / "driver.py")


def universe(dates, r0):
    """e336 488개(불리언 동일 병합, 0일 제거) + e354 단위 마스크 가운데 새것."""
    M = F.e336_masks(dates)
    fam = {}
    seen = {}
    for k in sorted(M):
        m, f = M[k]
        if m.sum() == 0:
            continue
        key = np.packbits(m).tobytes()
        if key in seen:
            continue
        seen[key] = (k, m, f)
    U = {k: (m, f) for k, m, f in seen.values()}
    MU = F.unit_masks(dates, r0)
    for k in sorted(MU):
        m = MU[k]
        if m.sum() == 0:
            continue
        key = np.packbits(m).tobytes()
        if key in seen:
            continue
        seen[key] = (k, m, "UNIT")
        U[k] = (m, "UNIT")
    return U


def select(dates, r, U, cut):
    tr = np.ones(len(dates), bool) if cut is None else (dates < np.datetime64(cut, "D"))
    rows = []
    for name, (m, fam) in U.items():
        mt = m & tr
        n = int(mt.sum())
        if n < FLOOR:
            continue
        f = float(r[mt].mean() - r[tr & ~m].mean())
        rows.append((name, f, n, fam))
    rows.sort(key=lambda x: (-x[1], -x[2], x[0]))
    return rows, rows[:K]


def union_of(U, names, n):
    u = np.zeros(n, bool)
    for k in names:
        u |= U[k][0]
    return u


def episodes(U):
    return int(np.sum(U & ~np.r_[False, U[:-1]]))


def gross(r, U, rfb, cost=COST):
    expo = U.astype(float)
    add = np.diff(np.r_[0.0, expo])
    fee = np.where(add > 0, cost * np.clip(add, 0, 1), 0.0)
    return expo * r - fee + (1.0 - expo) * rfb, expo


def cagr(g, yrs):
    return float(np.exp(np.sum(g / 1e4) / yrs) - 1.0) if yrs > 0 else 0.0


def mdd(g):
    cum = np.exp(np.cumsum(g / 1e4))
    return float((cum / np.maximum.accumulate(cum) - 1.0).min())


def yrs_of(dates):
    d = np.asarray(dates[-1]) - np.asarray(dates[0])
    days = d.astype("timedelta64[D]").astype(int) if d.dtype.kind != "m" else d.astype(int)
    return float(days / 365.25)


def placebo_run(r_t, rfb_t, U_t, dates_t, B, seed, cost=COST):
    """위약 북 B회. 노출 일수 = |U_t|, 뽑는 곳 = U_t 밖 test 날."""
    out_idx = np.flatnonzero(~U_t)
    k = int(U_t.sum())
    rng = np.random.default_rng(seed)
    yrs = yrs_of(dates_t)
    cg = np.empty(B)
    masks = np.empty((B, len(U_t)), bool)
    for b in range(B):
        pick = rng.choice(out_idx, size=k, replace=False)
        pm = np.zeros(len(U_t), bool)
        pm[pick] = True
        masks[b] = pm
        g, _ = gross(r_t, pm, rfb_t, cost)
        cg[b] = cagr(g, yrs)
    return cg, masks


def half_split(dates_t, boundary):
    b = np.datetime64(boundary, "D")
    return dates_t < b, dates_t >= b


def half_f(r_t, rfb_t, U_t, dates_t, masks, h1, cdg):
    """반쪽 f: 각 반쪽 안에서 B와 위약 중앙 CAGR 차(%p)."""
    out = []
    for sel in (h1, ~h1):
        rt, rft, ut, dt = r_t[sel], rfb_t[sel], U_t[sel], dates_t[sel]
        yrs = yrs_of(dt)
        gb, _ = gross(rt, ut, rft)
        cb = cagr(gb, yrs)
        cps = np.empty(len(masks))
        for b in range(len(masks)):
            g, _ = gross(rt, masks[b][sel], rft)
            cps[b] = cagr(g, yrs)
        out.append((cb - np.median(cps)) * 100.0)
    return out


def run_variant(v, dates, r, rfb, U, extra=None):
    cut = np.datetime64(v["cut"], "D")
    rows, picks = select(dates, r, U, cut)
    names = [p[0] for p in picks]
    U_all = union_of(U, names, len(r))
    test = dates >= cut
    U_t = U_all[test]
    cov = U_t.sum() / test.sum()
    if len(picks) < K:
        return dict(name=v["name"], folded=f"train n>=200 마스크 {len(rows)}개 < 9")
    if cov > MAX_COVER:
        return dict(name=v["name"], folded=f"test 노출 {cov:.3f} > {MAX_COVER}")
    r_t, rfb_t, dates_t = r[test], rfb[test], dates[test]
    yrs = yrs_of(dates_t)
    g_b, expo = gross(r_t, U_t, rfb_t)
    cg_b = cagr(g_b, yrs)
    B = v["B"]
    cg_p, masks = placebo_run(r_t, rfb_t, U_t, dates_t, B, v["seed"])
    p = float(np.mean(cg_p >= cg_b))
    sd = float(cg_p.std(ddof=1)) * 100.0  # %p
    med = float(np.median(cg_p))
    f = (cg_b - med) * 100.0
    h1, _ = half_split(dates_t, v["half"])
    hf = half_f(r_t, rfb_t, U_t, dates_t, masks, h1, cg_b)
    res = dict(
        name=v["name"], cut=v["cut"], half=v["half"], B=B, seed=v["seed"],
        n_train=int((dates < cut).sum()), n_test=int(test.sum()),
        yrs=yrs, picks=[dict(name=p[0], f_train=p[1], n_train=p[2], family=p[3]) for p in picks],
        n_candidates=len(rows), exposure=float(cov), exposure_days=int(U_t.sum()),
        episodes=episodes(U_t),
        book_cagr=cg_b, book_mdd=mdd(g_b), bh_cagr=cagr(r_t, yrs),
        placebo_median=med * 100.0, placebo_q05=float(np.quantile(cg_p, .05)) * 100.0,
        placebo_q95=float(np.quantile(cg_p, .95)) * 100.0,
        f=f, p=p, sd=sd, mde=2.8 * sd, f_upper=f + 1.96 * sd,
        halves=[float(x) for x in hf],
    )
    if extra:
        # 강건성: top-K, 비용
        rob = {}
        for kk in (5, 15):
            nm = [p[0] for p in rows[:kk]]
            Uk = (union_of(U, nm, len(r)) & test)[test]
            if Uk.sum() / test.sum() > MAX_COVER:
                rob[f"top{kk}"] = None
                continue
            gk, _ = gross(r_t, Uk, rfb_t)
            ck = cagr(gk, yrs)
            cgp, _ = placebo_run(r_t, rfb_t, Uk, dates_t, 500, v["seed"] + 10 + kk)
            rob[f"top{kk}"] = dict(cagr=ck, f=(ck - float(np.median(cgp))) * 100.0,
                                   exposure=float(Uk.sum() / test.sum()))
        for cst in (0.0, 10.0):
            gc, _ = gross(r_t, U_t, rfb_t, cst)
            cc = cagr(gc, yrs)
            cgp, _ = placebo_run(r_t, rfb_t, U_t, dates_t, 500, v["seed"] + 20 + int(cst), cst)
            rob[f"cost{int(cst)}"] = dict(cagr=cc, f=(cc - float(np.median(cgp))) * 100.0)
        # 참고: 전 표본 규칙(표본 안 선택) 북의 test 구간
        rows_full, picks_full = select(dates, r, U, None)
        nf = [p[0] for p in picks_full]
        Uf = (union_of(U, nf, len(r)) & test)[test]
        if Uf.sum() / test.sum() > 0.45:
            rob["fullsample_rule"] = dict(picks=[p[0] for p in picks_full], skipped="노출 > 0.45")
            Uf = None
        if Uf is not None:
            gf, _ = gross(r_t, Uf, rfb_t)
            cgp, _ = placebo_run(r_t, rfb_t, Uf, dates_t, 500, v["seed"] + 30)
            rob["fullsample_rule"] = dict(
                picks=[p[0] for p in picks_full], cagr=cagr(gf, yrs),
                f=(cagr(gf, yrs) - float(np.median(cgp))) * 100.0,
                exposure=float(Uf.sum() / test.sum()))
        # 참고: A9 고정 9마스크의 같은 test 구간
        U9 = (union_of(U, [n for n in A9_NAMES if n in U], len(r)) & test)[test]
        if U9.sum() > 0 and U9.sum() / test.sum() <= MAX_COVER:
            g9, _ = gross(r_t, U9, rfb_t)
            c9 = cagr(g9, yrs)
            cgp, _ = placebo_run(r_t, rfb_t, U9, dates_t, 500, v["seed"] + 40)
            rob["A9_fixed"] = dict(cagr=c9, f=(c9 - float(np.median(cgp))) * 100.0,
                                   exposure=float(U9.sum() / test.sum()))
        res["robust"] = rob
    return res


def selftests(dates, r, rfb, U, res_list):
    st = {}
    out = []
    # (a) 누수: test 수익 난수화 뒤에도 선택이 같다
    ok = True
    for v in VARIANTS:
        r2 = r.copy()
        m = dates >= np.datetime64(v["cut"], "D")
        rng = np.random.default_rng(99)
        r2[m] = rng.normal(0, 100, size=int(m.sum()))
        _, p1 = select(dates, r, U, v["cut"])
        _, p2 = select(dates, r2, U, v["cut"])
        ok &= [x[0] for x in p1] == [x[0] for x in p2]
    st["a_leak"] = bool(ok)
    out.append(f"(a) 누수 검사: {'통과' if ok else '실패'}")
    # (b) 반쪽 배수 곱 항등
    worst = 0.0
    for v, res in zip(VARIANTS, res_list):
        if res.get("folded"):
            continue
        cut = np.datetime64(v["cut"], "D")
        test_ = dates >= cut
        U_t = (union_of(U, [p["name"] for p in res["picks"]], len(r)) & test_)[test_]
        g, _ = gross(r[test_], U_t, rfb[test_])
        h1, _ = half_split(dates[dates >= cut], v["half"])
        prod = np.exp(np.sum(g[h1] / 1e4)) * np.exp(np.sum(g[~h1] / 1e4))
        tot = np.exp(np.sum(g / 1e4))
        worst = max(worst, abs(prod / tot - 1.0))
    st["b_half_identity"] = float(worst)
    out.append(f"(b) 반쪽 배수 곱 상대오차 {worst:.2e}")
    # (c) 파이프라인: A9 CAGR = e461 9.786%
    d2, r2, m9, rfb2, sha2, miss2 = B458.build()
    U9 = B458.union(m9, A9_NAMES)
    g9, _ = B458.gross(r2, U9, rfb2)
    c9 = B458.cagr(g9, B458.years_of(d2))
    st["c_a9_cagr"] = float(c9)
    st["c_diff"] = float(abs(c9 - 0.09786))
    out.append(f"(c) A9 CAGR {c9*100:.3f}% (e461 9.786%) 차 {abs(c9-0.09786):.2e}")
    # (d) 주입: 선택 test 날 +100bp
    v = VARIANTS[0]
    res = res_list[0]
    if not res.get("folded"):
        cut = np.datetime64(v["cut"], "D")
        test = dates >= cut
        U_f = union_of(U, [p["name"] for p in res["picks"]], len(r)) & test
        U_t = U_f[test]
        r3 = r.copy()
        r3[U_f] += 100.0
        r_t, rfb_t, d_t = r3[test], rfb[test], dates[test]
        yrs = yrs_of(d_t)
        gb, _ = gross(r_t, U_t, rfb_t)
        cb = cagr(gb, yrs)
        cgp, _ = placebo_run(r_t, rfb_t, U_t, d_t, 200, 462003)
        f3 = (cb - float(np.median(cgp))) * 100.0
        p3 = float(np.mean(cgp >= cb))
        rise = f3 - res["f"]
        st["d_inject"] = dict(f=f3, rise=rise, p=p3)
        out.append(f"(d) 주입 f {f3:+.3f}%p 상승 {rise:+.3f}%p p {p3:.4f}")
    # (e) 귀무 보정: 무작위 9마스크 가짜 선택 20개
    rng = np.random.default_rng(SEED_NULL)
    names = sorted(U)
    ps = []
    tries = 0
    while len(ps) < 20 and tries < 200:
        tries += 1
        pick = list(rng.choice(names, size=K, replace=False))
        Uf = union_of(U, pick, len(r))
        test = dates >= np.datetime64("1990-01-01", "D")
        Ut = (Uf & test)[test]
        if Ut.sum() == 0 or Ut.sum() / test.sum() > 0.45:
            continue
        r_t, rfb_t, d_t = r[test], rfb[test], dates[test]
        yrs = yrs_of(d_t)
        gb, _ = gross(r_t, Ut, rfb_t)
        cb = cagr(gb, yrs)
        cgp, _ = placebo_run(r_t, rfb_t, Ut, d_t, 200, SEED_NULL + len(ps) + 1)
        ps.append(float(np.mean(cgp >= cb)))
    st["e_null_p_mean"] = float(np.mean(ps))
    st["e_null_p_range"] = [float(min(ps)), float(max(ps))]
    st["e_null_n"] = len(ps)
    out.append(f"(e) 귀무 p 평균 {np.mean(ps):.3f} (구간 {min(ps):.2f}~{max(ps):.2f}, n {len(ps)})")
    # (f) 시드 교체
    v2 = dict(VARIANTS[0])
    v2["seed"] = SEED_SWAP
    v2["B"] = 500
    res2 = run_variant(v2, dates, r, rfb, U, extra=None)
    same = (res2["p"] < 0.05) == (res_list[0]["p"] < 0.05)
    st["f_seed_swap"] = dict(p=res2["p"], same_judge=bool(same))
    out.append(f"(f) 시드 교체 p {res2['p']:.4f} 판정 {'같음' if same else '다름'}")
    # (g) 재현
    a1 = run_variant(dict(VARIANTS[0], B=200), dates, r, rfb, U, extra=None)
    a2 = run_variant(dict(VARIANTS[0], B=200), dates, r, rfb, U, extra=None)
    st["g_determinism"] = float(abs(a2["f"] - a1["f"]))
    out.append(f"(g) 같은 계산 두 번 f 차 {abs(a2['f']-a1['f']):.2e}")
    # (h) 위약 뽑기 수와 겹침
    worst2 = 0
    for v, res in zip(VARIANTS, res_list):
        if res.get("folded"):
            continue
        cut = np.datetime64(v["cut"], "D")
        test = dates >= cut
        U_t = (union_of(U, [p["name"] for p in res["picks"]], len(r)) & test)[test]
        cgp, masks = placebo_run(r[test], rfb[test], U_t, dates[test], 50, v["seed"] + 7)
        for b in range(masks.shape[0]):
            worst2 = max(worst2, abs(int(masks[b].sum()) - int(U_t.sum())))
            if int((masks[b] & U_t).sum()) != 0:
                worst2 = 999
    st["h_placebo"] = int(worst2)
    out.append(f"(h) 위약 일수 차·겹침 {worst2}")
    return st, out


def main():
    d_int, r, m, rfb, sha, miss = B458.build()
    U = universe(d_int, r * 1e-4)
    dates = d_int.astype("datetime64[D]")
    res_list = []
    for v in VARIANTS:
        res = run_variant(v, dates, r, rfb, U, extra=(v["name"] == "S1990"))
        print(json.dumps({k: val for k, val in res.items() if k not in ("robust",)}, ensure_ascii=False, default=float)[:1200])
        res_list.append(res)
    st, out = selftests(dates, r, rfb, U, res_list)
    print("\n".join(out))
    # Holm m=2
    ps = sorted([(res["p"], i) for i, res in enumerate(res_list) if not res.get("folded")])
    holm = {}
    m_ = len(ps)
    for rank, (p, i) in enumerate(ps):
        holm[i] = min(1.0, p * (m_ - rank))
    prev = 0.0
    for rank, (p, i) in enumerate(ps):
        holm[i] = max(prev, holm[i])
        prev = holm[i]
    for i, res in enumerate(res_list):
        if res.get("folded"):
            continue
        res["p_holm"] = float(holm.get(i, 1.0))
        ok = res["f"] >= DELTA and res["p_holm"] < .05 and min(res["halves"]) > 0
        bad = res["f"] <= 0.30 and res["f_upper"] < DELTA
        res["judge"] = "선택 규칙 표본 밖 유지" if ok else ("표본 밖 무너짐" if bad else "판별 불가")
    head = dict(
        experiment="e462_mask_selection_oos",
        universe=int(len(U)), delta=DELTA, K=K, floor=FLOOR,
        cost=COST, window=["1928-01-03", "2026-10-22"], n_days=int(len(dates)),
        rf_missing=miss, sp_sha256=sha,
        code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        selftest=st, selftest_out=out,
    )
    print(json.dumps({k: head[k] for k in ("universe", "rf_missing", "code_sha256")}, ensure_ascii=False, default=float))
    (D / "result.json").write_text(json.dumps(dict(head=head, variants=res_list), ensure_ascii=False, indent=1, default=float))
    (D / "run_out.txt").write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
