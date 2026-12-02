"""e370 — 달력 노출과 같은 일수 무작위 노출의 판정. 사전등록 prereg.md §e370_calendar_randomization.

사용: python driver.py [selftest]
"""
import sys, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
RAW = D.parents[3] / "data" / "raw"
SP = RAW / "sp500_yahoo_1d_20261022.csv"
SP_SHA = "f682bf06d886cd1f1c986938a652ed10daac97bfb9abac6f1b5853d2e225f79b"
FOMC = RAW / "fomc_dates_1936_2026_20261119" / "fomc_dates.csv"
W1 = "2026-10-22"
COST = 2.0
B = 10_000
SEED = 370001
NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW", "REBOUND", "FOMC"]
EXPECT_N = {"PH_PRE": 575, "T7": 259, "SANTA": 517, "TOM": 3561, "WOM1xDOWF": 1121,
            "WOM1xDOWW": 1153, "WOM5xDOWW": 405, "REBOUND": 53, "FOMC": 955}


def load():
    assert hashlib.sha256(SP.read_bytes()).hexdigest() == SP_SHA, "SP hash"
    d = pd.read_csv(SP, parse_dates=["Date"]).sort_values("Date")
    d = d[d["Close"] > 0].drop_duplicates("Date")
    x = d["Date"].values.astype("datetime64[D]").astype("int64")
    l = np.log(d["Close"].values.astype(float))
    keep = x[1:] <= int(np.datetime64(W1, "D").astype(int))
    dd = x[1:][keep]
    r = np.diff(l)[keep]
    ok = np.abs(r) < 0.25
    return dd[ok], r[ok] * 1e4


