"""e459 — A9 현금형 북에서 마스크 9개 각각의 한계 기여. 사전등록 prereg.md §e459.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E458 = D.parent / "e458_phpre_book_marginal"

NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
SPLIT = "1977-07-01"
RECENT = "1990-01-01"
SEED_B, SEED_P, SEED_I, SEED_S = 459001, 459002, 459003, 459004
BT = 10000
DELTA = 0.20


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


E = imp("e458d", E458 / "driver.py")
build, union, gross = E.build, E.union, E.gross
cagr, mdd, episodes, years_of, boot_p = E.cagr, E.mdd, E.episodes, E.years_of, E.boot_p


def holm(ps):
    order = np.argsort(ps)
    out = np.empty(len(ps))
    run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i])
        out[i] = min(1.0, run)
    return out


def main(selftest=False):
    dates, r, m, rfb, sha, miss = build()
    n = len(r)
    yrs = years_of(dates)
    U9 = union(m, NAMES)
    g9, e9 = gross(r, U9, rfb)
    c9 = cagr(g9, yrs)
    s = np.datetime64(SPLIT, "D").astype(int)
    h1 = dates < s
    y1, y2 = years_of(dates[h1]), years_of(dates[~h1])
    rs = dates >= np.datetime64(RECENT, "D").astype(int)
    yrs_r = years_of(dates[rs])
    c9r = cagr(g9[rs], yrs_r)

    books = {}
    for k in NAMES:
        Uk = union(m, [o for o in NAMES if o != k])
        other = union(m, [o for o in NAMES if o != k])
        gk, ek = gross(r, Uk, rfb)
        only_k = U9 & ~Uk
        books[k] = dict(g=gk, U=Uk, only=only_k, cagr=cagr(gk, yrs),
                        n_only=int(only_k.sum()), n=int(Uk.sum()), expo=float(ek.mean()),
                        ep=episodes(Uk), ep9=episodes(U9))

    f = {k: (c9 - books[k]["cagr"]) * 100.0 for k in NAMES}

    if selftest:
        # 구조 항등만 본다. 주 결과(f)는 찍지 않는다.
        print("===== selftest (구조 항등만) =====")
        ok_all = True
        for k in NAMES:
            other = union(m, [o for o in NAMES if o != k])
            a = int(books[k]["only"].sum())
            b = int(U9.sum()) - int(other.sum())
            same = np.array_equal(books[k]["only"], m[k] & ~other)
            ok = bool(same and a == b)
            ok_all &= ok
            print("(a) %-10s only %5d  U9-|U| %5d  동일집합 %s  %s" % (k, a, b, same, ok))
        worst = 0.0
        for lab, g in [("A9", g9)] + [(k, books[k]["g"]) for k in NAMES]:
            mt = [float(np.exp(np.sum(g[sel].astype(float) / 1e4))) for sel in (h1, ~h1)]
            worst = max(worst, abs(mt[0] * mt[1] / np.exp(np.sum(g / 1e4)) - 1.0))
        print("(b) 반쪽 배수 곱 최대 상대오차 %.3e" % worst)
        print("OK" if (ok_all and worst < 1e-12) else "FAIL")
        return

    res_k = {}
    ps = []
    for k in NAMES:
        gk = books[k]["g"]
        p_b, se_b, _ = boot_p(g9, gk, yrs, B=BT, seed=SEED_B)
        mde = 2.8 * se_b
        f_h1 = (cagr(g9[h1], y1) - cagr(gk[h1], y1)) * 100.0
        f_h2 = (cagr(g9[~h1], y2) - cagr(gk[~h1], y2)) * 100.0
        f_r = (c9r - cagr(gk[rs], yrs_r)) * 100.0
        res_k[k] = dict(f=f[k], p_boot=p_b, se=se_b, mde=mde, f_h1=f_h1, f_h2=f_h2,
                        cagr=books[k]["cagr"] * 100, mdd=mdd(gk), n=books[k]["n"],
                        n_only=books[k]["n_only"], expo=books[k]["expo"],
                        ep=books[k]["ep"], rec_f=f_r, rec_cagr=cagr(gk[rs], yrs_r) * 100)
        ps.append(p_b)
    hp = holm(ps)
    for k, ph in zip(NAMES, hp):
        res_k[k]["p_holm"] = float(ph)

    # 판정
    for k in NAMES:
        d = res_k[k]
        if d["f"] >= DELTA and d["p_holm"] < 0.05 and d["f_h1"] > 0 and d["f_h2"] > 0:
            d["verdict"] = "기여 있음"
        elif d["f"] <= 0.05 and d["p_boot"] >= 0.05 and d["mde"] <= DELTA:
            d["verdict"] = "기여 없음"
        else:
            d["verdict"] = "판별 불가"

    # --- 자기검정
    checks = []
    idok = True
    for k in NAMES:
        other = union(m, [o for o in NAMES if o != k])
        idok &= bool(np.array_equal(books[k]["only"], m[k] & ~other)
                     and int(U9.sum()) - int(other.sum()) == int(books[k]["only"].sum()))
    checks.append(("(a) 한계일 항등 9개", idok, int(U9.sum())))
    worst = 0.0
    for g in [g9] + [books[k]["g"] for k in NAMES]:
        mt = [float(np.exp(np.sum(g[sel].astype(float) / 1e4))) for sel in (h1, ~h1)]
        worst = max(worst, abs(mt[0] * mt[1] / np.exp(np.sum(g / 1e4)) - 1.0))
    checks.append(("(b) 반쪽 배수 곱 항등 최대 상대오차 < 1e-12", bool(worst < 1e-12), worst))

    # (c) 주입: 각 마스크 고유일에 +100bp (고유일 100일 이상만)
    inj_ok, inj_n, inj = True, 0, {}
    for k in NAMES:
        if books[k]["n_only"] < 100:
            continue
        inj_n += 1
        ri = r.copy()
        ri[books[k]["only"]] += 100.0
        gi9, _ = gross(ri, U9, rfb)
        fi = (cagr(gi9, yrs) - books[k]["cagr"]) * 100.0
        pi, _, _ = boot_p(gi9, books[k]["g"], yrs, B=2000, seed=SEED_I)
        good = bool(fi - f[k] >= 0.25 and pi < 0.05)
        inj[k] = [round(fi, 4), pi]
        inj_ok &= good
    checks.append(("(c) 주입 +100bp 검출 (고유일 100일 이상 %d개 전부)" % inj_n, inj_ok, inj))

    # (d) 위약: 고유일 수만큼 마스크 밖 날을 무작위로 넣은 북
    rng = np.random.default_rng(SEED_P)
    cand = np.where(~U9)[0]
    plac = {}
    plac_ok = True
    for k in NAMES:
        gk = books[k]["g"]
        base = books[k]["cagr"]
        vals = np.empty(200)
        for b in range(200):
            idx = rng.choice(cand, books[k]["n_only"], replace=False)
            Up = books[k]["U"].copy()
            Up[idx] = True
            gp, _ = gross(r, Up, rfb)
            vals[b] = (cagr(gp, yrs) - base) * 100.0
        plac[k] = float(np.mean(vals >= f[k]))
        if f[k] >= DELTA:
            plac_ok &= bool(plac[k] <= 0.10)
    checks.append(("(d) 위약: f ≥ 0.20인 마스크는 관측 f 이상 비율 ≤ .10", plac_ok, plac))

    # (e) 시드 교체
    sig_same = True
    alt = {}
    for k in NAMES:
        p2, _, _ = boot_p(g9, books[k]["g"], yrs, B=BT, seed=SEED_S)
        alt[k] = p2
        sig_same &= bool((p2 < 0.05) == (res_k[k]["p_boot"] < 0.05))
    checks.append(("(e) 시드 교체 유의 판정 동일(9개)", sig_same,
                   {k: round(alt[k], 4) for k in NAMES}))

    # (f) 재실행 일치
    f2 = {k: (cagr(g9, yrs) - cagr(books[k]["g"], yrs)) * 100.0 for k in NAMES}
    same = all(abs(f2[k] - f[k]) < 1e-4 for k in NAMES)
    checks.append(("(f) 재실행 f 일치", same, round(max(abs(f2[k] - f[k]) for k in NAMES), 9)))

    # (g) 노출 항등
    expo_ok = all(abs((books[k]["expo"] * n) - books[k]["n"]) < 1e-6 for k in NAMES)
    checks.append(("(g) 노출 평균 × n == 마스크 일수", expo_ok, int(U9.sum())))

    # 요약
    n_ok = sum(1 for k in NAMES if res_k[k]["verdict"] == "기여 있음")
    n_no = sum(1 for k in NAMES if res_k[k]["verdict"] == "기여 없음")
    n_und = 9 - n_ok - n_no
    min_f = min(f.values())
    min_k = min(f, key=f.get)

    res = dict(experiment="e459_book_leave_one_out", end=E.END_LABEL, sp_sha=sha,
               n_days=n, years=yrs, cost_bp=E.COST, rf_missing=len(miss),
               U9_n=int(U9.sum()), U9_pct=100.0 * U9.sum() / n, cagr9=c9 * 100,
               mdd9=mdd(g9), episodes9=episodes(U9), expo9=float(e9.mean()),
               delta_star=DELTA, B=BT, block=63, holm_m=9,
               masks=res_k, placebo=plac, injection=inj,
               summary=dict(n_contrib=n_ok, n_none=n_no, n_undecided=n_und,
                            min_f=min_f, min_mask=min_k,
                            sum_f=float(sum(f.values()))),
               verdict_summary="%d개 기여 있음 / %d개 판별 불가 / %d개 기여 없음" % (n_ok, n_und, n_no),
               selftest=[(c[0], bool(c[1]), c[2]) for c in checks],
               code_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    (D / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=float),
                                   encoding="utf-8")
    for c in checks:
        print(c[0], c[1], c[2])
    print("A9 CAGR %.3f MDD %.4f n %d" % (c9 * 100, mdd(g9), int(U9.sum())))
    for k in NAMES:
        d = res_k[k]
        print("%-10s f %7.4f p %7.4f holm %7.4f mde %6.4f half %7.4f %7.4f only %5d cagr %7.3f | %s"
              % (k, d["f"], d["p_boot"], d["p_holm"], d["mde"], d["f_h1"], d["f_h2"],
                 d["n_only"], d["cagr"], d["verdict"]))
    print(res["verdict_summary"])


if __name__ == "__main__":
    main(selftest=sys.argv[1:] == ["selftest"])
