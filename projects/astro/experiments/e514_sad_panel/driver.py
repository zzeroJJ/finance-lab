"""e514 — 계절성 우울(SAD) 겨울 프리미엄이 비미국 15지수 패널에도 있는가.

효과 단위 U21 새 표본: e144(가을·겨울 구간 수익, S&P)를 비미국 15지수로 다시 센다.

주 통계량 f = 시장 고정효과 회귀 y = a_m + f*mask + e 의 f, bp/일.
  f = sum_m w_m (a_m - b_m) / sum_m w_m,  w_m = n_m p_m (1-p_m),
  a_m = 겨울(11~2월) 행 평균, b_m = 그 밖 평균, p_m = mask 비율.

사전등록: projects/astro/prereg.md §e514_sad_panel.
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
GAPMAX = 10
RCLIP = 2500.0
BLOCKD = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 514001, 514002, 514003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
SOUTH = {"axjo", "bvsp"}                 # 남반구: 계절이 뒤집힌다
WINTER = (11, 12, 1, 2)                  # 북반구 겨울(4개월)

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e514 §3.
DELTA = 6.00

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


def mask_from_dates(d, months=WINTER, summer=False):
    """겨울(11~2월) 마스크. summer=True면 5~8월(남반구 겨울·북반구 여름)."""
    mo = pd.DatetimeIndex(d).month.values
    return np.isin(mo, (5, 6, 7, 8) if summer else months)


def build(subset=None, months=WINTER, summer=False, clip=False, start=START, end=END):
    rows_t, rows_y, rows_m, rows_g, per = [], [], [], [], {}
    syms = [s for s in SYMS if subset is None or s in subset]
    for k, s in enumerate(syms):
        d, r = index_returns(BUNDLE / f"{s}.csv")
        ok = (d >= np.datetime64(start)) & (d <= np.datetime64(end)) & np.isfinite(r)
        d, r = d[ok], r[ok]
        if len(r) < 100:
            continue
        rows_t.append(d.astype("int64"))
        rows_y.append(r)
        rows_m.append(mask_from_dates(d, months, summer))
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
    blk = (t - t0) // BLOCKD
    _, blk = np.unique(blk, return_inverse=True)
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
        idx = np.concatenate([parts[p] for p in pick])
        out[i] = f_stat(dat["y"][idx], dat["m"][idx], dat["g"][idx], dat["nm"])
    return out


def p_boot(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d - f) >= abs(f))))


def p_null(dat, Bn=B, seed=SEED_P, summer=False):
    """날짜를 k일 미래로 밀어 라벨을 다시 붙인다(계절 구조 유지, 달력 정렬 파괴)."""
    rng = np.random.default_rng(seed)
    span = dat["dates"][1] - dat["dates"][0]
    out = np.empty(Bn)
    for i in range(Bn):
        d2 = dat["t"].astype("datetime64[D]") + np.timedelta64(int(rng.integers(1, span)), "D")
        m2 = mask_from_dates(d2, summer=summer)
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
        mdd = float((c / np.maximum.accumulate(c) - 1).min())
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


def main(delta=DELTA):
    dat = build()
    y, m, g = dat["y"], dat["m"], dat["g"]
    f = f_stat(y, m, g, dat["nm"])
    bd = boot(dat)
    nd = p_null(dat)
    pb, pn = p_boot(bd, f), p_two(nd, f)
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
               n_markets=dat["nm"], boot_med=round(float(np.nanmedian(bd)), 4),
               pos_markets=int(sum(1 for v in market.values() if v["f"] > 0)),
               delta=delta, market=market,
               dates=[str(np.datetime64(dat["dates"][0], "D")),
                      str(np.datetime64(dat["dates"][1], "D"))])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    out = {}
    def run(tag, **kw):
        dat = build(**kw)
        bd = boot(dat)
        out[tag] = dict(f=round(f_stat(dat["y"], dat["m"], dat["g"], dat["nm"]), 4),
                        se=round(float(np.nanstd(bd, ddof=1)), 4),
                        n=int(np.isfinite(dat["y"]).sum()))
    run("north_only", subset=[s for s in SYMS if s not in SOUTH])
    run("south_winter", subset=sorted(SOUTH), summer=True)
    run("south_summer", subset=sorted(SOUTH))
    run("autumn_winter", months=(9, 10, 11, 12, 1, 2))
    # 겨울 대 여름 대조(같은 4개월 창, 계절만 뒤집음)
    dw = build(); ds = build(summer=True)
    f_w = f_stat(dw["y"], dw["m"], dw["g"], dw["nm"])
    f_s = f_stat(ds["y"], ds["m"], ds["g"], ds["nm"])
    out["winter_vs_summer"] = dict(f=round(f_w - f_s, 4), f_winter=round(f_w, 4),
                                   f_summer=round(f_s, 4),
                                   n=int(np.isfinite(dw["y"]).sum()))
    run("clip1500", clip=True)
    run("y1990", start="1990-01-02")
    run("y2000", start="2000-01-03")
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "power"
    if cmd == "power":
        power()
    elif cmd == "main":
        main(float(sys.argv[2]) if len(sys.argv) > 2 else DELTA)
    elif cmd == "sens":
        sens()
    else:
        print("unknown", cmd)
