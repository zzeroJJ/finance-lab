"""e466 — 고정 9마스크 vs 매년 재선택: 같은 정보집합에서의 공정 비교. 사전등록 prereg.md §e466.

e464 §8이 남긴 질문("전 표본 A9 고정과 매년 재선택 중 어느 쪽이 나은가")을
표본 안 선택비를 공정하게 물려서 잰다. 두 북 모두 1990년 1월 1일 시점에 쓸 수
있는 정보만으로 만들어진다.

- 북_F(고정): 1990-01-01 시점 train(1928-01-03~1989-12-29) f 상위 9마스크를
  37년 내내 그대로 쓴다.
- 북_R(재선택): 해마다 1월 1일 시점 train f 상위 9마스크를 다시 고른다(e464 규칙).
- 두 북 다 노출 1배, 비마스크일은 무위험(F-F RF 일할), 진입당 왕복 2bp.
- f = (CAGR_북R − CAGR_북F)·100 %p. 짝 비교 부트스트랩은 연도 블록 재표본.

사용: python driver.py
"""
import sys, json, importlib.util, hashlib
from pathlib import Path
import numpy as np

D = Path(__file__).parent
E356 = D.parent / "e356_candidates_two_axes"
E458 = D.parent / "e458_phpre_book_marginal"
E464 = D.parent / "e464_rolling_reselect"
E465 = D.parent / "e465_astro_free_reselect"
COST = 2.0
K = 9
FLOOR = 200
DELTA = 1.00
Y0, Y1 = 1990, 2026
HALF = "2008-01-01"
SEED_B, SEED_I, SEED_N, SEED_S = 466001, 466002, 466003, 466004
B = 2000
A9_NAMES = ["PH_PRE", "T7", "SANTA", "TOM", "WOM1xDOWF", "WOM1xDOWW",
            "WOM5xDOWW", "REBOUND", "FOMC"]


def imp(name, path):
    s = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F = imp("e356d", E356 / "driver.py")
B458 = imp("e458d", E458 / "driver.py")
E5 = imp("e465d", E465 / "driver.py")


def cagr(g, yrs):
    return float(np.exp(np.sum(g / 1e4) / yrs) - 1.0) if yrs > 0 else 0.0


def mdd(g):
    cum = np.exp(np.cumsum(g / 1e4))
    return float((cum / np.maximum.accumulate(cum) - 1.0).min())


def yrs_of(dates):
    return float((dates[-1] - dates[0]).astype("timedelta64[D]").astype(int) / 365.25)


def build(dates, r, U, names):
    M = np.stack([U[n][0] for n in names])
    cumr, cann, Stot = E5.prep(names, M, r)
    return M, cumr, cann, Stot


def select_at_k(t0, names, cumr, cann, Stot, Kk=None):
    """t0 이전 날짜만 쓴 train f 상위 Kk. e465.select_at과 같은 규칙, K를 인자로 받는다."""
    Kk = K if Kk is None else Kk
    n = cann[:, t0].astype(float)
    sr = cumr[:, t0]
    S = Stot[t0]
    with np.errstate(divide="ignore", invalid="ignore"):
        fv = sr / n - (S - sr) / (t0 - n)
    ok = (n >= FLOOR) & np.isfinite(fv)
    idx = np.flatnonzero(ok)
    order = sorted(idx, key=lambda i: (-fv[i], -n[i], names[i]))
    picks = [(names[i], float(fv[i]), int(n[i])) for i in order[:Kk]]
    return picks, int(ok.sum())


def fixed_picks(t0, names, cumr, cann, Stot, Kk=None):
    picks, n_ok = select_at_k(t0, names, cumr, cann, Stot, Kk)
    return [p[0] for p in picks], picks, n_ok


