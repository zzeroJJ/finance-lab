"""e526 — TOM과 겹치는 마스크(TOM 안 비중 30% 이상)를 빼면 북이 무너지는가.

사전등록: projects/astro/prereg.md §e526_tom_dedup
f = CAGR(A9) − CAGR(A4), %p/년. 둘 다 1배 노출·비마스크일 F-F RF·진입 왕복 2bp.
A9 = 9마스크 합집합(6,598일), A4 = TOM·SANTA·FOMC·REBOUND 합집합(4,785일).

사용: python driver.py [main|sens|selftest]
"""
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

D = Path(__file__).parent
ROOT = D.parents[3]
E458 = ROOT / "projects/astro/experiments/e458_phpre_book_marginal/driver.py"

A4 = ["TOM", "SANTA", "FOMC", "REBOUND"]
DROPPED = ["T7", "WOM1xDOWF", "WOM1xDOWW", "PH_PRE", "WOM5xDOWW"]
COST = 2.0
DELTA = 1.50
K_MDE, BLOCK, B_BOOT = 2.8, 252, 2000
SEED_B, SEED_S = 526001, 526002
START, END = "1928-01-03", "2026-10-22"
HALF = "1977-01-01"
RECENT = "1990-01-01"


def load():
    spec = importlib.util.spec_from_file_location("e458", E458)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    dates, r, m9, rfb, sha, miss = m.build()
    d = np.asarray(dates)
    if d.dtype.kind == "i":
        d = d.astype("datetime64[D]")
    return d, np.asarray(r, float), m9, np.asarray(rfb, float), sha


def union(m9, names):
    U = np.zeros(len(np.asarray(next(iter(m9.values())))), bool)
    for k in names:
        U |= np.asarray(m9[k], bool)
    return U


def gross(r, U, rfb, cost=COST):
    turn = np.abs(np.diff(np.r_[0.0, U.astype(float)]))
    return np.where(U, r, rfb) - cost * turn


def yrs(d):
    span = np.datetime64(d[-1], "D") - np.datetime64(d[0], "D")
    return span.astype("timedelta64[D]").astype(int) / 365.25


def cagr(g, Y):
    """Y = 연수(고정). 부트 재표집에서도 분모를 고정한다."""
    return (np.exp(np.sum(g / 1e4)) ** (1 / Y) - 1) * 100


def mdd(g):
    c = np.exp(np.cumsum(g / 1e4))
    return float((c / np.maximum.accumulate(c) - 1).min() * 100)


def turnover(U, d):
    return float(np.abs(np.diff(np.r_[0.0, U.astype(float)])).sum() / yrs(d))


