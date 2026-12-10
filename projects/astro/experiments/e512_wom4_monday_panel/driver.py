"""e512 — 4째주 월요일(달력일 22~28) 음의 프리미엄이 비미국 15지수에도 있는가.

효과 단위 U08 새 표본: e503(1928~2026 S&P, f −15.3151bp/일, 규칙 1)의 셀을
한 번도 쓰지 않은 표본(비미국 15지수, 1980~2026 일별 패널)에서 다시 잰다.
셀 선택은 미국 자료로 했고 이 패널은 그 선택에 쓰이지 않았다.

주 통계량 f = 회귀 y_{m,t} = a_m + f·W4MON_{m,t} + e 의 f, bp/일.
  W4MON = 1 if 요일=월 and 달력일 22~28. f 는 시장 안 (4째주 월요일 평균 −
  그 밖의 월요일 평균)의 가중 평균(가중치 n1·n0/(n1+n0)).

사전등록: projects/astro/prereg.md §e512_wom4_monday_panel.
사용: python3 driver.py [power|main|sens|selftest|sp]
power 모드는 SD·SE·MDE와 개수만 출력한다(주 통계량 점값 없음).
"""
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"

START, END = "1980-01-02", "2026-10-22"
SPLIT = "2003-01-01"
GAPMAX = 10
RCLIP = 2500.0
BLOCKD = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 512001, 512002, 512003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]

# δ* 는 검정력 점검(SE·MDE만) 뒤 잠근다. prereg.md e512 §3.
DELTA = -13.50


def index_returns(path):
    df = pd.read_csv(path, parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    if len(d) > 1:
        step = np.r_[9999, np.diff(d).astype(int)]
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[step > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    return d, r


def build(subset=None, start=START, end=END, day_lo=22, day_hi=28, dow=0):
    syms = [s for s in SYMS if subset is None or s in subset]
    series, per = {}, {}
    for s in syms:
        d, r = index_returns(BUNDLE / f"{s}.csv")
        ok = (d >= np.datetime64(start)) & (d <= np.datetime64(end)) & np.isfinite(r)
        if ok.sum() < 1000:
            continue
        series[s] = (d[ok], r[ok])
        per[s] = int(ok.sum())
    alld = np.unique(np.concatenate([v[0] for v in series.values()]))
    idx = {dd: i for i, dd in enumerate(alld)}
    T, M = len(alld), len(series)
    Y = np.full((T, M), np.nan)
    for j, s in enumerate(series):
        d, r = series[s]
        Y[[idx[x] for x in d], j] = r
    di = pd.DatetimeIndex(alld)
    mask = ((di.day_of_week == dow) & (di.day >= day_lo) & (di.day <= day_hi)).astype(float)
    base = ((di.day_of_week == dow) & ~(mask > 0)).astype(float)
    return dict(Y=Y, X=mask, B=base, T=T, M=M, days=alld, syms=list(series), per=per,
                n_mask=int(mask.sum()), n_base=int(base.sum()))


def _sums(Y, X, B=None):
    ind = np.isfinite(Y).astype(float)
    Yf = np.where(np.isfinite(Y), Y, 0.0)
    A1 = ind * X[:, None]
    Bm = (1.0 - X) if B is None else B
    A0 = ind * Bm[:, None]
    return A1.sum(0), A0.sum(0), (Yf * A1).sum(0), (Yf * A0).sum(0)


def f_from_cells(n1, n0, s1, s0):
    with np.errstate(invalid="ignore", divide="ignore"):
        d = s1 / n1 - s0 / n0
        w = n1 * n0 / (n1 + n0)
    ok = np.isfinite(d) & np.isfinite(w) & (n1 >= 2) & (n0 >= 2)
    if ok.sum() == 0:
        return np.nan
    return float((w[ok] * d[ok]).sum() / w[ok].sum())


def f_stat(Y, X, W=None, B=None):
    if W is None:
        return f_from_cells(*_sums(Y, X, B))
    ind = np.isfinite(Y).astype(float)
    Yf = np.where(np.isfinite(Y), Y, 0.0)
    A1 = ind * X[:, None]
    Bm = (1.0 - X) if B is None else B
    A0 = ind * Bm[:, None]
    n1, n0 = W @ A1, W @ A0
    s1, s0 = W @ (Yf * A1), W @ (Yf * A0)
    return np.array([f_from_cells(n1[i], n0[i], s1[i], s0[i]) for i in range(W.shape[0])])


def boot_draws(dat, Bn=B, seed=SEED_B, Y=None, X=None, Bm=None):
    rng = np.random.default_rng(seed)
    Y = dat["Y"] if Y is None else Y
    X = dat["X"] if X is None else X
    Bm = dat.get("B") if Bm is None else Bm
    t0 = dat["days"][0].astype("int64")
    blk = (dat["days"].astype("int64") - t0) // BLOCKD
    _, blk = np.unique(blk, return_inverse=True)
    nb = int(blk.max()) + 1
    parts = [np.where(blk == b)[0] for b in range(nb)]
    W = np.zeros((Bn, Y.shape[0]))
    for i in range(Bn):
        for p in rng.integers(0, nb, nb):
            W[i, parts[p]] += 1.0
    return f_stat(Y, X, W, Bm)


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d - f) >= abs(f))))


