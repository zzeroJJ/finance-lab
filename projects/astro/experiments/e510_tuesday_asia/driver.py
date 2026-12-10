"""e510 — 아시아 화요일 약세가 아시아 시장 고유인가(지역×요일 상호작용, 15지수 패널).

효과 단위 U07 새 표본: e166(닛케이 화요일, WATCH(강)·재적용 통과)을 비미국 15지수
일별 패널에서 다시 센다. 새 표본은 시장·기간·통계량이 모두 다르다(15시장, 1980~2026,
지역×요일 상호작용 계수).

주 통계량 f = 회귀 y = a_m + b·TUE + f·(TUE×ASIA_m) + e 의 f, bp/일.
  a_m = 시장 고정효과. TUE = 화요일 더미. ASIA_m = 아시아 시장 더미(시장 고정효과에 흡수).
  f 는 "아시아의 (화요일 − 다른 요일) 에서 비아시아의 같은 차이를 뺀 값"이다.
  대수적으로 f = (ȳ_A,1 − ȳ_A,0) − (ȳ_N,1 − ȳ_N,0) 의 가중(within) 추정량이고,
  시장별 이진 분할 within 추정량과 정확히 같다(자기검정 (c)에서 lstsq로 대조).

사전등록: projects/astro/prereg.md §e510_tuesday_asia.
사용: python3 driver.py [power|main|sens|selftest|sp]
power 모드는 SD·SE·MDE와 행 수만 출력한다(주 통계량 점점 없음).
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
GAPMAX = 10          # 달력일 간격이 이보다 크면 그 수익률은 결측
RCLIP = 2500.0       # |r| > 25% 는 결측
BLOCKD = 21          # 부트 블록 길이(달력일)
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 510001, 510002, 510003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = ["axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"]
DOW = 1              # 화요일 (월=0)

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e510 §3.
DELTA = None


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


def build(subset=None, dow=DOW, clip=False, start=START, end=END):
    """날짜×시장 행렬 Y (T×M), 화요일 표시 X (T,), 아시아 표시 A (M,)."""
    syms = [s for s in SYMS if subset is None or s in subset]
    series, per = {}, {}
    for s in syms:
        d, r = index_returns(BUNDLE / f"{s}.csv")
        ok = (d >= np.datetime64(start)) & (d <= np.datetime64(end)) & np.isfinite(r)
        if ok.sum() < 100:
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
    if clip:
        Y = Y.copy()
        Y[np.abs(Y) > 1500] = np.nan
    wd = pd.DatetimeIndex(alld).day_of_week.values
    X = (wd == dow).astype(float)
    A = np.array([1.0 if s in ASIA else 0.0 for s in series])
    return dict(Y=Y, X=X, A=A, T=T, M=M, days=alld, wd=wd,
                syms=list(series), per=per)


def _sums(Y, X, W=None):
    """시장별 (화요일/그 밖) 개수·합. W 있으면 (B,T) 가중."""
    ind = np.isfinite(Y).astype(float)
    Yf = np.where(np.isfinite(Y), Y, 0.0)
    A1 = ind * X[:, None]
    A0 = ind * (1.0 - X)[:, None]
    y1 = Yf * A1
    y0 = Yf * A0
    if W is None:
        return A1.sum(0), A0.sum(0), y1.sum(0), y0.sum(0)
    return W @ A1, W @ A0, W @ y1, W @ y0


def f_from_cells(n1, n0, s1, s0, A):
    """β = (Σ w Δx Δx')^{-1} Σ w Δx d,  Δx = (1, A_m),  d = ȳ1 − ȳ0."""
    with np.errstate(invalid="ignore", divide="ignore"):
        m1 = s1 / n1
        m0 = s0 / n0
        d = m1 - m0
        w = n1 * n0 / (n1 + n0)
    ok = np.isfinite(d) & np.isfinite(w) & (n1 >= 2) & (n0 >= 2)
    d, w, aa = d[ok], w[ok], A[ok]
    S11 = w.sum()
    S12 = (w * aa).sum()
    S22 = (w * aa * aa).sum()
    T1 = (w * d).sum()
    T2 = (w * aa * d).sum()
    det = S11 * S22 - S12 * S12
    if det == 0:
        return float(T1 / S11) if S11 > 0 else np.nan   # 아시아 라벨이 전부 0인 단일 지역 효과
    return float((S11 * T2 - S12 * T1) / det)


def f_stat(Y, X, A, W=None):
    if W is None:
        n1, n0, s1, s0 = _sums(Y, X)
        return f_from_cells(n1, n0, s1, s0, A)
    n1, n0, s1, s0 = _sums(Y, X, W)
    out = np.empty(W.shape[0])
    for i in range(W.shape[0]):
        out[i] = f_from_cells(n1[i], n0[i], s1[i], s0[i], A)
    return out


def boot_draws(dat, Bn=B, seed=SEED_B):
    """달력일 21일 블록 부트스트랩(같은 날 15시장 동시 상관 유지)."""
    rng = np.random.default_rng(seed)
    T, bl = dat["T"], BLOCKD
    t0 = dat["days"][0].astype("int64")
    blk = (dat["days"].astype("int64") - t0) // bl
    _, blk = np.unique(blk, return_inverse=True)
    nb = int(blk.max()) + 1
    parts = [np.where(blk == b)[0] for b in range(nb)]
    W = np.zeros((Bn, T))
    for i in range(Bn):
        for p in rng.integers(0, nb, nb):
            W[i, parts[p]] += 1.0
    return f_stat(dat["Y"], dat["X"], dat["A"], W)


def p_boot(draws, f):
    """귀무중심화: |f* - f| >= |f| (e503 교훈)."""
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d - f) >= abs(f))))