def main(mode="main"):
    d, r, m9, rfb, sha = load()
    U9 = union(m9, list(m9.keys()))
    U4 = union(m9, A4)
    Y = yrs(d)
    g9, g4 = gross(r, U9, rfb), gross(r, U4, rfb)
    f = cagr(g9, Y) - cagr(g4, Y)

    n = len(r)
    nb = int(np.ceil(n / BLOCK))
    rng = np.random.default_rng(SEED_B)
    vals = []
    for _ in range(B_BOOT):
        st = rng.integers(0, nb, size=nb)
        idx = np.concatenate([np.arange(s * BLOCK, min(s * BLOCK + BLOCK, n)) for s in st])
        vals.append(cagr(g9[idx], Y) - cagr(g4[idx], Y))
    vals = np.array(vals)
    se = float(vals.std(ddof=1))
    p_boot = float((np.sum(np.abs(vals - f) >= abs(f)) + 1) / (len(vals) + 1))
    ci = [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))]

    h = d < np.datetime64(HALF)
    f1 = cagr(g9[h], yrs(d[h])) - cagr(g4[h], yrs(d[h]))
    f2 = cagr(g9[~h], yrs(d[~h])) - cagr(g4[~h], yrs(d[~h]))

    mde = K_MDE * se
    if f >= DELTA and p_boot < .05 and f1 > 0 and f2 > 0:
        verdict = "규칙 1 — 빼면 손해(1.5%p 이상)"
    elif abs(f) < DELTA and mde <= DELTA:
        verdict = "규칙 2 — 단순화해도 차이 없음"
    elif f <= -DELTA and p_boot < .05 and f1 < 0 and f2 < 0:
        verdict = "규칙 3 — 빼는 쪽이 낫다"
    else:
        verdict = "규칙 4 — 판별 불가"

    res = {"experiment": "e526_tom_dedup", "window": [START, END], "delta_star": DELTA,
           "cost_bp": COST, "dropped": DROPPED, "kept": A4,
           "n_days": int(n), "u9": int(U9.sum()), "u4": int(U4.sum()),
           "u4_share": round(float(U4.mean()), 4),
           "a9": {"cagr": round(float(cagr(g9, Y)), 4), "mdd": round(mdd(g9), 2),
                  "turnover": round(turnover(U9, d), 3)},
           "a4": {"cagr": round(float(cagr(g4, Y)), 4), "mdd": round(mdd(g4), 2),
                  "turnover": round(turnover(U4, d), 3)},
           "f": round(float(f), 4), "se": round(se, 4), "mde": round(mde, 4),
           "p_boot": p_boot, "ci95": [round(x, 4) for x in ci],
           "half1": round(float(f1), 4), "half2": round(float(f2), 4),
           "verdict": verdict, "sp_sha256": sha}
    if mode == "sens":
        rec = d >= np.datetime64(RECENT)
        out = {}
        for c in (0.0, 2.0, 5.0, 10.0):
            a = cagr(gross(r, U9, rfb, c), Y)
            b = cagr(gross(r, U4, rfb, c), Y)
            out[f"cost_{int(c)}bp"] = {"a9": round(float(a), 3), "a4": round(float(b), 3),
                                       "f": round(float(a - b), 3)}
        out["recent_1990"] = {"a9": round(float(cagr(g9[rec], yrs(d[rec]))), 3),
                              "a4": round(float(cagr(g4[rec], yrs(d[rec]))), 3),
                              "f": round(float(cagr(g9[rec], yrs(d[rec])) - cagr(g4[rec], yrs(d[rec]))), 3),
                              "a9_mdd": round(mdd(g9[rec]), 2), "a4_mdd": round(mdd(g4[rec]), 2)}
        # 마스크 하나씩 A4에 더해 보기(서술)
        add = {}
        for k in DROPPED:
            U = union(m9, A4 + [k])
            g = gross(r, U, rfb)
            add[k] = {"f_vs_a4": round(float(cagr(g, Y) - cagr(g4, Y)), 3),
                      "mdd": round(mdd(g), 2), "n_add": int((U & ~U4).sum())}
        out["add_back"] = add
        # A4의 평면 좌표(서술)
        f4 = float(r[U4].mean() - r[~U4].mean())
        sd4 = float(r[U4].std(ddof=1) / r[~U4].std(ddof=1))
        out["a4_panel_row"] = {"f": round(f4, 2), "sd_ratio": round(sd4, 3),
                               "win_diff_pp": round(float(100 * ((r[U4] > 0).mean() - (r[~U4] > 0).mean())), 2)}
        res["sens"] = out
    print(json.dumps(res, indent=1, ensure_ascii=False))
    if mode == "main":
        (D / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    d, r, m9, rfb, sha = load()
    U9 = union(m9, list(m9.keys()))
    U4 = union(m9, A4)
    out = {}
    out["a_u4_subset"] = bool((U4 & ~U9).sum() == 0)
    # (b) 손계산: 5일 장난감
    rr = np.array([10., 20., -5., 3., 7.]); UU = np.array([1, 1, 0, 0, 0], bool); rf0 = np.array([1., 2., 3., 4., 5.])
    g = gross(rr, UU, rf0, cost=0.0)
    out["b_hand"] = round(float(np.sum(g)), 6)
    out["b_pass"] = bool(abs(np.sum(g) - (10.0 + 20.0 + 3.0 + 4.0 + 5.0)) < 1e-9)
    g2 = gross(rr, np.r_[0, UU[:-1]], rf0, cost=2.0)
    out["b_cost"] = round(float(np.sum(g) - np.sum(g2)), 6)
    # (c) 노출 회계
    out["c_u4_rows"] = int(U4.sum())
    out["c_sum_kept"] = int(sum(int(np.asarray(m9[k], bool).sum()) for k in A4))
    out["c_pass"] = bool(out["c_u4_rows"] <= out["c_sum_kept"])
    # (d) 겹침 30% 필터 재확인
    TOM = np.asarray(m9["TOM"], bool)
    shares = {}
    for k in m9:
        v = np.asarray(m9[k], bool)
        shares[k] = round(float((v & TOM).sum() / max(v.sum(), 1)), 4)
    out["d_shares"] = shares
    out["d_pass"] = bool(all(shares[k] >= 0.30 for k in DROPPED) and all(shares[k] < 0.30 for k in A4 if k != "TOM"))
    # (e) 재실행 f 일치
    g9, g4 = gross(r, U9, rfb), gross(r, U4, rfb)
    Y = yrs(d)
    out["e_f"] = round(float(cagr(g9, Y) - cagr(g4, Y)), 6)
    out["e_f_again"] = round(float(cagr(g9, Y) - cagr(g4, Y)), 6)
    out["e_pass"] = bool(out["e_f"] == out["e_f_again"])
    print(json.dumps(out, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "main"
    if mode == "selftest":
        selftest()
    else:
        main(mode)