def month_weeks(dat):
    """월별 월요일 후보(days 1~7, 8~14, 15~21, 22~28, 29~31) 묶음."""
    di = pd.DatetimeIndex(dat["days"])
    mon = di.day_of_week == 0
    out = {}
    for i in np.where(mon)[0]:
        key = (di[i].year, di[i].month)
        out.setdefault(key, []).append((i, int(di[i].day)))
    return out


def p_placebo_draws(dat, Bn=500, seed=SEED_P):
    """월마다 4째주(22~28)가 아닌 월요일 하나를 무작위로 골라 같은 f를 잰다.

    사건 수·월 구조는 유지하고 '몇째 주'만 바꾼다. 두측 p_perm 의 귀무 분포.
    """
    rng = np.random.default_rng(seed)
    groups = month_weeks(dat)
    cand = {}
    for k, v in groups.items():
        others = [i for i, dd in v if not (22 <= dd <= 28)]
        if others:
            cand[k] = np.array(others)
    keys = list(cand.keys())
    T = dat["T"]
    out = np.empty(Bn)
    for b in range(Bn):
        X = np.zeros(T)
        for k in keys:
            X[rng.choice(cand[k])] = 1.0
        out[b] = f_stat(dat["Y"], X, B=((np.asarray(pd.DatetimeIndex(dat["days"]).day_of_week == 0)) & (X == 0)).astype(float))
    return out


def placebo_windows(dat):
    di = pd.DatetimeIndex(dat["days"])
    dows = di.day_of_week.values
    out = {}
    for tag, lo, hi in (("1주", 1, 7), ("2주", 8, 14), ("3주", 15, 21), ("5주", 29, 31)):
        X = ((dows == 0) & (di.day >= lo) & (di.day <= hi)).astype(float)
        out[tag] = round(f_stat(dat["Y"], X, B=((dows == 0) & (X == 0)).astype(float)), 4)
    out["요일전체"] = round(f_stat(dat["Y"], (dows == 0).astype(float),
                                  B=(dows != 0).astype(float)), 4)
    return out


def halves(dat, split=SPLIT):
    cut = np.datetime64(split).astype("int64")
    t = dat["days"].astype("int64")
    m1 = t < cut
    return (f_stat(dat["Y"][m1], dat["X"][m1], B=dat["B"][m1]),
            f_stat(dat["Y"][~m1], dat["X"][~m1], B=dat["B"][~m1]),
            int(m1.sum()), int((~m1).sum()))


def per_market(dat):
    out = {}
    Y, X = dat["Y"], dat["X"]
    for j, s in enumerate(dat["syms"]):
        out[s] = round(f_stat(Y[:, [j]], X, B=dat["B"]), 4)
    return out


def absolutes(dat):
    """판정 밖 서술: 4째주 월요일 절대 수익과 그 밖 월요일 절대 수익."""
    Y, X = dat["Y"], dat["X"]
    di = pd.DatetimeIndex(dat["days"])
    mon = di.day_of_week.values == 0
    y = Y[mon]
    x = X[mon] > 0
    return dict(w4=round(float(np.nanmean(y[x])), 4), other_mon=round(float(np.nanmean(y[~x])), 4),
                n_w4=int((x[:, None] & np.isfinite(y)).sum()),
                n_other=int((~x[:, None] & np.isfinite(y)).sum()))


