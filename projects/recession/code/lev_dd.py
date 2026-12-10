"""r184: 낙폭을 맞춘 레버리지 판 — "낙폭 한도 안의 복리"가 성립하는가.

사전등록 projects/recession/prereg.md ## r184.
계좌: r_t = k/12 + w_t*(x_t - k/12) - 0.10*|w_t - w_{t-1}|, k = 3.244 (연 %)
레버: y_t(L) = k/12 + L*(r_t - k/12)
L*: |MDD(y(L*))| == |MDD(B0)|  (이분법, [0.50, 4.00], 60회)
f = CAGR(y(L*)) - CAGR(B0)   단위 %p/년
"""
import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import projx as P  # noqa: E402
import ma_robust as M  # noqa: E402
import rf_leg as R  # noqa: E402

COST = 0.1
KAPPA = 3.244
KMON = KAPPA / 12.0
BLOCK = 120
REPS = 2000
SEED = 184000
REPS_FP = 40
REPS_FP_BOOT = 300
LO, HI = 0.50, 4.00
OUT = os.path.join(P.ROOT, "log", "recession-bot", "lev_dd_r184.json")


def cagr(r):
    return P.cagr(r)


def mdd(r):
    return P.mdd(r)


def solve_L(y_of_L, target):
    """|MDD| == target 인 L. 이분법."""
    lo, hi = LO, HI
    f_lo = abs(mdd(y_of_L(lo))) - target
    f_hi = abs(mdd(y_of_L(hi))) - target
    if f_lo * f_hi > 0:
        # 격자로 가장 가까운 값
        grid = np.arange(LO, HI + 1e-9, 0.001)
        vals = [abs(mdd(y_of_L(g))) for g in grid]
        g = float(grid[int(np.argmin(np.abs(np.array(vals) - target)))])
        return g
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if (abs(mdd(y_of_L(mid))) - target) * f_lo > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def _solve_scalar(vs, target):
    """vs(L) = target 인 L (이분법, [LO, HI])."""
    lo, hi = LO, HI
    f_lo = vs(lo) - target
    f_hi = vs(hi) - target
    if f_lo * f_hi > 0:
        grid = np.arange(LO, HI + 1e-9, 0.001)
        vals = [vs(g) for g in grid]
        return float(grid[int(np.argmin(np.abs(np.array(vals) - target)))])
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        if (vs(mid) - target) * f_lo > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


def lev(r, k, L):
    return k + L * (r - k)


def evaluate(w, x, k=KMON, cost=COST, target=None):
    prev = np.concatenate(([w[0]], w[:-1]))
    r = k + w * (x - k) - cost * np.abs(w - prev)
    if target is None:
        target = abs(mdd(x))
    L = solve_L(lambda L: lev(r, k, L), target)
    y = lev(r, k, L)
    return dict(L=L, f=cagr(y) - cagr(x), cagr_y=cagr(y), cagr_b=cagr(x),
                mdd_y=mdd(y), mdd_b=mdd(x), mdd_r=mdd(r), cagr_r=cagr(r),
                sr_y=P.sr(y), sr_b=P.sr(x), sr_r=P.sr(r),
                sd_y=float(y.std(ddof=1)), sd_b=float(x.std(ddof=1)),
                min_y=float(y.min()), wbar=float(w.mean()))