def masks(dd, r):
    dd = np.asarray(dd).astype("datetime64[D]")
    mon = dd.astype("datetime64[M]")
    mi = mon.astype("int64") % 12 + 1
    dom = (dd - mon).astype("int64") + 1
    ddi = dd.astype("int64")
    dow = (ddi + 3) % 7
    wom = np.minimum((dom - 1) // 7 + 1, 5)
    out = {}
    gap = np.concatenate([[99], np.diff(ddi)])
    hol = gap >= 4
    idx = np.where(hol)[0]
    idx = idx[idx > 0] - 1
    out["PH_PRE"] = np.zeros(len(dd), bool)
    out["PH_PRE"][idx] = True
    out["T7"] = (mi == 7) & (dom <= 5)
    out["SANTA"] = ((mi == 12) & (dom >= 24)) | ((mi == 1) & (dom <= 2))
    lastday = np.zeros(len(dd), bool)
    lastday[-1] = True
    lastday[:-1] = mi[:-1] != mi[1:]
    out["TOM"] = lastday | (dom <= 3)
    out["WOM1xDOWF"] = (wom == 1) & (dow == 4)
    out["WOM1xDOWW"] = (wom == 1) & (dow == 2)
    out["WOM5xDOWW"] = (wom == 5) & (dow == 2)
    sd = pd.Series(r).rolling(60, min_periods=40).std().values
    out["REBOUND"] = np.concatenate([[False], (r[:-1] < -4 * sd[:-1])])
    t = pd.read_csv(FOMC)
    ds = set(int(np.datetime64(str(v), "D").astype(int)) for v in t["date"].astype(str))
    out["FOMC"] = np.array([x in ds for x in ddi])
    return out


def episodes(sel):
    return int(np.sum(sel & ~np.r_[False, sel[:-1]]))


def ret(sel, r, cost=COST):
    ep = episodes(sel)
    y = np.where(sel, r, 0.0)
    entry = sel & ~np.r_[False, sel[:-1]]
    y = y - cost * entry
    return float(y.sum()), ep


def cagr(total, n):
    return float(np.exp(252.0 * total / 1e4 / n) - 1.0)


def mdd_from_total_path(sels, r, chunk=400, cost=COST):
    """선택 행렬(리스트)에 대해 MDD를 청크로 계산."""
    out = []
    for s in sels:
        y = np.where(s, r, 0.0)
        entry = s & ~np.r_[False, s[:-1]]
        y = y - cost * entry
        eq = np.exp(np.cumsum(y / 1e4))
        peak = np.maximum.accumulate(eq)
        out.append(float((eq / peak - 1).min()))
    return out


def main():
    global SEED
    selftest = len(sys.argv) > 1 and sys.argv[1] == "selftest"
    if len(sys.argv) > 2:                     # §5(e) 시드 바꾼 두 번째 실행
        SEED = int(sys.argv[2])
    dd, r = load()
    n = len(dd)
    M = masks(dd, r)
    U = np.zeros(n, bool)
    for k in NAMES:
        U |= M[k]
    yU = np.where(U, r, 0.0)
    entry = U & ~np.r_[False, U[:-1]]
    yU = yU - COST * entry
    tA = cagr(yU.sum(), n)
    ex = U.mean()

    yrs = dd.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
    rng = np.random.default_rng(SEED)
    year_idx = []
    for y in np.unique(yrs):
        w = np.where(yrs == y)[0]
        k = int(U[w].sum())
        if k == 0:
            continue
        if k == len(w):
            year_idx.append((w, np.arange(len(w)), np.ones((len(w), B), bool)))
            continue
        order = rng.random((len(w), B)).argsort(axis=0)[:k]
        m = np.zeros((len(w), B), bool)
        np.put_along_axis(m, order, True, axis=0)
        year_idx.append((w, None, m))

    totals = np.zeros(B)
    eps = np.zeros(B, int)
    for w, _, m in year_idx:
        rw = r[w]
        totals += (m * rw[:, None]).sum(0)
        prev = np.vstack([np.zeros((1, B), bool), m[:-1]])
        eps += (m & ~prev).sum(0)
    totals = totals - COST * eps
    tR = np.exp(252.0 * totals / 1e4 / n) - 1.0

    p = (1.0 + float((tR >= tA).sum())) / (B + 1)
    if p < 0.01:
        judge = "채택"
    elif p >= 0.05:
        judge = "무작위와 구별 안 됨"
    else:
        judge = "판정 불가"

    # 창 반쪽(서술): 1928–1976, 1977–2026 같은 절차
    halves = {}
    for lab, lo, hi in [("1928-1976", 1928, 1976), ("1977-2026", 1977, 2026)]:
        m_ = (yrs >= lo) & (yrs <= hi)
        dd2, r2 = dd[m_], r[m_]
        U2 = U[m_]
        y2 = np.where(U2, r2, 0.0) - COST * (U2 & ~np.r_[False, U2[:-1]])
        t2 = cagr(y2.sum(), len(dd2))
        rng2 = np.random.default_rng(SEED + 1)
        tot = np.zeros(5000)
        ep2 = np.zeros(5000, int)
        y2y = dd2.astype("datetime64[D]").astype("datetime64[Y]").astype(int) + 1970
        for y in np.unique(y2y):
            w = np.where(y2y == y)[0]
            k = int(U2[w].sum())
            if k == 0:
                continue
            order = rng2.random((len(w), 5000)).argsort(axis=0)[:k]
            mm = np.zeros((len(w), 5000), bool)
            np.put_along_axis(mm, order, True, axis=0)
            tot += (mm * r2[w][:, None]).sum(0)
            prev = np.vstack([np.zeros((1, 5000), bool), mm[:-1]])
            ep2 += (mm & ~prev).sum(0)
        tot -= COST * ep2
        tt = np.exp(252.0 * tot / 1e4 / len(dd2)) - 1.0
        halves[lab] = dict(cagr=float(t2), p=float((1.0 + (tt >= t2).sum()) / 5001.0),
                           n_days=int(len(dd2)), exposure=float(U2.mean()))

    # MDD 서술: A와 무작위 400개
    sel400 = []
    rng3 = np.random.default_rng(SEED + 7)
    for _ in range(400):
        s = np.zeros(n, bool)
        for y in np.unique(yrs):
            w = np.where(yrs == y)[0]
            k = int(U[w].sum())
            if k:
                s[rng3.choice(w, size=k, replace=False)] = True
        sel400.append(s)
    mdds = mdd_from_total_path(sel400, r)
    a_mdd = mdd_from_total_path([U], r)[0]

    chk = {k: int(M[k].sum()) for k in NAMES}
    selfchecks = {
        "mask_n": chk,
        "mask_n_ok": all(chk[k] == EXPECT_N[k] for k in NAMES),
        "exposure": float(ex),
        "exposure_ok": bool(0.26 <= ex <= 0.27),
        "all_true_cagr": float(cagr(r.sum(), n)),
        "bh_close": bool(abs(cagr(r.sum(), n) - tA) > 0),
    }
    out = dict(
        selftest=bool(selftest), window=["1928-01-03", W1], n_days=int(n),
        exposure=float(ex), episodes=int(episodes(U)),
        A_cagr=float(tA), A_mdd=float(a_mdd),
        rand=dict(median=float(np.median(tR)), p95=float(np.percentile(tR, 95)),
                  p99=float(np.percentile(tR, 99)), max=float(tR.max()),
                  min=float(tR.min()), mdd_median=float(np.median(mdds)),
                  mdd_pctile_of_A=float((np.array(mdds) > a_mdd).mean())),
        p=float(p), judge=judge, B=int(B), seed=int(SEED),
        halves=halves, selfchecks=selfchecks,
    )
    print("노출 %.2f%%  에피소드 %d  A CAGR %.2f%%  MDD %.1f%%" % (100 * ex, episodes(U), 100 * tA, 100 * a_mdd))
    print("무작위 중앙 %.2f%% p95 %.2f%% p99 %.2f%% 최대 %.2f%%" % (
        100 * np.median(tR), 100 * np.percentile(tR, 95), 100 * np.percentile(tR, 99), 100 * tR.max()))
    print("무작위 MDD 중앙 %.1f%%, A보다 나은 비중 %.3f" % (100 * np.median(mdds), float((np.array(mdds) > a_mdd).mean())))
    print("p = %.6f  (B=%d)" % (p, B))
    print("반쪽:", {k: (round(100 * v["cagr"], 2), round(v["p"], 4)) for k, v in halves.items()})
    print("자기검정:", selfchecks)
    print("판정:", judge)
    tag = "" if SEED == 370001 else ("_seed%d" % SEED)
    (D / ("result%s.json" % tag)).write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