def rolling_book(dates, U, names, M, cumr, cann, Stot, yb, start_idx, Kk=None):
    """해마다 Kk개 재선택 북. e465.build_book과 같은 규칙, K를 인자로 받는다."""
    Kk = K if Kk is None else Kk
    N = len(dates)
    Ub = np.zeros(N, bool)
    picks_by_year = {}
    for y, (a, b) in yb.items():
        if a < start_idx:
            continue
        picks, _ = select_at_k(a, names, cumr, cann, Stot, Kk)
        nm_pick = [p[0] for p in picks]
        picks_by_year[y] = nm_pick
        rows = [names.index(nm) for nm in nm_pick if nm in U]
        if rows:
            Ub[a:b] = M[rows, a:b].any(axis=0)
    return Ub, picks_by_year


def book_from(names_pick, U, names, M, N):
    Ub = np.zeros(N, bool)
    for nm in names_pick:
        if nm in U:
            Ub |= U[nm][0]
    return Ub


def year_boot(gR, gF, yr_win, yb, d_w, seed, Bn=B):
    """연도 블록 재표본: 해를 복원추출해 두 북의 유사 CAGR과 f* 분포를 만든다."""
    keys = sorted(yb)
    idx = {y: np.flatnonzero(yr_win == y) for y in keys}
    lens = {y: (d_w[idx[y]][-1] - d_w[idx[y]][0]).astype("timedelta64[D]").astype(int) / 365.25
            for y in keys}
    rng = np.random.default_rng(seed)
    out = np.empty(Bn)
    for b in range(Bn):
        pick = rng.choice(keys, size=len(keys), replace=True)
        sR = sF = 0.0
        L = 0.0
        for y in pick:
            sR += float(np.sum(gR[idx[y]] / 1e4))
            sF += float(np.sum(gF[idx[y]] / 1e4))
            # 부분 연도(2026)가 뽑히면 관측 기간만큼 센다. 최소 0.5년
            L += max(lens[y], 0.5)
        out[b] = (np.exp(sR / L) - np.exp(sF / L)) * 100.0
    return out


