"""e458 — 현금형 계절성 북에서 휴장 전일 마스크의 한계 기여. 사전등록 prereg.md §e458.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E356 = D.parent / "e356_candidates_two_axes"
E365 = D.parent / "e365_cash_interest"
COST = 2.0
END_LABEL = "2026-10-22"
NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_B, SEED_P, SEED_I, SEED_S = 458001, 458002, 458003, 458004
EXPECT_ONLY = 314  # b2: 9마스크 북의 PH_PRE 고유일. e437의 286은 후보 44건 합집합 기준


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")
G = imp("e365d", E365 / "driver.py")


def build():
    dates, r0, sha = F.load_sp()
    r = r0 * 1e4
    MU = F.unit_masks(dates, r0)
    M36 = F.e336_masks(dates)
    x = dates.astype("datetime64[D]")
    mo = x.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (x - x.astype("datetime64[M]")).astype(int) + 1
    m = {
        "PH_PRE": MU["PH_PRE"],
        "T7": (mo == 7) & (dom <= 5),
        "SANTA": MU["SANTA"],
        "TOM": MU["TOM"],
        "WOM1xDOWF": M36["WOM1xDOWF"][0],
        "WOM1xDOWW": M36["WOM1xDOWW"][0],
        "WOM5xDOWW": M36["WOM5xDOWW"][0],
        "REBOUND": MU["REBOUND"],
        "FOMC": F.fomc_mask(dates),
    }
    rf = G.rf_table()
    rfb, miss = G.rf_daily(dates, rf)
    return dates, r, m, rfb, sha, miss


def union(m, keys):
    U = np.zeros(len(next(iter(m.values()))), bool)
    for k in keys:
        U |= m[k]
    return U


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


def years_of(dates):
    return float((dates[-1] - dates[0]) / 365.25)


def boot_p(g9, g8, yrs, B=10000, seed=SEED_B, block=63):
    """짝지은 블록 부트스트랩. 경로마다 두 북의 CAGR을 다시 만들어 차이 분포."""
    rng = np.random.default_rng(seed)
    n = len(g9)
    nb = int(np.ceil(n / block))
    diffs = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(np.arange(s, s + block) % n) for s in st])[:n]
        a = cagr(g9[idx], yrs)
        c = cagr(g8[idx], yrs)
        diffs[b] = (a - c) * 100.0
    p = float(np.mean(diffs <= 0.0))
    return p, float(diffs.std(ddof=1)), diffs


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build()
    n = len(r)
    U9 = union(m, NAMES)
    U8 = union(m, [k for k in NAMES if k != "PH_PRE"])
    only = U9 & ~U8
    yrs = years_of(dates)

    g9, e9 = gross(r, U9, rfb)
    g8, e8 = gross(r, U8, rfb)
    c9, c8 = cagr(g9, yrs), cagr(g8, yrs)
    f = (c9 - c8) * 100.0
    mdd9, mdd8 = mdd(g9), mdd(g8)
    ep9, ep8 = episodes(U9), episodes(U8)

    if selftest:
        print("n_only", int(only.sum()), "exp diff", float(e9.mean() - e8.mean()))
        print("f %.6f c9 %.6f c8 %.6f" % (f, c9, c8))
        return

    # --- 주 검정 부트스트랩
    p_b, se_b, _ = boot_p(g9, g8, yrs)
    mde = 2.8 * se_b
    # 시드 교체
    p_b2, _, _ = boot_p(g9, g8, yrs, seed=SEED_S)
    # 재실행 일치
    f_again = (cagr(g9, yrs) - cagr(g8, yrs)) * 100.0

    # --- 반쪽
    s = np.datetime64(SPLIT, "D").astype(int)
    h1 = dates < s
    h2 = ~h1
    f_h = {}
    for lab, sel in (("h1", h1), ("h2", h2)):
        y = years_of(dates[sel])
        f_h[lab] = (cagr(g9[sel], y) - cagr(g8[sel], y)) * 100.0
    # 반쪽 항등: 두 반쪽 배수 곱 = 전체 배수
    mult9 = [float(np.exp(np.sum(g9[s_].astype(float) / 1e4))) for s_ in (h1, h2)]
    mult8 = [float(np.exp(np.sum(g8[s_].astype(float) / 1e4))) for s_ in (h1, h2)]
    id9 = abs(mult9[0] * mult9[1] / np.exp(np.sum(g9 / 1e4)) - 1.0)
    id8 = abs(mult8[0] * mult8[1] / np.exp(np.sum(g8 / 1e4)) - 1.0)

    # --- 보조: 1990~
    rs = dates >= np.datetime64(RECENT, "D").astype(int)
    yrs_r = years_of(dates[rs])
    f_r = (cagr(g9[rs], yrs_r) - cagr(g8[rs], yrs_r)) * 100.0
    p_r, se_r, _ = boot_p(g9[rs], g8[rs], yrs_r, seed=SEED_B)
    mde_r = 2.8 * se_r

    # Holm m=2
    def holm(ps):
        order = np.argsort(ps)
        out = np.empty(len(ps))
        run = 0.0
        for rank, i in enumerate(order):
            run = max(run, (len(ps) - rank) * ps[i])
            out[i] = min(1.0, run)
        return out
    hp = holm([p_b, p_r])
    p_h_main, p_h_rec = float(hp[0]), float(hp[1])

    # --- 자기검정
    checks = []
    ph_only = m["PH_PRE"] & ~union(m, [k for k in NAMES if k != "PH_PRE"])
    checks.append(("(a) 노출 항등 노출차==314·PH_PRE 고유일과 동일", bool(int(only.sum()) == EXPECT_ONLY and np.array_equal(only, ph_only)
                        and int(only.sum()) == int(U9.sum()) - int(U8.sum())),
                   [int(only.sum()), int(ph_only.sum()), int(U9.sum()) - int(U8.sum())]))
    checks.append(("(b) 반쪽 배수 곱 항등(상대오차)", bool(id9 < 1e-12 and id8 < 1e-12), [id9, id8]))

    # 주입: 고유일에 +100bp
    ri = r.copy()
    ri[only] += 100.0
    gi9, _ = gross(ri, U9, rfb)
    f_inj = (cagr(gi9, yrs) - cagr(g8, yrs)) * 100.0
    p_inj, _, _ = boot_p(gi9, g8, yrs, seed=SEED_I)
    checks.append(("(c) 주입 +100bp 검출", bool(f_inj - f >= 0.25 and p_inj < 0.05), [round(f_inj, 4), p_inj]))

    # 위약: 마스크 밖 286일을 무작위로
    rng = np.random.default_rng(SEED_P)
    cand = np.where(~U9)[0]
    plac = np.empty(200)
    for b in range(200):
        idx = rng.choice(cand, int(only.sum()), replace=False)
        Up = U8.copy()
        Up[idx] = True
        gp, _ = gross(r, Up, rfb)
        plac[b] = (cagr(gp, yrs) - c8) * 100.0
    p_plac = float(np.mean(plac >= f))
    checks.append(("(d) 위약 314일: 관측 f 이상 비율 ≤ .10", bool(p_plac <= 0.10), p_plac))

    # (g) 마스크 n 항등
    n8_n = int(U8.sum())
    checks.append(("(g) U8 n == U9 n - 고유일", bool(n8_n == int(U9.sum()) - int(only.sum())),
                   [n8_n, int(U9.sum()), int(only.sum())]))
    checks.append(("(f) 재실행 f 일치", bool(abs(f_again - f) < 1e-4), round(f_again, 6)))

    # --- 판정
    if f >= 0.20 and p_h_main < 0.05 and f_h["h1"] > 0 and f_h["h2"] > 0:
        verdict = "기여 있음"
    elif f <= 0.05 and p_b >= 0.05 and mde <= 0.20:
        verdict = "기여 없음"
    else:
        verdict = "판별 불가"

    # --- 강건성 (§5)
    sens = {}
    for lab, c in (("cost0", 0.0), ("cost10", 10.0)):
        ga, _ = gross(r, U9, rfb, cost=c)
        gb, _ = gross(r, U8, rfb, cost=c)
        sens[lab] = dict(f=(cagr(ga, yrs) - cagr(gb, yrs)) * 100.0,
                         cagr9=cagr(ga, yrs) * 100, cagr8=cagr(gb, yrs) * 100)
    z = np.zeros(n)
    ga, _ = gross(r, U9, z)
    gb, _ = gross(r, U8, z)
    sens["rf0"] = dict(f=(cagr(ga, yrs) - cagr(gb, yrs)) * 100.0,
                       cagr9=cagr(ga, yrs) * 100, cagr8=cagr(gb, yrs) * 100,
                       a364_target=7.22)
    gu9, _ = gross(r, only, rfb)
    sens["only_days_book"] = dict(cagr=cagr(gu9, yrs) * 100, mdd=mdd(gu9),
                                  n=int(only.sum()), exposure_pct=100.0 * only.sum() / n)
    rr = dates >= np.datetime64("2010-01-01", "D").astype(int)
    sens["2010~"] = dict(f=(cagr(g9[rr], years_of(dates[rr])) - cagr(g8[rr], years_of(dates[rr]))) * 100.0,
                         cagr9=cagr(g9[rr], years_of(dates[rr])) * 100,
                         cagr8=cagr(g8[rr], years_of(dates[rr])) * 100,
                         n_only=int(only[rr].sum()))
    drop = {}
    for k in NAMES:
        Ud = union(m, [o for o in NAMES if o != k])
        gd, _ = gross(r, Ud, rfb)
        drop[k] = dict(cagr=cagr(gd, yrs) * 100, mdd=mdd(gd), f_vs_A9=(c9 - cagr(gd, yrs)) * 100.0)

    res = dict(experiment="e458_phpre_book_marginal", end=END_LABEL, sp_sha=sha,
               n_days=n, years=yrs, cost_bp=COST, rf_missing=len(miss),
               U9_n=int(U9.sum()), U8_n=int(U8.sum()), only_n=int(only.sum()),
               U9_pct=100.0 * U9.sum() / n, only_pct=100.0 * only.sum() / n,
               episodes9=ep9, episodes8=ep8, episodes_diff=ep9 - ep8,
               expo9=float(e9.mean()), expo8=float(e8.mean()),
               cagr9=float(c9), cagr8=float(c8), f=float(f),
               mdd9=mdd9, mdd8=mdd8, mdd_diff=float(mdd9 - mdd8),
               p_boot=p_b, se_boot=se_b, mde=mde, p_holm_main=p_h_main,
               f_h1=f_h["h1"], f_h2=f_h["h2"], mult9=mult9, mult8=mult8,
               p_boot_seed_alt=p_b2, rec=dict(cagr9=cagr(g9[rs], yrs_r), cagr8=cagr(g8[rs], yrs_r),
                                              f=f_r, p_boot=p_r, mde=mde_r, p_holm=p_h_rec,
                                              n_only=int(only[rs].sum())),
               verdict=verdict, selftest=checks, sens=sens, drop=drop,
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float), encoding="utf-8")
    for c in checks:
        print(c[0], c[1], c[2])
    print("f %.4f%%p cagr9 %.3f cagr8 %.3f mdd9 %.4f mdd8 %.4f p_b %.4f mde %.4f holm %.4f | rec f %.4f p %.4f mde %.4f holm %.4f | half %.4f %.4f | %s"
          % (f, c9 * 100, c8 * 100, mdd9, mdd8, p_b, mde, p_h_main, f_r, p_r, mde_r, p_h_rec,
             f_h["h1"], f_h["h2"], verdict))


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
