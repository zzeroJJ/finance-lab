"""e509 — 분기 초(1~15일) 프리미엄이 비미국 15지수에서도 있는가(시장 고정효과 패널).

효과 단위 U12 새 표본: e169(Penman 분기 초 1–15일, S&P)를 비미국 15지수 패널로 다시 센다.

주 통계량 f = 시장 고정효과 회귀 y = a_m + f*mask + e 의 f, bp/일.
  f = sum_m w_m (a_m - b_m) / sum_m w_m,  w_m = n_m p_m (1-p_m),
  a_m = 분기 초 날 mask 행 평균, b_m = 그 밖 평균, p_m = mask 비율.
이 값은 이진 회귀변수에 대한 within(고정효과) 추정량과 정확히 같다.

사전등록: projects/astro/prereg.md §e509_quarter_start_panel.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 행 수만 출력한다(주 통계량 점값 없음).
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
SEED_B, SEED_P, SEED_S = 509001, 509002, 509003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
EUROPE = {"aex", "fchi", "gdaxi", "gsptse", "ibex", "ssmi", "ftse"}
QDAY = 15            # 분기 초 = 1~15일

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e509 §3.
DELTA = None


_CACHE = {}


def index_returns(path):
    key = str(path)
    if key in _CACHE:
        return _CACHE[key]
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
    _CACHE[key] = (d, r)
    return d, r


def mask_from_dates(d, qday=QDAY, all_months=False):
    """분기 초(1·4·7·10월 1~15일) 마스크. all_months면 모든 달 1~15일(위약용)."""
    dd = pd.DatetimeIndex(d)
    mo, day = dd.month.values, dd.day.values
    q = np.isin(mo, (1, 4, 7, 10)) if not all_months else np.ones(len(d), bool)
    return q & (day >= 1) & (day <= qday)


def build(subset=None, qday=QDAY, all_months=False, clip=False):
    rows_t, rows_y, rows_m, rows_g, per = [], [], [], [], {}
    syms = [s for s in SYMS if subset is None or s in subset]
    for k, s in enumerate(syms):
        d, r = index_returns(BUNDLE / f"{s}.csv")
        ok = (d >= np.datetime64(START)) & (d <= np.datetime64(END)) & np.isfinite(r)
        d, r = d[ok], r[ok]
        if len(r) < 100:
            continue
        rows_t.append(d.astype("int64"))
        rows_y.append(r)
        rows_m.append(mask_from_dates(d, qday, all_months))
        rows_g.append(np.full(len(r), k, int))
        per[s] = int(len(r))
    t = np.concatenate(rows_t)
    y = np.concatenate(rows_y)
    m = np.concatenate(rows_m)
    g = np.concatenate(rows_g)
    order = np.argsort(t, kind="stable")
    t, y, m, g = t[order], y[order], m[order], g[order]
    if clip:
        y = y.copy()
        y[np.abs(y) > 1500] = np.nan
    t0 = t.min()
    blk = (t - t0) // BLOCKD                       # 달력일 21일 블록
    _, blk = np.unique(blk, return_inverse=True)   # 연속 정수화
    return dict(t=t, y=y, m=m, g=g, blk=blk, nblk=int(blk.max()) + 1,
                nm=int(g.max()) + 1, dates=(int(t.min()), int(t.max())),
                syms=list(per), per=per)


def f_stat(y, m, g, nm):
    ok = np.isfinite(y)
    if ok.sum() < 100:
        return np.nan
    yy, mm, gg = y[ok], m[ok], g[ok]
    n = np.bincount(gg, minlength=nm).astype(float)
    sm = np.bincount(gg[mm], minlength=nm).astype(float)
    sym = np.bincount(gg[mm], weights=yy[mm], minlength=nm)
    tot = np.bincount(gg, weights=yy, minlength=nm)
    sn = n - sm
    if np.any(sm < 2) or np.any(sn < 2):
        keep = (sm >= 2) & (sn >= 2)
        if keep.sum() == 0:
            return np.nan
        n, sm, sym, tot, sn = n[keep], sm[keep], sym[keep], tot[keep], sn[keep]
    a = sym / sm
    b = (tot - sym) / sn
    p = sm / n
    w = n * p * (1 - p)
    return float(np.sum(w * (a - b)) / np.sum(w))


def boot(dat, Bn=B, seed=SEED_B):
    rng = np.random.default_rng(seed)
    nb = dat["nblk"]
    parts = [np.where(dat["blk"] == b)[0] for b in range(nb)]
    out = np.empty(Bn)
    for i in range(Bn):
        pick = rng.integers(0, nb, nb)
        idx = np.concatenate([parts[p] for p in pick]) if nb < 4000 else None
        out[i] = f_stat(dat["y"][idx], dat["m"][idx], dat["g"][idx], dat["nm"])
    return out


def p_boot(draws, f):
    """귀무중심화: |f* - f| >= |f| (e503 교훈)."""
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d - f) >= abs(f))))


def shift_mask(dat, k):
    """관측 날짜를 k일 미래로 옮겨 분기 초 라벨을 다시 붙인다(구조 유지, 달력 정렬 파괴)."""
    d = dat["t"].astype("datetime64[D]") + np.timedelta64(int(k), "D")
    return mask_from_dates(d)


def p_null(dat, Bn=B, seed=SEED_P, quarter=True):
    rng = np.random.default_rng(seed)
    span = (dat["dates"][1] - dat["dates"][0])
    out = np.empty(Bn)
    for i in range(Bn):
        m2 = shift_mask(dat, int(rng.integers(1, span)))
        out[i] = f_stat(dat["y"], m2, dat["g"], dat["nm"])
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(dat, split=SPLIT):
    cut = np.datetime64(split).astype("int64")
    m1 = dat["t"] < cut
    f1 = f_stat(dat["y"][m1], dat["m"][m1], dat["g"][m1], dat["nm"])
    f2 = f_stat(dat["y"][~m1], dat["m"][~m1], dat["g"][~m1], dat["nm"])
    return f1, f2, int(m1.sum()), int((~m1).sum())


def sp_ref():
    """S&P500 같은 정의 참조(판정 밖)와 창 사고보유."""
    d, r = index_returns(BUNDLE / "gspc.csv")
    out = {}
    for tag, a, b in (("panel_window", START, END), ("long", "1928-01-03", END)):
        ok = (d >= np.datetime64(a)) & (d <= np.datetime64(b)) & np.isfinite(r)
        dd, rr = d[ok], r[ok]
        mk = mask_from_dates(dd)
        f = float(rr[mk].mean() - rr[~mk].mean())
        c = np.exp(np.cumsum(rr) / 1e4) * 100
        yrs = (dd[-1] - dd[0]).astype(int) / 365.25
        cagr = (c[-1] / c[0]) ** (1 / yrs) - 1
        dd_pk = np.maximum.accumulate(c)
        mdd = float((c / dd_pk - 1).min())
        out[tag] = dict(start=str(dd[0]), end=str(dd[-1]), n=int(rr.size), n_mask=int(mk.sum()),
                        f=round(f, 4), cagr=round(100 * cagr, 4), mdd=round(100 * mdd, 4),
                        multiple=round(float(c[-1] / c[0]), 4))
    return out


def power():
    dat = build()
    bd = boot(dat)
    y, m = dat["y"], dat["m"]
    ok = np.isfinite(y)
    se = float(np.nanstd(bd, ddof=1))
    out = dict(n_rows=int(ok.sum()), n_mask_rows=int((m & ok).sum()),
               w_mask=round(100 * float((m & ok).sum()) / ok.sum(), 3),
               n_markets=dat["nm"], per=dat["per"],
               sd_y=round(float(np.std(y[ok], ddof=1)), 4),
               sd_mask=round(float(np.std(y[m & ok], ddof=1)), 4),
               sd_non=round(float(np.std(y[~m & ok], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               dates=[str(np.datetime64(dat["dates"][0], "D")),
                      str(np.datetime64(dat["dates"][1], "D"))])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=None):
    dat = build()
    y, m, g = dat["y"], dat["m"], dat["g"]
    f = f_stat(y, m, g, dat["nm"])
    bd = boot(dat)
    nd = p_null(dat)
    pb = p_boot(bd, f)
    pn = p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, r1, r2 = halves(dat)
    market = {}
    for k, s in enumerate(dat["syms"]):
        mk = g == k
        a = y[mk & m & np.isfinite(y)]
        b = y[mk & ~m & np.isfinite(y)]
        market[s] = dict(n=int(a.size + b.size), n_mask=int(a.size),
                         f=round(float(a.mean() - b.mean()), 4))
    ok = np.isfinite(y)
    out = dict(f=round(f, 4), p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4), se=round(se, 4), mde=round(K_MDE * se, 4),
               ci=[round(f - 1.96 * se, 4), round(f + 1.96 * se, 4)],
               half1=round(h1, 4), half2=round(h2, 4), n_rows_half1=r1, n_rows_half2=r2,
               n_rows=int(ok.sum()), n_mask_rows=int((m & ok).sum()),
               w_mask=round(100 * float((m & ok).sum()) / ok.sum(), 3),
               n_markets=dat["nm"],
               boot_med=round(float(np.nanmedian(bd)), 4),
               pos_markets=int(sum(1 for v in market.values() if v["f"] > 0)),
               delta=delta, market=market, dates=[str(np.datetime64(dat["dates"][0], "D")),
                                                  str(np.datetime64(dat["dates"][1], "D"))])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    res = {}

    def row(dat, tag, **kw):
        f = f_stat(dat["y"], dat["m"], dat["g"], dat["nm"])
        bd = boot(dat)
        ok = np.isfinite(dat["y"])
        res[tag] = dict(f=round(f, 4), p_boot=round(p_boot(bd, f), 4),
                        se=round(float(np.nanstd(bd, ddof=1)), 4),
                        n_rows=int(ok.sum()), n_mask=int((dat["m"] & ok).sum()), **kw)

    row(build(subset=ASIA), "asia")
    row(build(subset=EUROPE), "europe")
    row(build(qday=10), "qday10")
    row(build(qday=20), "qday20")
    row(build(all_months=True), "allmon_1_15")
    row(build(clip=True), "clip1500")
    d90 = build()
    cut = np.datetime64("1990-01-01").astype("int64")
    k = d90["t"] >= cut
    d90 = {kk: (vv[k] if isinstance(vv, np.ndarray) else vv) for kk, vv in d90.items()}
    d90["blk"] = np.unique(d90["blk"], return_inverse=True)[1]
    d90["nblk"] = int(d90["blk"].max()) + 1
    row(d90, "from1990")
    d2k = build()
    k = d2k["t"] >= np.datetime64("2000-01-01").astype("int64")
    d2k = {kk: (vv[k] if isinstance(vv, np.ndarray) else vv) for kk, vv in d2k.items()}
    d2k["blk"] = np.unique(d2k["blk"], return_inverse=True)[1]
    d2k["nblk"] = int(d2k["blk"].max()) + 1
    row(d2k, "from2000")
    # 위기 두 해 제외(2008, 2020)
    dc = build()
    yr = pd.DatetimeIndex(dc["t"].astype("datetime64[D]")).year.values
    k = ~np.isin(yr, (2008, 2020))
    dc = {kk: (vv[k] if isinstance(vv, np.ndarray) else vv) for kk, vv in dc.items()}
    dc["blk"] = np.unique(dc["blk"], return_inverse=True)[1]
    dc["nblk"] = int(dc["blk"].max()) + 1
    row(dc, "no2008_2020")
    row(build(subset=set(SYMS) - {"bsesn", "bvsp", "gsptse"}), "core12")
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    dat = build()
    out = {}
    y, m, g, nm = dat["y"], dat["m"], dat["g"], dat["nm"]
    ok = np.isfinite(y)
    # (a) 행 회계
    tot = sum(int(((g == k) & ok).sum()) for k in range(nm))
    out["a_rows"] = dict(sum_market=tot, total=int(ok.sum()), ok=tot == int(ok.sum()))
    # (b) 독립 재계산(dict 루프)
    agg = {}
    for i in range(y.size):
        if not ok[i]:
            continue
        k = int(g[i])
        s = agg.setdefault(k, [0, 0, 0.0, 0.0])
        s[0] += 1
        s[3] += y[i]
        if m[i]:
            s[1] += 1
            s[2] += y[i]
    num, den = 0.0, 0.0
    for k, (n, sm, sym, toty) in agg.items():
        if sm < 2 or n - sm < 2:
            continue
        a = sym / sm
        b = (toty - sym) / (n - sm)
        p = sm / n
        w = n * p * (1 - p)
        num += w * (a - b)
        den += w
    f0 = num / den
    f1 = f_stat(y, m, g, nm)
    out["b_recompute"] = dict(diff=float(abs(f0 - f1)), ok=abs(f0 - f1) <= 1e-9)
    # (c) 주입 +10bp
    y2 = y.copy()
    y2[m & ok] += 10.0
    out["c_inject"] = dict(f=round(f_stat(y2, m, g, nm), 6),
                           ok=abs(f_stat(y2, m, g, nm) - f1 - 10.0) < 1e-6)
    # (d) 부호 반전
    out["d_sign"] = dict(sum=float(f_stat(-y, m, g, nm) + f1),
                         ok=abs(f_stat(-y, m, g, nm) + f1) < 1e-9)
    # (e) 구조: 연도별 mask 날짜 수
    vals = []
    for k in range(nm):
        sel = g == k
        dd = pd.DatetimeIndex(dat["t"][sel].astype("datetime64[D]"))
        u = np.unique(dd[m[sel]])
        yr = u.astype("datetime64[Y]").astype(int) + 1970
        for y0 in np.unique(yr):
            if y0 < 2026:
                vals.append(int((yr == y0).sum()))
    vals = np.array(vals)
    out["e_structure"] = dict(min=int(vals.min()), max=int(vals.max()),
                              median=float(np.median(vals)),
                              ok=bool(vals.min() >= 56 and vals.max() <= 64))
    # (f) 위약 오검출
    rng = np.random.default_rng(SEED_S)
    span = dat["dates"][1] - dat["dates"][0]
    hits = 0
    for i in range(40):
        m2 = shift_mask(dat, int(rng.integers(1, span)))
        if abs(f_stat(y, m2, g, nm)) >= abs(f1):
            hits += 1
    out["f_placebo"] = dict(hits=hits, of=40, ok=hits / 40 <= 0.10)
    # (g) 부트 SE
    bd = boot(dat)
    se = float(np.nanstd(bd, ddof=1))
    out["g_boot"] = dict(se=round(se, 4), med=round(float(np.nanmedian(bd)), 4),
                         ok=bool(np.isfinite(se) and se > 0 and abs(np.nanmedian(bd) - f1) <= 1.0))
    # (h) 날짜 단조·간격
    bad, gmax = 0, 0
    for k in range(nm):
        t = dat["t"][g == k]
        if np.any(np.diff(t) <= 0):
            bad += 1
        gmax = max(gmax, float(np.max(np.diff(t))))
    out["h_order"] = dict(unsorted_markets=bad, max_gap_days=round(gmax, 1), ok=bad == 0 and gmax <= 20)
    # (i) mask 비율
    per = {}
    for k in range(nm):
        mk = (g == k) & ok
        per[dat["syms"][k]] = round(float(m[mk].mean()), 4)
    out["i_density"] = dict(per=per, min=min(per.values()), max=max(per.values()),
                            ok=bool(min(per.values()) >= 0.14 and max(per.values()) <= 0.19))
    out["passed"] = int(sum(1 for k, v in out.items() if isinstance(v, dict) and v.get("ok")))
    print(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item()))
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    if mode == "power":
        power()
    elif mode == "main":
        main(DELTA)
    elif mode == "sens":
        sens()
    elif mode == "selftest":
        selftest()
    elif mode == "sp":
        print(json.dumps(sp_ref(), indent=1, ensure_ascii=False))