def main():
    dates, r, m9, rfb, sha, miss = B458.build()
    r0 = r / 1e4
    U = E5.universe(dates, r0)
    dates = dates.astype("datetime64[D]")
    names = sorted(U)
    M, cumr, cann, Stot = build(dates, r, U, names)

    start = np.datetime64(f"{Y0}-01-01", "D")
    win = dates >= start
    start_idx = int(np.flatnonzero(win)[0])
    yb, yr = E5.year_bounds(dates, Y0, Y1)
    N = len(dates)

    # 북_F: 1990-01-01 시점 한 번만 고른다
    picksF, picksF_detail, n_ok = fixed_picks(start_idx, names, cumr, cann, Stot)
    UbF_all = book_from(picksF, U, names, M, N)

    # 북_R: 매년 재선택(e464 규칙, e465 코드 그대로)
    UbR_all, picks_by_year = rolling_book(dates, U, names, M, cumr, cann, Stot, yb, start_idx)

    d_w, r_w, rfb_w = dates[win], r[win], rfb[win]
    uF, uR = UbF_all[win], UbR_all[win]
    yrs = yrs_of(d_w)
    gF, expoF = B458.gross(r_w, uF, rfb_w, COST)
    gR, expoR = B458.gross(r_w, uR, rfb_w, COST)
    cF, cR = cagr(gF, yrs), cagr(gR, yrs)
    f = (cR - cF) * 100.0

    yr_win = yr[win]
    fb = year_boot(gR, gF, yr_win, yb, d_w, SEED_B)
    sd = float(fb.std(ddof=1))
    mde = 2.8 * sd
    p = float(np.mean(fb <= 0.0))
    q = float(np.mean(np.abs(fb) >= abs(f)))

    h1 = d_w < np.datetime64(HALF, "D")
    hrs = [yrs_of(d_w[h1]), yrs_of(d_w[~h1])]
    halves = [(cagr(gR[h1], hrs[0]) - cagr(gF[h1], hrs[0])) * 100.0,
              (cagr(gR[~h1], hrs[1]) - cagr(gF[~h1], hrs[1])) * 100.0]

    # 참고: A9 표본 안 고정(전 표본 선택) 북과 e464·e465 값
    uA9_w = B458.union(m9, A9_NAMES)[win]
    gA, expoA = B458.gross(r_w, uA9_w, rfb_w, COST)
    a9 = dict(cagr=cagr(gA, yrs), mdd=mdd(gA), exposure=float(uA9_w.mean()),
              f_vs_fixed=(cagr(gA, yrs) - cF) * 100.0, f_vs_roll=(cagr(gA, yrs) - cR) * 100.0)
    ref = {}
    for tag, pth in (("e464", E464 / "result.json"), ("e465", E465 / "result.json")):
        if pth.exists():
            d = json.loads(pth.read_text())
            ref[tag] = dict(cagr=d.get("book_cagr"), mdd=d.get("book_mdd"),
                            exposure=d.get("exposure"), f=d.get("f"), p=d.get("p"))

    picksF_f = [dict(name=p[0], f_train=round(p[1], 4), n_train=p[2]) for p in picksF_detail]

    res = dict(
        exp="e466_fixed_vs_reselect", cost=COST, K=K, floor=FLOOR, delta=DELTA,
        window=[str(d_w[0]), str(d_w[-1])], n_days=int(win.sum()), yrs=yrs,
        n_candidates=len(names),
        fixed=dict(picks=picksF, picks_detail=picksF_f, n_train_candidates=n_ok,
                   selection_date=str(d_w[0]), cagr=cF, mdd=mdd(gF),
                   exposure=float(expoF.mean()), exposure_days=int(uF.sum()),
                   episodes=E5.episodes(uF)),
        roll=dict(cagr=cR, mdd=mdd(gR), exposure=float(expoR.mean()),
                  exposure_days=int(uR.sum()), episodes=E5.episodes(uR),
                  churn_mean=float(np.mean([len(set(picks_by_year[a]) - set(picks_by_year[b]))
                                            for a, b in zip(sorted(picks_by_year),
                                                            sorted(picks_by_year)[1:])])),
                  distinct_masks=int(len(set().union(*[set(v) for v in picks_by_year.values()])))),
        f=f, p=p, p_two_sided=q, boot_sd=sd, mde=mde, f_upper=f + 1.96 * sd,
        halves=halves, half_boundary=HALF,
        bh_cagr=cagr(r_w, yrs), bh_mdd=mdd(r_w),
        overlap_days=int((uF & uR).sum()),
        picks_overlap_mean=float(np.mean([len(set(picksF) & set(v)) for v in picks_by_year.values()])),
        overlap_share_of_fixed=float((uF & uR).sum() / max(uF.sum(), 1)),
        roll_only_days=int((uR & ~uF).sum()), fixed_only_days=int((uF & ~uR).sum()),
        a9_insample=a9, ref=ref,
        data=dict(sp=sha, miss=(len(miss) if hasattr(miss, "__len__") else int(miss))),
    )
    print(json.dumps({k: v for k, v in res.items() if k != "picksF"}, indent=1, ensure_ascii=False))
    print("fixed picks:", picksF)
    return res, dict(dates=dates, r=r, rfb=rfb, U=U, names=names, M=M, cumr=cumr,
                     cann=cann, Stot=Stot, start_idx=start_idx, yb=yb, yr=yr,
                     gF=gF, gR=gR, d_w=d_w, win=win, cF=cF, cR=cR, f=f, fb=fb, picksF=picksF)


if __name__ == "__main__":
    res, _ = main()
    out = D / "result.json"
    out.write_text(json.dumps(res, indent=1, ensure_ascii=False))
    print("saved", out, hashlib.sha256(out.read_bytes()).hexdigest()[:12])