def p_null(dat, Bn=B, seed=SEED_P):
    """지역 라벨 재배치: 15시장 가운데 7개를 아시아로 무작위 재지정."""
    rng = np.random.default_rng(seed)
    M = dat["M"]
    k = int(dat["A"].sum())
    out = np.empty(Bn)
    for i in range(Bn):
        a = np.zeros(M)
        a[rng.choice(M, k, replace=False)] = 1.0
        out[i] = f_stat(dat["Y"], dat["X"], a)
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(dat, split=SPLIT):
    cut = np.datetime64(split).astype("int64")
    t = dat["days"].astype("int64")
    m1 = t < cut
    f1 = f_stat(dat["Y"][m1], dat["X"][m1], dat["A"])
    f2 = f_stat(dat["Y"][~m1], dat["X"][~m1], dat["A"])
    return f1, f2, int(m1.sum()) * dat["M"], int((~m1).sum()) * dat["M"]


def dow_table(dat):
    """요일별 지역 DiD(서술·민감도): 각 요일을 화요일 자리에 넣어 같은 f를 잰다."""
    out = {}
    for k, name in enumerate(["MON", "TUE", "WED", "THU", "FRI"]):
        X = (dat["wd"] == k).astype(float)
        out[name] = round(f_stat(dat["Y"], X, dat["A"]), 4)
    return out


def abs_tue(dat):
    """아시아만: 화요일 − 다른 요일(절대 효과, 판정 밖)."""
    m = dat["A"] > 0
    Y = dat["Y"][:, m]
    X = dat["X"]
    return round(float(f_stat(Y, X, np.zeros(m.sum()))), 4)


def rho_hac(dat):
    """주 검정 계열(아시아 화요일 보유 전략: 화요일 아시아 보유, 그 밖 현금)의 일별 1차 자기상관·HAC/iid 비."""
    m = dat["A"] > 0
    y = np.nanmean(dat["Y"][:, m], axis=1)
    good = np.isfinite(y)
    y, xx = y[good], dat["X"][good]
    s = np.where(xx > 0, y, 0.0)
    r = s - s.mean()
    rho1 = float(np.sum(r[1:] * r[:-1]) / np.sum(r * r))
    n, L = len(r), 30
    g0 = float(np.sum(r * r) / n)
    var = g0
    for l in range(1, L + 1):
        gl = float(np.sum(r[l:] * r[:-l]) / n)
        var += 2 * (1 - l / (L + 1)) * gl
    return dict(rho1=round(rho1, 4), hac_iid=round(float(np.sqrt(var / g0)), 4), L=L)


def sp_ref():
    """S&P500 같은 통계 참조(판정 밖)."""
    d, r = index_returns(BUNDLE / "gspc.csv")
    out = {}
    for tag, a, b in (("panel_window", START, END), ("long", "1928-01-03", END)):
        ok = (d >= np.datetime64(a)) & (d <= np.datetime64(b)) & np.isfinite(r)
        dd, rr = d[ok], r[ok]
        tue = pd.DatetimeIndex(dd).weekday.values == DOW
        f = float(rr[tue].mean() - rr[~tue].mean())
        c = np.exp(np.cumsum(rr) / 1e4) * 100
        yrs = (dd[-1] - dd[0]).astype(int) / 365.25
        cagr = (c[-1] / c[0]) ** (1 / yrs) - 1
        mdd = float((c / np.maximum.accumulate(c) - 1).min())
        out[tag] = dict(start=str(dd[0]), end=str(dd[-1]), n=int(rr.size), n_tue=int(tue.sum()),
                        f=round(f, 4), cagr=round(100 * cagr, 4), mdd=round(100 * mdd, 4),
                        multiple=round(float(c[-1] / c[0]), 4))
    return out


