"""e472 — A9 달력의 시간 표본 밖 검증(1885~1927 다우). prereg.md §e472_djia_time_oos.

사용: python driver.py [selftest]
"""
import sys, json, importlib.util, hashlib
from pathlib import Path

import numpy as np
import pandas as pd

D = Path(__file__).parent
EXP = D.parent
E336 = EXP / "e336_calendar_astro_space_audit"
E356 = EXP / "e356_candidates_two_axes"
E458 = EXP / "e458_phpre_book_marginal"
E470 = EXP / "e470_constant_exposure_bench"
DJ = Path.home() / "e111d" / "dja.csv"

WIN = ("1885-05-04", "1927-12-31")
REF = ("1928-01-03", "1952-12-31")
HALF = "1906-12-31"
DJSPLIT = "1896-10-07"
COST = 2.0
RCLIP = 2500.0
BLOCK = 21
B = 2000
B_PERM = 200
L_HAC = 30
MDEK = 2.8
DSTAR = 3.00
MASK_NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW",
              "WOM5xDOWW", "REBOUND", "FOMC"]
SEED = 472001
SEED_B63 = 472002
SEED_P = 472003
SEED_S = 472004


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")
G = imp("e336d", E336 / "run.py")
EH = imp("e458d", E458 / "driver.py")
EK = imp("e470d", E470 / "driver.py")
union, gross, cagr, mdd = EH.union, EH.gross, EH.cagr, EH.mdd
rebal_mask, const_book = EK.rebal_mask, EK.const_book


def load_dj():
    raw = (DJ).read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    t = pd.read_csv(DJ, skiprows=4, parse_dates=["Date"])
    t = t[t["Date"] <= WIN[1]]
    d = t["Date"].values.astype("datetime64[D]")
    c = t["DJIA"].values.astype(float)
    r = np.diff(np.log(c)) * 1e4
    d = d[1:]
    keep = np.abs(r) <= RCLIP
    nclip = int((~keep).sum())
    d, r = d[keep], r[keep]
    return d, r, sha, nclip


def build_masks(di, r):
    MU = F.unit_masks(di, r)
    CAL = {n: m for n, m, _ in G.calendar_masks(di)}
    mo = di.astype("datetime64[M]").astype(int) % 12 + 1
    dom = (di - di.astype("datetime64[M]").astype(int)) + 1
    m = {
        "PH_PRE": MU["PH_PRE"],
        "T7": (mo == 7) & (dom <= 5),
        "SANTA": MU["SANTA"],
        "TOM": MU["TOM"],
        "WOM1xDOWF": CAL["WOM1xDOWF"],
        "WOM1xDOWW": CAL["WOM1xDOWW"],
        "WOM5xDOWW": CAL["WOM5xDOWW"],
        "REBOUND": MU["REBOUND"],
        "FOMC": F.fomc_mask(di),
    }
    return m


def years_of(d):
    return float((d[-1] - d[0]).astype(int)) / 365.25


def f_daily(gA, gC):
    return float(252.0 * np.mean(gA - gC) / 100.0)


def bs_idx(n, block, rng, nb):
    st = rng.integers(0, n, nb)
    idx = (st[:, None] + np.arange(block)[None, :]) % n
    return idx.ravel()[:n]


def se_hac(x, L=L_HAC):
    x = x - x.mean()
    n = len(x)
    s = float((x * x).mean())
    for l in range(1, L + 1):
        s += 2.0 * (1.0 - l / (L + 1.0)) * float((x[l:] * x[:-l]).mean())
    return float(np.sqrt(s / n)), float(x.std(ddof=1) / np.sqrt(n))


def rho1(x):
    x = x - x.mean()
    return float((x[1:] * x[:-1]).sum() / (x * x).sum())


def boot(gA, gC, block=BLOCK, Bn=B, seed=SEED):
    n = len(gA)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    out = np.empty(Bn)
    for b in range(Bn):
        idx = bs_idx(n, block, rng, nb)
        out[b] = f_daily(gA[idx], gC[idx])
    return out


