"""e465 — 천문 후보를 뺀 재선택 규칙의 표본 밖 성과. 사전등록 prereg.md §e465.

e464와 같은 워크포워드(매년 1월 1일 train f 상위 9개)를 쓰되, 후보 집합에서
천문 가족(A-DECAN·A-MOONPH·A-SIGN·A-ASPECT·A-RETRO)을 뺀다. 달리 말해
e464 북에서 천문 마스크가 차지하던 슬롯(33개 픽 중 83회 = 25%)을 달력 마스크가
대신 갖는다. 노출 1배, 비마스크일은 무위험, 진입당 왕복 2bp.

사용: python driver.py
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E356 = D.parent / "e356_candidates_two_axes"
E458 = D.parent / "e458_phpre_book_marginal"
E464 = D.parent / "e464_rolling_reselect"
COST = 2.0
K = 9
FLOOR = 200
DELTA = 1.50
MAX_COVER = 0.50
Y0, Y1 = 1990, 2026
HALF = "2008-01-01"
SEED_B, SEED_I, SEED_N, SEED_S = 465001, 465002, 465003, 465004
ASTRO_FAM = {"A-DECAN", "A-MOONPH", "A-SIGN", "A-ASPECT", "A-RETRO"}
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
    """e462·e464과 같은 후보 집합: e336 488개(동일 마스크 병합, 0일 제거) + e354 단위 마스크."""
    M = F.e336_masks(dates)
    seen = {}
    for k in sorted(M):
        m, fam = M[k]
        if m.sum() == 0:
            continue
        key = np.packbits(m).tobytes()
        if key in seen:
            continue
        seen[key] = (k, m, fam)
    U = {k: (m, fam) for k, m, fam in seen.values()}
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


def pool_names(U):
    """천문 가족을 뺀 후보 이름 목록. 이 실험의 유일한 설계 차이다."""
    return sorted(n for n in U if U[n][1] not in ASTRO_FAM)


def prep(names, M, r):
    """누적합으로 어느 해든 O(1)로 train f를 낸다."""
    cumr = np.concatenate([np.zeros((len(names), 1)), np.cumsum(M * r, axis=1)], axis=1)
    cann = np.concatenate([np.zeros((len(names), 1), np.int64),
                           np.cumsum(M, axis=1, dtype=np.int64)], axis=1)
    Stot = np.concatenate([[0.0], np.cumsum(r)])
    return cumr, cann, Stot


def select_at(t0, names, cumr, cann, Stot):
    """t0 이전 날짜만 쓴 train f 상위 K. 반환 (픽 리스트, 후보 수)."""
    n = cann[:, t0].astype(float)
    sr = cumr[:, t0]
    S = Stot[t0]
    with np.errstate(divide="ignore", invalid="ignore"):
        f = sr / n - (S - sr) / (t0 - n)
    ok = (n >= FLOOR) & np.isfinite(f)
    idx = np.flatnonzero(ok)
    order = sorted(idx, key=lambda i: (-f[i], -n[i], names[i]))
    picks = [(names[i], float(f[i]), int(n[i])) for i in order[:K]]
    return picks, int(ok.sum())


def year_bounds(dates, y0, y1):
    yr = dates.astype("datetime64[Y]").astype(int) + 1970
    idx = {}
    for y in range(y0, y1 + 1):
        w = np.flatnonzero(yr == y)
        if len(w):
            idx[y] = (int(w[0]), int(w[-1]) + 1)
    return idx, yr


def build_book(dates, r, U, names, M, cumr, cann, Stot, yb, start_idx, sel_override=None):
    """매년 재선택한 워크포워드 북. sel_override 있으면 그 선택을 쓴다."""
    N = len(dates)
    Ub = np.zeros(N, bool)
    picks_by_year = {}
    for y, (a, b) in yb.items():
        if a < start_idx:
            continue
        if sel_override is not None:
            names_pick = list(sel_override[y])
        else:
            picks, _ = select_at(a, names, cumr, cann, Stot)
            names_pick = [p[0] for p in picks]
        picks_by_year[y] = list(names_pick)
        if not names_pick:
            continue
        rows = [names.index(nm) for nm in names_pick if nm in U]
        if rows:
            Ub[a:b] = M[rows, a:b].any(axis=0)
    return Ub, picks_by_year


def episodes(U):
    return int(np.sum(U & ~np.r_[False, U[:-1]]))


def cagr(g, yrs):
    return float(np.exp(np.sum(g / 1e4) / yrs) - 1.0) if yrs > 0 else 0.0


def mdd(g):
    cum = np.exp(np.cumsum(g / 1e4))
    return float((cum / np.maximum.accumulate(cum) - 1.0).min())


def yrs_of(dates):
    span = dates[-1] - dates[0]
    days = span.astype("timedelta64[D]").astype(int) if date_like(dates) else span
    return float(days / 365.25)


def date_like(dates):
    return np.asarray(dates).dtype.kind == "M"


def main():
    dates, r, m9, rfb, sha, miss = B458.build()
    r0 = r / 1e4
    U = universe(dates, r0)
    dates = dates.astype("datetime64[D]")
    names = pool_names(U)
    n_astro = sum(1 for n in U if U[n][1] in ASTRO_FAM)
    M = np.stack([U[n][0] for n in names])
    cumr, cann, Stot = prep(names, M, r)

    start = np.datetime64(f"{Y0}-01-01", "D")
    win = dates >= start
    start_idx = int(np.flatnonzero(win)[0])
    yb, yr = year_bounds(dates, Y0, Y1)

    Ub, picks_by_year = build_book(dates, r, U, names, M, cumr, cann, Stot, yb, start_idx)
    N = len(dates)
    expo_all = float(Ub[win].sum() / win.sum())
    fold = None
    if expo_all > MAX_COVER:
        fold = f"노출 {expo_all:.3f} > {MAX_COVER}"
    if any(len(v) < K for v in picks_by_year.values()):
        fold = "train n>=200 비천문 후보가 9개 미만인 해가 있다"
    astro_in_book = sorted({n for v in picks_by_year.values() for n in v if U[n][1] in ASTRO_FAM})

    d_w, r_w, rfb_w, u_w = dates[win], r[win], rfb[win], Ub[win]
    yrs = yrs_of(d_w)
    g_b, expo = B458.gross(r_w, u_w, rfb_w, COST)
    cg_b = cagr(g_b, yrs)

    # 위약: 해마다 같은 노출 일수를 그 해 북 밖 날에서 뽑는다
    B = 2000
    rng = np.random.default_rng(SEED_B)
    cg_p = np.empty(B)
    h1 = d_w < np.datetime64(HALF, "D")
    yrs_h = [yrs_of(d_w[h1]), yrs_of(d_w[~h1])]
    yr_win = yr[win]
    outs_by_year = {y: np.flatnonzero((yr_win == y) & ~u_w) for y in yb}
    book_by_year = {y: int(((yr_win == y) & u_w).sum()) for y in yb}
    yr_cg_b = {y: float(np.sum(g_b[yr_win == y] / 1e4)) for y in yb}
    yr_draw = np.empty((B, len(yb)))
    cg_h = np.empty((B, 2))

    for b in range(B):
        pm = np.zeros(len(d_w), bool)
        for y in yb:
            k = book_by_year[y]
            if k == 0:
                continue
            pm[rng.choice(outs_by_year[y], size=k, replace=False)] = True
        g, _ = B458.gross(r_w, pm, rfb_w, COST)
        cg_p[b] = cagr(g, yrs)
        cg_h[b, 0] = cagr(g[h1], yrs_h[0])
        cg_h[b, 1] = cagr(g[~h1], yrs_h[1])
        for j, y in enumerate(yb):
            yr_draw[b, j] = float(np.sum(g[yr_win == y] / 1e4))
    med = float(np.median(cg_p))
    f = (cg_b - med) * 100.0
    p = float(np.mean(cg_p >= cg_b))
    sd = float(cg_p.std(ddof=1)) * 100.0
    mde = 2.8 * sd

    halves = [cagr(g_b[h1], yrs_h[0]), cagr(g_b[~h1], yrs_h[1])]
    half_f = [(halves[i] - float(np.median(cg_h[:, i]))) * 100.0 for i in range(2)]
    hit = float(np.mean([yr_cg_b[y] > float(np.median(yr_draw[:, j])) for j, y in enumerate(yb)]))

    churn = []
    ys = sorted(picks_by_year)
    for a_, b_ in zip(ys, ys[1:]):
        churn.append(len(set(picks_by_year[a_]) - set(picks_by_year[b_])))

    # 참고 1: e464 전 후보(천문 포함) 북의 같은 창 값
    a9 = None
    ref464 = None
    p464 = E464 / "result.json"
    if p464.exists():
        d464 = json.loads(p464.read_text())
        ref464 = dict(f=d464.get("f"), p=d464.get("p"), cagr=d464.get("book_cagr"),
                      mdd=d464.get("book_mdd"), exposure=d464.get("exposure"),
                      placebo_median=d464.get("placebo_median"), mde=d464.get("mde"),
                      picks_astro=sum(1 for v in d464.get("picks_by_year", {}).values()
                                      for n in v if n.startswith(("DECAN-", "MOONPH-", "SIGN-", "ASP-", "RETRO-"))))
    # 참고 2: A9 고정 북, 같은 창
    if isinstance(m9, dict):
        u9_w = B458.union(m9, A9_NAMES)[win]
    else:
        u9_w = np.zeros(win.sum(), bool)
        for nm in A9_NAMES:
            if nm in U:
                u9_w |= U[nm][0][win]
    g9, expo9 = B458.gross(r_w, u9_w, rfb_w, COST)
    c9 = cagr(g9, yrs)
    rng = np.random.default_rng(SEED_B + 40)
    cg9 = np.empty(B)
    pool9 = np.flatnonzero(~u9_w)
    k9 = int(u9_w.sum())
    for b in range(B):
        pm = np.zeros(len(d_w), bool)
        pm[rng.choice(pool9, size=k9, replace=False)] = True
        cg9[b] = cagr(B458.gross(r_w, pm, rfb_w, COST)[0], yrs)
    a9 = dict(cagr=c9, f=(c9 - float(np.median(cg9))) * 100.0,
              exposure=float(u9_w.mean()), mdd=mdd(g9))

    res = dict(
        exp="e465_astro_free_reselect", cost=COST, K=K, floor=FLOOR, delta=DELTA,
        window=[str(d_w[0]), str(d_w[-1])], n_days=int(win.sum()), yrs=yrs,
        n_candidates=len(names), n_astro_excluded=int(n_astro),
        astro_families=sorted(ASTRO_FAM), astro_in_book=astro_in_book,
        exposure=expo_all, exposure_days=int(u_w.sum()),
        episodes=episodes(u_w), book_cagr=cg_b, book_mdd=mdd(g_b),
        bh_cagr=cagr(r_w, yrs), bh_mdd=mdd(r_w),
        placebo_median=med * 100.0, placebo_sd=sd, mde=mde,
        f=f, p=p, f_upper=f + 1.96 * sd,
        halves=half_f, half_boundary=HALF, year_hit_rate=hit,
        churn_mean=float(np.mean(churn)) if churn else None,
        picks_by_year={str(k): v for k, v in picks_by_year.items()},
        distinct_masks=int(len(set().union(*[set(v) for v in picks_by_year.values()]))),
        mask_counts={k: sum(v.count(k) for v in picks_by_year.values())
                     for k in sorted({n for v in picks_by_year.values() for n in v})},
        a9_fixed=a9, ref_e464=ref464, fold=fold,
        data=dict(sp=sha, miss=(len(miss) if hasattr(miss, "__len__") else int(miss))),
    )
    print(json.dumps({k: v for k, v in res.items() if k != "picks_by_year"},
                     indent=1, ensure_ascii=False))
    print("picks 1990:", picks_by_year[1990])
    print("picks 2025:", picks_by_year.get(2025))
    return res


if __name__ == "__main__":
    res = main()
    out = D / "result.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("saved", out, hashlib.sha256(out.read_bytes()).hexdigest()[:12])