def power():
    dat = build()
    bd = boot_draws(dat)
    Y, X = dat["Y"], dat["X"]
    ok = np.isfinite(Y)
    Xb = (X[:, None] > 0) & ok
    se = float(np.nanstd(bd, ddof=1))
    out = dict(n_days=dat["T"], n_markets=dat["M"], n_obs=int(ok.sum()),
               n_tue_obs=int(Xb.sum()),
               w_tue=round(100 * float(Xb.sum()) / ok.sum(), 3),
               n_asia=int(dat["A"].sum()), days=[str(dat["days"][0]), str(dat["days"][-1])],
               per=dat["per"],
               sd_y=round(float(np.std(Y[ok], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               se_iid=round(float(np.std(Y[ok], ddof=1) / np.sqrt(ok.sum())), 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=DELTA):
    dat = build()
    Y, X, A = dat["Y"], dat["X"], dat["A"]
    f = f_stat(Y, X, A)
    bd = boot_draws(dat)
    nd = p_null(dat)
    pb = p_boot(bd, f)
    pn = p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, r1, r2 = halves(dat)
    market = {}
    for j, s in enumerate(dat["syms"]):
        yj = Y[:, j]
        ok = np.isfinite(yj)
        a, b = yj[ok & (X > 0)], yj[ok & (X == 0)]
        market[s] = dict(n=int(ok.sum()), n_tue=int(a.size),
                         tue=round(float(a.mean()), 4), other=round(float(b.mean()), 4),
                         f=round(float(a.mean() - b.mean()), 4))
    ok = np.isfinite(Y)
    Xb = (X[:, None] > 0) & ok
    res = dict(f=round(f, 4), p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4), se=round(se, 4), mde=round(K_MDE * se, 4),
               ci=[round(f - 1.96 * se, 4), round(f + 1.96 * se, 4)],
               half1=round(h1, 4), half2=round(h2, 4), n_rows_half1=r1, n_rows_half2=r2,
               n_days=dat["T"], n_markets=dat["M"], n_obs=int(ok.sum()),
               n_tue_obs=int(Xb.sum()),
               w_tue=round(100 * float(Xb.sum()) / ok.sum(), 3),
               boot_med=round(float(np.nanmedian(bd)), 4),
               delta=delta, persist=rho_hac(dat), dow=dow_table(dat),
               abs_tue_asia=abs_tue(dat), market=market,
               days=[str(dat["days"][0]), str(dat["days"][-1])])
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def _cut(dat, keep):
    Y = dat["Y"][keep]
    return dict(dat, Y=Y, X=dat["X"][keep], wd=dat["wd"][keep],
                days=dat["days"][keep], T=int(keep.sum()))


def sens():
    res = {}

    def row(dat, tag, **kw):
        f = f_stat(dat["Y"], dat["X"], dat["A"])
        bd = boot_draws(dat)
        ok = np.isfinite(dat["Y"])
        Xb = (dat["X"][:, None] > 0) & ok
        res[tag] = dict(f=round(f, 4), p_boot=round(p_boot(bd, f), 4),
                        se=round(float(np.nanstd(bd, ddof=1)), 4),
                        n_obs=int(ok.sum()), n_tue=int(Xb.sum()), **kw)

    row(build(subset=[s for s in SYMS if s != "n225"]), "ex_n225")
    row(build(subset=["n225"] + [s for s in SYMS if s not in ASIA]), "n225_in_asia_set")
    row(build(subset=["axjo"] + [s for s in SYMS if s not in ASIA]), "axjo_in_asia_set")
    row(build(clip=True), "clip1500")
    base = build()
    t = base["days"].astype("int64")
    row(_cut(base, t >= np.datetime64("1990-01-01").astype("int64")), "from1990")
    row(_cut(base, t >= np.datetime64("2000-01-01").astype("int64")), "from2000")
    yr = pd.DatetimeIndex(base["days"]).year.values
    row(_cut(base, ~np.isin(yr, (2008, 2020))), "no2008_2020")
    row(build(subset=[s for s in SYMS if s not in ("bsesn", "bvsp", "gsptse")]), "core12")
    # 요일 대조: 다른 요일을 실험군 자리에 넣어도 같은 크기가 나오는지(서술)
    res["dow_table"] = dow_table(base)
    res["abs_tue_asia"] = abs_tue(base)
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    dat = build()
    Y, X, A = dat["Y"], dat["X"], dat["A"]
    out = {}
    ok = np.isfinite(Y)
    # (a) 행 회계
    tot = sum(int(ok[:, j].sum()) for j in range(dat["M"]))
    out["a_rows"] = dict(sum_market=tot, total=int(ok.sum()), ok=tot == int(ok.sum()))
    # (b) 독립 재계산: 시장별 cell 평균에서 2x2 정규방정식을 손으로 다시 세운다
    d_list, w_list, a_list = [], [], []
    for j in range(dat["M"]):
        yj = Y[:, j]
        o = np.isfinite(yj)
        y1, y0 = yj[o & (X > 0)], yj[o & (X == 0)]
        n1, n0 = y1.size, y0.size
        w = n1 * n0 / (n1 + n0)
        d_list.append(y1.mean() - y0.mean())
        w_list.append(w)
        a_list.append(A[j])
    d = np.array(d_list); w = np.array(w_list); a = np.array(a_list)
    S11 = w.sum(); S12 = (w * a).sum(); S22 = (w * a * a).sum()
    T1 = (w * d).sum(); T2 = (w * a * d).sum()
    f_loop = (S11 * T2 - S12 * T1) / (S11 * S22 - S12 * S12)
    out["b_loop"] = dict(f_loop=round(float(f_loop), 6), f_formula=round(f_stat(Y, X, A), 6),
                         diff=float(abs(f_loop - f_stat(Y, X, A))))
    # (c) lstsq(시장 더미 + TUE + TUE×ASIA)와 대조 — 균형 날짜만
    keep = ok.all(axis=1)
    Yk, Xk = Y[keep], X[keep]
    Tk = Yk.shape[0]
    Dm = np.tile(np.eye(dat["M"]), (Tk, 1))
    inter = (Xk[:, None] * A[None, :]).reshape(-1)
    tue = np.repeat(Xk, dat["M"])
    Mx = np.c_[Dm, tue, inter]
    b, *_ = np.linalg.lstsq(Mx, Yk.reshape(-1), rcond=None)
    out["c_lstsq"] = dict(f_lstsq=round(float(b[-1]), 6),
                          f_balanced=round(f_stat(Yk, Xk, A), 6),
                          diff=float(abs(b[-1] - f_stat(Yk, Xk, A))))
    # (d) 주입: 아시아 화요일에 -20bp
    Y2 = Y.copy()
    Y2[(X[:, None] > 0) & ok & (A[None, :] > 0)] -= 20.0
    f2 = f_stat(Y2, X, A)
    out["d_inject"] = dict(f=round(f2, 6), base=round(f_stat(Y, X, A), 6),
                           delta=round(f2 - f_stat(Y, X, A), 6), target=-20.0,
                           ok=bool(abs(f2 - f_stat(Y, X, A) + 20.0) < 1e-6))
    # (e) 반대 부호 주입(비아시아 화요일 +20bp) → 부호 반전
    Y3 = Y.copy()
    Y3[(X[:, None] > 0) & ok & (A[None, :] == 0)] += 20.0
    out["e_inject_neg"] = dict(delta=round(f_stat(Y3, X, A) - f_stat(Y, X, A), 6), target=20.0)
    # (f) 지역 라벨 재배치 위약 분포 요약
    nd = p_null(dat, Bn=200, seed=SEED_S)
    f0 = f_stat(Y, X, A)
    out["f_null_perm"] = dict(n=200, mean=round(float(np.nanmean(nd)), 4),
                              sd=round(float(np.nanstd(nd, ddof=1)), 4),
                              hit_rate=round(float(np.mean(np.abs(nd) >= abs(f0))), 4))
    # (g) 마스크 구성: 화요일 비율, 요일 빈도
    out["g_mask"] = dict(share=round(float(X.mean()), 4),
                         dow_counts={str(k): int((dat["wd"] == k).sum()) for k in range(7)},
                         n_asia=int(A.sum()), n_total=int(dat["M"]))
    # (h) 구조: 시장별 화요일 수, 결측 0 확인(각 시장 첫·마지막 날)
    out["h_structure"] = dict(
        per={s: dict(n=dat["per"][s], tue=int((np.isfinite(Y[:, j]) & (X > 0)).sum()))
             for j, s in enumerate(dat["syms"])})
    # (i) 가중 항등: Σw = Σ n1 n0/(n1+n0) 재계산과 가중치 합
    out["i_weights"] = dict(sum_w=round(float(w.sum()), 4),
                            sum_w2=round(float((w * a * a).sum()), 4))
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        power()
    elif mode == "main":
        main()
    elif mode == "sens":
        sens()
    elif mode == "selftest":
        selftest()
    elif mode == "sp":
        print(json.dumps(sp_ref(), indent=1, ensure_ascii=False))
    else:
        raise SystemExit(f"unknown mode {mode}")