def main():
    ser = P.us()
    x = np.asarray(ser["x"], dtype=float)
    rf = np.asarray(ser["cash"], dtype=float)
    w = np.asarray(M.weights_long(ser, span=10, band=0.0, hold=1, delay=1, partial=1.0), dtype=float)
    n = len(x)
    k = KMON

    base = evaluate(w, x)
    r = k + w * (x - k) - COST * np.abs(w - np.concatenate(([w[0]], w[:-1])))
    y = lev(r, k, base["L"])

    dec = {"n": n, "start": str(ser["month"][0]), "end": str(ser["month"][-1]),
           "kappa": KAPPA, "cost": COST, "wbar": base["wbar"], **base}

    # 재현 (r177·r183)
    g = R.fit_g(r, x, k)
    dec["repro"] = dict(sr_r=round(P.sr(r), 6), sr_cdd=round(P.sr(k + g * (x - k)), 6),
                        g=g, sr_cstar=round(P.sr(k + base["wbar"] * (x - k)), 6))
    dec["consistency"] = dict(
        f_at_L1=cagr(r) - cagr(x),
        mdd_gap=abs(abs(mdd(y)) - abs(mdd(x))),
    )

    # 반쪽 (L* 전표본 고정)
    h = n // 2
    halves = []
    for sl in (slice(0, h), slice(h, n)):
        yy, xx = y[sl], x[sl]
        halves.append(dict(f=cagr(yy) - cagr(xx), cagr_y=cagr(yy), cagr_b=cagr(xx),
                           mdd_y=mdd(yy), mdd_b=mdd(xx), sr_y=P.sr(yy), sr_b=P.sr(xx),
                           L_seg=None))
    # 반쪽 안에서 다시 푼 L (서술)
    for i, sl in enumerate((slice(0, h), slice(h, n))):
        halves[i]["L_seg"] = solve_L(lambda L: lev(r[sl], k, L), abs(mdd(x[sl])))
    dec["half"] = halves

    # 블록 부트스트랩: 복제마다 L* 재계산
    nb = n // BLOCK
    wt = w[: nb * BLOCK].reshape(nb, BLOCK)
    xt = x[: nb * BLOCK].reshape(nb, BLOCK)
    rng = np.random.default_rng(SEED)
    fb = np.empty(REPS)
    Lb = np.empty(REPS)
    for j in range(REPS):
        pick = rng.integers(0, nb, nb)
        ww = wt[pick].ravel()
        xx = xt[pick].ravel()
        rr = k + ww * (xx - k) - COST * np.abs(ww - np.concatenate(([ww[0]], ww[:-1])))
        tgt = abs(mdd(xx))
        L = solve_L(lambda L: lev(rr, k, L), tgt)
        fb[j] = cagr(lev(rr, k, L)) - cagr(xx)
        Lb[j] = L
    dec["boot"] = dict(B=REPS, block=BLOCK, seed=SEED,
                       f_mean=float(fb.mean()), f_sd=float(fb.std(ddof=1)),
                       p_main=float((fb <= 0).mean()),
                       f_q025=float(np.quantile(fb, 0.025)),
                       f_q975=float(np.quantile(fb, 0.975)),
                       L_mean=float(Lb.mean()), L_q05=float(np.quantile(Lb, 0.05)),
                       L_q95=float(np.quantile(Lb, 0.95)))
    dec["mde80"] = 2.8 * float(fb.std(ddof=1))

    # 지속성
    dec["rho1"] = float(np.corrcoef(y[:-1], y[1:])[0, 1])
    e = y - y.mean()
    Lh = 12
    s2 = float(e @ e) / n
    v = s2
    for l in range(1, Lh + 1):
        v += 2.0 * (1.0 - l / (Lh + 1.0)) * float(e[l:] @ e[:-l]) / n
    dec["hac_ratio"] = float(np.sqrt(v / s2))

    # 결정성
    b2 = evaluate(w, x)
    dec["determinism"] = dict(f_diff=abs(b2["f"] - base["f"]), L_diff=abs(b2["L"] - base["L"]),
                              same=bool(abs(b2["f"] - base["f"]) < 1e-9 and abs(b2["L"] - base["L"]) < 1e-9))

    # 자기검정: 위양성 40개 (노출 순열)
    fp = []
    for j in range(REPS_FP):
        gj = np.random.default_rng(SEED + j)
        wf = gj.permutation(w)
        ev = evaluate(wf, x)
        rr = k + wf * (x - k) - COST * np.abs(wf - np.concatenate(([wf[0]], wf[:-1])))
        nb_ = n // BLOCK
        wtf = wf[: nb_ * BLOCK].reshape(nb_, BLOCK)
        xtf = x[: nb_ * BLOCK].reshape(nb_, BLOCK)
        gj2 = np.random.default_rng(SEED + 1000 + j)
        fbs = np.empty(REPS_FP_BOOT)
        for i in range(REPS_FP_BOOT):
            pick = gj2.integers(0, nb_, nb_)
            ww = wtf[pick].ravel()
            xx = xtf[pick].ravel()
            rrr = k + ww * (xx - k) - COST * np.abs(ww - np.concatenate(([ww[0]], ww[:-1])))
            LL = solve_L(lambda L: lev(rrr, k, L), abs(mdd(xx)))
            fbs[i] = cagr(lev(rrr, k, LL)) - cagr(xx)
        fp.append(dict(f=ev["f"], L=ev["L"], p=float((fbs <= 0).mean()),
                       pass_ABC=bool(ev["f"] > 0 and (fbs <= 0).mean() < .025)))
    dec["fp"] = dict(reps=REPS_FP, boot=REPS_FP_BOOT,
                     rate=float(np.mean([d["pass_ABC"] for d in fp])),
                     f_pos=float(np.mean([d["f"] > 0 for d in fp])),
                     p_med=float(np.median([d["p"] for d in fp])))
    dec["fp_rows"] = fp

    # 검출: 완전 예지 오라클
    w_or = (x > 0).astype(float)
    w_or[0] = 1.0
    dec["oracle"] = evaluate(w_or, x)

    # 서술: 비용·κ·조달 스프레드
    for tag, kk, cc in (("cost0", k, 0.0), ("cost50", k, 0.50),
                        ("k0", 0.0, COST), ("k405", 4.05 / 12.0, COST)):
        dec[tag] = evaluate(w, x, k=kk, cost=cc)
    # 조달 스프레드 50bp: 차입분에만 붙인다
    sp = 0.50 / 12.0
    r_sp = r - (base["L"] - 1.0) * sp if base["L"] > 1 else r
    dec["spread50"] = dict(f=cagr(lev(r_sp, k, base["L"])) - cagr(x),
                           cagr_y=cagr(lev(r_sp, k, base["L"])))

    # 서술: L 고정 격자, 변동성 맞춤, 연 최악 낙폭 맞춤
    grid = {}
    for Lv in (1.0, 1.5, 2.0, 2.5):
        yy = lev(r, k, Lv)
        grid[str(Lv)] = dict(cagr=cagr(yy), mdd=mdd(yy), f=cagr(yy) - cagr(x),
                             sr=P.sr(yy), sd=float(yy.std(ddof=1)))
    dec["Lgrid"] = grid
    def vol_at(L):
        return float(np.std(lev(r, k, L), ddof=1))
    L_vol = _solve_scalar(vol_at, float(x.std(ddof=1)))
    yv = lev(r, k, L_vol)
    dec["volmatch"] = dict(L=L_vol, f=cagr(yv) - cagr(x), mdd=mdd(yv), sd=float(yv.std(ddof=1)))
    # 연 최악 낙폭 맞춤
    def worst_year(rr):
        yy = np.cumprod(1.0 + rr / 100.0)
        out = 1e9
        for a in range(0, len(rr) - 11, 12):
            seg = yy[a:a + 13]
            out = min(out, float((seg / np.maximum.accumulate(seg) - 1.0).min()))
        return abs(out * 100.0)
    L_year = _solve_scalar(lambda L: worst_year(lev(r, k, L)), worst_year(x))
    yy = lev(r, k, L_year)
    dec["yearmatch"] = dict(L=L_year, f=cagr(yy) - cagr(x), worst_year=worst_year(yy),
                            base_worst_year=worst_year(x))

    # 서술: 1929-33 제외
    m = np.array(ser["month"], dtype=int)
    keep = ~((m >= P.mk("1929-08")) & (m <= P.mk("1933-03")))
    dec["no2933"] = evaluate(w[keep], x[keep])

    # 서술: 10년 단위
    decs = []
    for y0 in range(1927, 2030, 10):
        a = max(0, (y0 - 1927) * 12)
        b = min(n, a + 120)
        if b - a < 120:
            continue
        e = evaluate(w[a:b], x[a:b])
        decs.append(dict(span="%d-%d" % (y0, min(y0 + 9, 2026)), f=e["f"], L=e["L"],
                         cagr_y=e["cagr_y"], cagr_b=e["cagr_b"]))
    dec["decades"] = decs

    # 서술: 연도별 수익
    yrs = {}
    for i in range(n):
        y_ = int(ser["month"][i]) // 12
        yrs.setdefault(y_, []).append(i)
    yearly = []
    for y_ in sorted(yrs):
        idx = np.array(yrs[y_])
        if len(idx) < 12:
            continue
        yy, xx = y[idx], x[idx]
        yearly.append(dict(year=y_, lev=float(np.prod(1 + yy / 100) - 1) * 100,
                           b0=float(np.prod(1 + xx / 100) - 1) * 100))
    dec["yearly"] = yearly

    dec["f_ex_note"] = dict(sr_rule=P.sr(r), sr_b0=P.sr(x))

    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(dec, fh, indent=1, default=float, ensure_ascii=False)

    show = {kk: vv for kk, vv in dec.items()
            if kk not in ("fp_rows", "decades", "yearly")}
    print(json.dumps(show, indent=1, default=float, ensure_ascii=False))
    print("DECADES", json.dumps(decs, default=float, ensure_ascii=False))


if __name__ == "__main__":
    main()
