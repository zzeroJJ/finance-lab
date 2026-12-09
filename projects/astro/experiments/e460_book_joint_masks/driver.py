"""e460 — A9 현금형 북에서 e459가 '판별 불가'로 남긴 마스크 6개의 공동 기여. prereg.md §e460.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"

NAMES9 = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SIX = ["TOM", "WOM1xDOWW", "FOMC", "REBOUND", "WOM1xDOWF", "WOM5xDOWW"]
KEEP = [k for k in NAMES9 if k not in SIX]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_B, SEED_P, SEED_I, SEED_S = 460001, 460002, 460003, 460004
BT = 10000
DELTA = 1.20      # e459 개별 δ* 0.20 × 6
NOEFF = 0.30      # e459 개별 '기여 없음' 상한 0.05 × 6


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
build, union, gross, episodes = E.build, E.union, E.gross, E.episodes
cagr, mdd, years_of, boot_p = E.cagr, E.mdd, E.years_of, E.boot_p


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build()
    n = len(r)
    yrs = years_of(dates)
    U9 = union(m, NAMES9)
    U3 = union(m, KEEP)
    so = U9 & ~U3
    g9, e9 = gross(r, U9, rfb)
    g3, e3 = gross(r, U3, rfb)
    c9, c3 = cagr(g9, yrs), cagr(g3, yrs)
    f = (c9 - c3) * 100.0
    s = np.datetime64(SPLIT, "D").astype(int)
    h1 = dates < s
    y1, y2 = years_of(dates[h1]), years_of(dates[~h1])
    rs = dates >= np.datetime64(RECENT, "D").astype(int)
    yrs_r = years_of(dates[rs])

    if selftest:
        print("===== selftest (구조 항등 + 주입/위약, 주 결과 f는 (c)(d)에만) =====")
        checks = []
        ok_a = (np.array_equal(U3, U9 & ~so) and int(U3.sum()) + int(so.sum()) == int(U9.sum())
                and not bool((so & U3).any()))
        checks.append(("(a) A3·고유일 분할 항등", ok_a, [int(U3.sum()), int(so.sum()), int(U9.sum())]))
        worst = 0.0
        for g in (g9, g3):
            mt = [float(np.exp(np.sum(g[sel].astype(float) / 1e4))) for sel in (h1, ~h1)]
            worst = max(worst, abs(mt[0] * mt[1] / np.exp(np.sum(g / 1e4)) - 1.0))
        checks.append(("(b) 반쪽 배수 곱 항등 최대 상대오차 < 1e-12", bool(worst < 1e-12), worst))
        ri = r.copy()
        ri[so] += 100.0
        gi, _ = gross(ri, U9, rfb)
        fi = (cagr(gi, yrs) - c3) * 100.0
        pi, _, _ = boot_p(gi, g3, yrs, B=2000, seed=SEED_I)
        checks.append(("(c) 고유일 +100bp 주입 검출", bool(fi - f >= 0.25 and pi < 0.05),
                       [round(fi, 4), pi, round(fi - f, 4)]))
        rng = np.random.default_rng(SEED_P)
        cand = np.where(~U9)[0]
        vals = np.empty(200)
        for b in range(200):
            idx = rng.choice(cand, int(so.sum()), replace=False)
            Up = U3.copy()
            Up[idx] = True
            gp, _ = gross(r, Up, rfb)
            vals[b] = (cagr(gp, yrs) - c3) * 100.0
        ratio = float(np.mean(vals >= f))
        checks.append(("(d) 위약(같은 일수 무작위) f 이상 비율", ratio <= 0.10 if f >= DELTA else True,
                       [round(ratio, 3), round(float(vals.mean()), 4)]))
        for c in checks:
            print(c[0], c[1], c[2])
        print("OK" if all(c[1] for c in checks) else "FAIL")
        return

    p_b, se_b, diffs = boot_p(g9, g3, yrs, B=BT, seed=SEED_B)
    mde = 2.8 * se_b
    f_h1 = (cagr(g9[h1], y1) - cagr(g3[h1], y1)) * 100.0
    f_h2 = (cagr(g9[~h1], y2) - cagr(g3[~h1], y2)) * 100.0
    f_r = (cagr(g9[rs], yrs_r) - cagr(g3[rs], yrs_r)) * 100.0
    p2, se2, _ = boot_p(g9, g3, yrs, B=BT, seed=SEED_S)

    if f >= DELTA and p_b < 0.05 and f_h1 > 0 and f_h2 > 0:
        verdict = "기여 있음"
    elif f <= NOEFF and (f + 1.96 * se_b) < DELTA:
        verdict = "기여 없음"
    else:
        verdict = "판별 불가"

    # 민감도(등급에 안 씀)
    sens = {}
    for cost in (0.0, 10.0):
        ga, _ = gross(r, U9, rfb, cost=cost)
        gb, _ = gross(r, U3, rfb, cost=cost)
        sens["cost_%gbp" % int(cost)] = (cagr(ga, yrs) - cagr(gb, yrs)) * 100.0
    sens["sum_e459_point"] = 1.826  # e459 여섯 점값 합(0.663+0.441+0.254+0.252+0.114+0.106)

    checks = []
    checks.append(("(a) A3·고유일 분할 항등", bool(np.array_equal(U3, U9 & ~so)
                   and int(U3.sum()) + int(so.sum()) == int(U9.sum())), int(so.sum())))
    worst = 0.0
    for g in (g9, g3):
        mt = [float(np.exp(np.sum(g[sel].astype(float) / 1e4))) for sel in (h1, ~h1)]
        worst = max(worst, abs(mt[0] * mt[1] / np.exp(np.sum(g / 1e4)) - 1.0))
    checks.append(("(b) 반쪽 배수 곱 항등 최대 상대오차 < 1e-12", bool(worst < 1e-12), worst))
    ri = r.copy()
    ri[so] += 100.0
    gi, _ = gross(ri, U9, rfb)
    fi = (cagr(gi, yrs) - c3) * 100.0
    pi, _, _ = boot_p(gi, g3, yrs, B=2000, seed=SEED_I)
    checks.append(("(c) 고유일 +100bp 주입 (f +0.25%p 이상, p<.05)",
                   bool(fi - f >= 0.25 and pi < 0.05), [round(fi, 4), round(pi, 4)]))
    rng = np.random.default_rng(SEED_P)
    cand = np.where(~U9)[0]
    vals = np.empty(200)
    for b in range(200):
        idx = rng.choice(cand, int(so.sum()), replace=False)
        Up = U3.copy()
        Up[idx] = True
        gp, _ = gross(r, Up, rfb)
        vals[b] = (cagr(gp, yrs) - c3) * 100.0
    ratio = float(np.mean(vals >= f))
    checks.append(("(d) 위약 비율 (.10 이하, f ≥ 1.20일 때만 요구)", bool(f < DELTA or ratio <= 0.10),
                   [round(ratio, 3), round(float(vals.mean()), 4)]))
    checks.append(("(e) 시드 교체 유의 판정 동일(0.05 기준)",
                   bool((p2 < 0.05) == (p_b < 0.05)), [round(p_b, 4), round(p2, 4)]))
    f_again = (cagr(g9, yrs) - cagr(g3, yrs)) * 100.0
    checks.append(("(f) 재실행 f 일치", bool(abs(f_again - f) < 1e-4), round(abs(f_again - f), 9)))
    checks.append(("(g) 노출 평균 × n == 마스크 일수",
                   bool(abs(e9.mean() * n - U9.sum()) < 1e-6 and abs(e3.mean() * n - U3.sum()) < 1e-6),
                   [int(U9.sum()), int(U3.sum())]))

    res = dict(experiment="e460_book_joint_masks", end=E.END_LABEL, sp_sha=sha,
               n_days=n, years=yrs, cost_bp=E.COST, rf_missing=len(miss),
               masks_9=NAMES9, six=SIX, keep=KEEP,
               U9_n=int(U9.sum()), U3_n=int(U3.sum()), six_only_n=int(so.sum()),
               U9_pct=100.0 * U9.sum() / n, U3_pct=100.0 * U3.sum() / n,
               cagr9=c9 * 100, cagr3=c3 * 100, mdd9=mdd(g9), mdd3=mdd(g3),
               episodes9=episodes(U9), episodes3=episodes(U3),
               expo9=float(e9.mean()), expo3=float(e3.mean()),
               f=f, p_boot=p_b, p_holm=p_b, se=se_b, mde=mde,
               ci_upper=f + 1.96 * se_b, f_h1=f_h1, f_h2=f_h2,
               rec_f=f_r, rec_cagr9=cagr(g9[rs], yrs_r) * 100, rec_cagr3=cagr(g3[rs], yrs_r) * 100,
               delta_star=DELTA, noeff_bound=NOEFF, B=BT, block=63, holm_m=1,
               verdict=verdict, sens=sens,
               placebo_ratio=ratio, injection=[fi, pi],
               selftest=[(c[0], bool(c[1]), c[2]) for c in checks],
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float),
                                   encoding="utf-8")
    for c in checks:
        print(c[0], c[1], c[2])
    print("A9 %.3f%% /%.4f  A3 %.3f%% /%.4f  n9 %d n3 %d only6 %d"
          % (c9 * 100, mdd(g9), c3 * 100, mdd(g3), U9.sum(), U3.sum(), so.sum()))
    print("f_J %+.4f%%p  p %.4f  se %.4f  mde %.4f  ci_hi %.4f  half %+.4f/%+.4f rec %+.4f"
          % (f, p_b, se_b, mde, f + 1.96 * se_b, f_h1, f_h2, f_r))
    print("sens", {k: round(v, 4) for k, v in sens.items()})
    print("verdict:", verdict)


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