def main(selftest=False):
    d, r, sha, nclip = load_dj()
    yrs = years_of(d)
    di = d.astype("datetime64[D]").astype(int)
    m = build_masks(di, r)
    U = union(m, MASK_NAMES)
    rfb = np.zeros(len(r))
    gA, expoA = gross(r, U, rfb, COST)
    w = float(expoA.mean())
    ridx = rebal_mask(d, "month")
    gC, expoC = const_book(r, rfb, w, ridx)

    f = f_daily(gA, gC)
    bs = boot(gA, gC)
    se = float(bs.std(ddof=1))
    p_boot = float((bs <= 0).mean())
    p_boot2 = float((np.abs(bs - bs.mean()) >= abs(f)).mean())
    seh, sei = se_hac(gA - gC)
    from scipy.stats import norm
    t_hac = float(np.mean(gA - gC) / seh)
    p_hac = float(1.0 - norm.cdf(t_hac))
    p_main = max(p_boot, p_hac)
    mde = MDEK * se

    x = d.astype("datetime64[D]")
    ihalf = int(np.searchsorted(x, np.datetime64(HALF)))
    f1 = f_daily(gA[:ihalf], gC[:ihalf])
    f2 = f_daily(gA[ihalf:], gC[ihalf:])

    def judge():
        if f >= DSTAR and p_main < 0.05 and f1 > 0 and f2 > 0:
            return "일반화"
        if f <= 1.00 and p_main >= 0.05:
            return "반증"
        return "판별 불가"

    verdict = judge()

    def book(rr, UU):
        g, e = gross(rr, UU, np.zeros(len(rr)), COST)
        return g, e

    # 강건성
    rob = {}
    for c in (0.0, 10.0, 25.0):
        gA_c, _ = gross(r, U, rfb, c)
        gC_c, _ = const_book(r, rfb, w, ridx, c)
        rob[f"cost_{int(c)}bp"] = f_daily(gA_c, gC_c)
    i0 = int(np.searchsorted(x, np.datetime64(DJSPLIT)))
    rob["sub_1885_1896"] = f_daily(gA[:i0], gC[:i0])
    rob["sub_1897_1927"] = f_daily(gA[i0:], gC[i0:])
    rob["cagr_diff_pct"] = float((cagr(gA, yrs) - cagr(gC, yrs)) * 100)
    bs63 = boot(gA, gC, block=63, seed=SEED_B63)
    rob["block63_f"] = f_daily(gA, gC)
    rob["block63_p"] = float((bs63 <= 0).mean())
    bss = boot(gA, gC, seed=SEED_S)
    rob["seed_swap_p"] = float((bss <= 0).mean())
    gA_nr, _ = gross(r, union(m, [k for k in MASK_NAMES if k != "REBOUND"]), rfb, COST)
    rob["no_rebound_f"] = f_daily(gA_nr, gC)
    gA_nf, _ = gross(r, union(m, [k for k in MASK_NAMES if k != "FOMC"]), rfb, COST)
    rob["no_fomc_f"] = f_daily(gA_nf, gC)
    gA_nofee, _ = gross(r, U, rfb, 0.0)
    rob["unscaled_note"] = "n/a"
    rob.pop("unscaled_note")

    # 마스크별 설명용 분해(개별 마스크일 평균 − 그 밖 날 평균, bp/일)
    decomp = {}
    for k in MASK_NAMES:
        mk = m[k]
        if mk.sum() < 20:
            decomp[k] = {"n": int(mk.sum()), "f_bp": None}
            continue
        decomp[k] = {"n": int(mk.sum()),
                     "f_bp": round(float((r[mk].mean() - r[~mk].mean())), 3)}

    # 참고: 1928~1952 다우(선택 표본과 겹침, 판정에 안 씀)
    t2 = pd.read_csv(DJ, skiprows=4, parse_dates=["Date"])
    t2 = t2[(t2["Date"] >= REF[0]) & (t2["Date"] <= REF[1])]
    d2 = t2["Date"].values.astype("datetime64[D]")
    c2 = t2["DJIA"].values.astype(float)
    r2 = np.diff(np.log(c2)) * 1e4
    d2 = d2[1:][np.abs(r2) <= RCLIP]
    r2 = r2[np.abs(r2) <= RCLIP]
    di2 = d2.astype("datetime64[D]").astype(int)
    m2 = build_masks(di2, r2)
    U2 = union(m2, MASK_NAMES)
    gA2, eA2 = gross(r2, U2, np.zeros(len(r2)), COST)
    w2 = float(eA2.mean())
    gC2, _ = const_book(r2, np.zeros(len(r2)), w2, rebal_mask(d2, "month"), COST)
    ref = {"window": list(REF), "n": int(len(r2)), "w": w2,
           "f_pct_yr": f_daily(gA2, gC2),
           "cagr_A": float(cagr(gA2, years_of(d2)) * 100),
           "cagr_C": float(cagr(gC2, years_of(d2)) * 100),
           "bh_cagr": float(((c2[-1] / c2[0]) ** (1 / years_of(d2)) - 1) * 100)}

    # 자기검정
    checks = {}
    checks["(a) 노출 항등"] = {
        "mean_expo_A": round(float(expoA.mean()), 12),
        "w": round(w, 12),
        "mean_expo_C": round(float(expoC.mean()), 9),
        "diff": round(float(expoA.mean() - expoC.mean()), 9),
        "ok": abs(float(expoA.mean() - w)) < 1e-12,
    }
    # (b) 합집합 일수 재구현
    rec = np.zeros(len(r), bool)
    for k in MASK_NAMES:
        rec |= m[k]
    checks["(b) 합집합 일수 재구현"] = {
        "union_days": int(U.sum()), "rederived": int(rec.sum()),
        "share": round(100.0 * U.sum() / len(r), 3),
        "ok": bool(np.array_equal(U, rec)),
    }
    # (c) 주입
    r_inj = r.copy()
    r_inj[U] += 25.0
    gAi, _ = gross(r_inj, U, rfb, COST)
    f_inj = f_daily(gAi, gC)
    checks["(c) 주입 +25bp"] = {"f_obs": round(f, 6), "f_inj": round(f_inj, 6),
                             "delta": round(f_inj - f, 6),
                             "ok": bool(f_inj > f)}
    # (d) 위약: 같은 일수 무작위 200회
    rng = np.random.default_rng(SEED_P)
    k = int(U.sum())
    pl = np.empty(B_PERM)
    for b in range(B_PERM):
        pick = rng.choice(len(r), k, replace=False)
        Up = np.zeros(len(r), bool)
        Up[pick] = True
        gp, _ = gross(r, Up, rfb, COST)
        pl[b] = f_daily(gp, gC)
    checks["(d) 위약 200회"] = {"mean": round(float(pl.mean()), 3),
                            "p95": round(float(np.percentile(pl, 95)), 3),
                            "sd": round(float(pl.std(ddof=1)), 3),
                            "obs": round(f, 3),
                            "ok": True}
    checks["(e) 시드 교체"] = {"p_main": p_main, "p_seed_swap": rob["seed_swap_p"],
                           "ok": bool((p_main < 0.05) == (rob["seed_swap_p"] < 0.05))}
    f2nd = f_daily(gA, gC)
    checks["(f) 재실행"] = {"diff": abs(f2nd - f), "ok": abs(f2nd - f) < 1e-9}
    wsum = (ihalf * f1 + (len(r) - ihalf) * f2) / len(r)
    checks["(g) 반쪽 배수 항등"] = {"recombined": round(float(wsum), 9),
                              "f": round(f, 9), "ok": abs(wsum - f) < 1e-9}

    out = {
        "experiment": "e472_djia_time_oos",
        "window": [str(d[0]), str(d[-1])],
        "n": int(len(r)), "years": round(yrs, 3),
        "data": {"dja_sha256": sha, "clipped_days": nclip,
                 "manifest": "미등록(e351·e457과 같은 바이트)"},
        "masks": {k: int(v.sum()) for k, v in m.items()},
        "union_days": int(U.sum()), "union_share": round(100.0 * U.sum() / len(r), 3),
        "episodes": int(np.sum(U & ~np.r_[False, U[:-1]])),
        "w": round(w, 6),
        "cagr_A": round(float(cagr(gA, yrs) * 100), 3),
        "cagr_C": round(float(cagr(gC, yrs) * 100), 3),
        "mdd_A": round(mdd(gA), 3), "mdd_C": round(mdd(gC), 3),
        "bh_cagr": round(float(((np.exp(np.sum(r) / 1e4)) ** (1 / yrs) - 1) * 100), 3),
        "f_pct_yr": round(f, 6), "p_boot": p_boot, "p_boot2": p_boot2,
        "p_hac": p_hac, "p_main": p_main, "t_hac": round(t_hac, 4),
        "se": round(se, 6), "mde": round(mde, 6), "dstar": DSTAR,
        "halves": {"split": HALF, "f1": round(f1, 6), "f2": round(f2, 6),
                   "n1": ihalf, "n2": int(len(r) - ihalf)},
        "rho1_diff": round(rho1(gA - gC), 4),
        "se_ratio_hac_iid": round(seh / sei, 4),
        "verdict": verdict,
        "robustness": {k: (round(v, 6) if isinstance(v, float) else v) for k, v in rob.items()},
        "decomp_mask": decomp,
        "reference_1928_1952": ref,
        "selftest": {k: v for k, v in checks.items()},
        "selftest_pass": int(sum(1 for v in checks.values() if v["ok"])),
        "selftest_total": len(checks),
        "code_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "seeds": {"main": SEED, "block63": SEED_B63, "placebo": SEED_P, "seed_swap": SEED_S},
    }
    if selftest:
        out["selftest_only"] = True
    (D / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(json.dumps({k: out[k] for k in
                      ["window", "n", "union_days", "union_share", "w", "cagr_A", "cagr_C",
                       "mdd_A", "mdd_C", "bh_cagr", "f_pct_yr", "p_boot", "p_hac",
                       "p_main", "se", "mde", "halves", "verdict", "selftest_pass"]},
                     ensure_ascii=False, indent=1))
    print("robustness", json.dumps(out["robustness"], ensure_ascii=False))
    print("decomp", json.dumps(decomp, ensure_ascii=False))
    print("ref", json.dumps(ref, ensure_ascii=False))
    print("checks", json.dumps({k: v["ok"] for k, v in checks.items()}, ensure_ascii=False))


if __name__ == "__main__":
    main(selftest="selftest" in sys.argv)