def sp_ref():
    d, r = index_returns(BUNDLE / "gspc.csv")
    out = {}
    for tag, a, b in (("panel_window", START, END), ("long", "1928-01-03", END)):
        ok = (d >= np.datetime64(a)) & (d <= np.datetime64(b)) & np.isfinite(r)
        dd, rr = d[ok], r[ok]
        di = pd.DatetimeIndex(dd)
        mon0 = np.asarray(di.day_of_week == 0)
        xm = mon0 & np.asarray((di.day >= 22) & (di.day <= 28))
        f = float(rr[xm].mean() - rr[mon0 & ~xm].mean())
        c = np.exp(np.cumsum(rr) / 1e4) * 100
        yrs = (dd[-1] - dd[0]).astype(int) / 365.25
        cagr = (c[-1] / c[0]) ** (1 / yrs) - 1
        mdd = float((c / np.maximum.accumulate(c) - 1).min())
        out[tag] = dict(start=str(dd[0]), end=str(dd[-1]), n=int(rr.size), n_w4=int(xm.sum()),
                        f=round(f, 4), cagr=round(100 * cagr, 4), mdd=round(100 * mdd, 4),
                        multiple=round(float(c[-1] / c[0]), 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def power():
    dat = build()
    ok = np.isfinite(dat["Y"])
    bd = boot_draws(dat)
    se = float(np.nanstd(bd, ddof=1))
    out = dict(n_days=dat["T"], n_markets=dat["M"], n_obs=int(ok.sum()),
               n_mask_days=dat["n_mask"],
               per=dat["per"],
               sd_y=round(float(np.std(dat["Y"][ok], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               se_iid=round(float(np.std(dat["Y"][ok], ddof=1)
                                  * np.sqrt(1.0 / max(int(((dat["X"][:, None] > 0) & ok).sum()), 1)
                                            + 1.0 / max(int(((dat["X"][:, None] == 0) & ok).sum()), 1))), 4))
    out["n_mask_obs"] = int(((dat["X"][:, None] > 0) & ok).sum())
    out["n_other_obs"] = int(((dat["X"][:, None] == 0) & ok).sum())
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=DELTA):
    dat = build()
    f = f_stat(dat["Y"], dat["X"], B=dat["B"])
    bd = boot_draws(dat)
    se = float(np.nanstd(bd, ddof=1))
    pb = p_boot(bd, f)
    pl = p_placebo_draws(dat)
    pn = float(min(1.0, np.mean(np.abs(pl) >= abs(f))))
    pl_clean = pl[np.isfinite(pl)]
    h = halves(dat)
    absl = absolutes(dat)
    out = dict(f=round(f, 4), se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               p_boot=round(pb, 4), p_placebo=round(pn, 4),
               placebo_sd=round(float(np.std(pl_clean, ddof=1)), 4),
               placebo_median=round(float(np.median(pl_clean)), 4),
               placebo_hits=int(np.sum(np.abs(pl_clean) >= abs(f))),
               p_main=round(max(pb, pn), 4),
               ci95=[round(float(np.nanpercentile(bd, 2.5)), 4),
                     round(float(np.nanpercentile(bd, 97.5)), 4)],
               boot_median=round(float(np.nanmedian(bd)), 4),
               halves=[round(h[0], 4), round(h[1], 4)], half_days=[h[2], h[3]],
               placebo_window=placebo_windows(dat),
               per_market=per_market(dat), absolute=absl,
               n_mask_days=dat["n_mask"], n_obs=int(np.isfinite(dat["Y"]).sum()),
               delta=delta,
               decision=decide(f, se, max(pb, pn), h[0], h[1], delta))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def decide(f, se, p_main, f1, f2, delta):
    if delta is None:
        return "δ* 미잠금"
    d = abs(delta)
    if f <= -d and p_main < 0.05 and f1 < 0 and f2 < 0:
        return "규칙 1: 4째주 월요일 음의 프리미엄 있음"
    if abs(f) < d and K_MDE * se <= d:
        return "규칙 2: 없음(문턱 아래, 판별 가능)"
    if f >= d and p_main < 0.05:
        return "규칙 4: 반대 부호"
    return "규칙 3: 판별 불가"


def sens():
    out = {}
    variants = {
        "base": dict(),
        "win21_27": dict(day_lo=21, day_hi=27),
        "win23_29": dict(day_lo=23, day_hi=29),
        "asia": dict(subset=["axjo", "bsesn", "fchi", "hsi", "ks11", "sti", "twii", "n225"]),
        "euro": dict(subset=["aex", "gdaxi", "ibex", "ssmi", "ftse", "gsptse"]),
    }
    for tag, kw in variants.items():
        dat = build(**kw)
        bd = boot_draws(dat)
        f = f_stat(dat["Y"], dat["X"], B=dat["B"])
        se = float(np.nanstd(bd, ddof=1))
        out[tag] = dict(f=round(f, 4), se=round(se, 4), mde=round(K_MDE * se, 4),
                        n=int(dat["n_mask"]))
    # 기간 민감도
    for tag, a, b in (("1990~", "1990-01-01", END), ("2000~", "2000-01-01", END),
                      ("2008제외", START, END)):
        dat = build(start=a, end=b)
        if tag == "2008제외":
            di = pd.DatetimeIndex(dat["days"])
            keep = ~((di.year == 2008) | (di.year == 2020))
            Y, X = dat["Y"][keep], dat["X"][keep]
            dat = dict(dat); dat["Y"], dat["X"] = Y, X
            dat["B"] = dat["B"][keep]
            dat["days"] = dat["days"][keep]
        bd = boot_draws(dat)
        f = f_stat(dat["Y"], dat["X"], B=dat["B"])
        se = float(np.nanstd(bd, ddof=1))
        out[tag] = dict(f=round(f, 4), se=round(se, 4), mde=round(K_MDE * se, 4),
                        n=int(dat["n_mask"]))
    # 블록 길이 민감도
    for bl in (5, 63):
        dat = build()
        rng = np.random.default_rng(SEED_B)
        t0 = dat["days"][0].astype("int64")
        blk = (dat["days"].astype("int64") - t0) // bl
        _, blk = np.unique(blk, return_inverse=True)
        nb = int(blk.max()) + 1
        parts = [np.where(blk == b)[0] for b in range(nb)]
        W = np.zeros((B, dat["T"]))
        for i in range(B):
            for p in rng.integers(0, nb, nb):
                W[i, parts[p]] += 1.0
        bd = f_stat(dat["Y"], dat["X"], W, dat["B"])
        f = f_stat(dat["Y"], dat["X"], B=dat["B"])
        out[f"block{bl}"] = dict(f=round(f, 4), se=round(float(np.nanstd(bd, ddof=1)), 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def selftest():
    out = {}
    Y = np.array([[1.0, np.nan], [2.0, 3.0], [3.0, 4.0], [5.0, 1.0], [4.0, 2.0]])
    X = np.array([1.0, 0.0, 0.0, 1.0, 1.0])
    ds, ws = [], []
    for j in range(Y.shape[1]):
        v1 = [Y[i, j] for i in range(len(X)) if X[i] > 0 and np.isfinite(Y[i, j])]
        v0 = [Y[i, j] for i in range(len(X)) if X[i] == 0 and np.isfinite(Y[i, j])]
        if len(v1) >= 2 and len(v0) >= 2:
            n1, n0 = len(v1), len(v0)
            ds.append(sum(v1) / n1 - sum(v0) / n0)
            ws.append(n1 * n0 / (n1 + n0))
    hand = sum(w * d for w, d in zip(ws, ds)) / sum(ws)
    out["a_hand"] = round(f_stat(Y, X) - hand, 12)
    rng = np.random.default_rng(SEED_S)
    r = rng.normal(0, 100, (3000, 6))
    x = np.zeros(3000); x[rng.choice(3000, 250, replace=False)] = 1.0
    out["b_white"] = round(float(f_stat(r, x)), 3)
    r2 = r.copy(); r2[x > 0] += 20.0
    out["c_inject"] = round(float(f_stat(r2, x)), 3)
    out["d_determinism"] = bool(np.allclose(boot_draws(build()), boot_draws(build())))
    # (e) 마스크가 정확히 한 달에 한 번, 월요일인가
    di = pd.DatetimeIndex(build()["days"])
    xm = (di.day_of_week == 0) & (di.day >= 22) & (di.day <= 28)
    g = pd.Series(1, index=di[xm]).groupby([di[xm].year, di[xm].month]).sum()
    out["e_one_per_month"] = dict(months=int(len(g)), bad=int((g != 1).sum()))
    # (f) 요일·날짜 무관성: 마스크 날짜의 1월 분포가 균등한가(서술)
    out["f_share_of_mondays"] = round(float(xm.sum() / (di.day_of_week == 0).sum()), 4)
    # (g) 표본 안 모든 연·월에 22~28 월요일이 있는가(빠진 달 목록)
    have = set(zip(di[xm].year, di[xm].month))
    miss = sorted(f"{a}-{b:02d}" for a, b in set(zip(di.year, di.month)) - have)
    out["g_missing_months"] = dict(n=len(miss), list_miss=miss[:12])
    # (h) 시장별 마스크 관측 수(유효 행)
    dd = build()
    ok = np.isfinite(dd["Y"]) & (dd["X"][:, None] > 0)
    out["h_mask_per_market"] = {k: int(v) for k, v in zip(dd["syms"], ok.sum(0))}
    out["h_mask_obs_check"] = int(ok.sum())
    # (i) 실제 패널 독립 재계산: pandas 시장별 평균 차의 가중 평균
    dd = build()
    di2 = pd.DatetimeIndex(dd["days"])
    m = np.asarray((di2.day_of_week == 0) & (di2.day >= 22) & (di2.day <= 28))
    ds2, ws2 = [], []
    for j in range(dd["Y"].shape[1]):
        col = dd["Y"][:, j]
        a = col[m & np.isfinite(col)]
        b = col[(~m) & (di2.day_of_week.values == 0) & np.isfinite(col)]
        n1, n0 = len(a), len(b)
        ds2.append(a.mean() - b.mean())
        ws2.append(n1 * n0 / (n1 + n0))
    ind = sum(w * d for w, d in zip(ws2, ds2)) / sum(ws2)
    out["i_recompute"] = round(float(f_stat(dd["Y"], dd["X"], B=dd["B"]) - ind), 12)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    globals()[mode]()
