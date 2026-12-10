"""e501 — A9 6마스크 프리미엄은 최근 15년 전 지구 패널에서 남아 있는가.

e492(1980~2026 비미국 15지수 패널 f +9.588bp, MDE 6.28)의 설계를 최근 창에 그대로
적용한다. 미국 단독 최근 창은 e498에서 +3.78bp(SE 4.06, MDE 11.4)로 판별 불가였다.
패널로 검정력을 올려 최근 15년에 프리미엄이 남았는지 판정한다.

주 통계량 f = (마스크일 패널 평균초과수익) - (비마스크일 같은 값), bp/일.
시장별 창 안 평균을 빼므로 f는 시장 간 수준차가 아니라 같은 시장 안의 달력 차다.

사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE·일수만 출력한다(주 통계량 점값 없음).
"""
import sys, json
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).parent
ROOT = D.parents[3]
BUNDLE = ROOT / "data" / "raw" / "global_index_bundle_20261022"

START, END = "2000-01-03", "2026-10-22"
SPLIT = "2013-01-01"
W_FULL = ("1980-01-02", "2026-10-22")
GAPMAX = 10
RCLIP = 2500.0
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_T, SEED_S = 501001, 501002, 501003, 501004

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md §e501_recent_panel §3.
DELTA = 7.00

_CACHE = {}


def load_masks(start=START, end=END):
    """S&P 달력과 A9 마스크 6개. e458 build()를 그대로 쓴다(정의 재사용)."""
    import importlib.util
    p = D.parent / "e458_phpre_book_marginal" / "driver.py"
    s = importlib.util.spec_from_file_location("e458d", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    dates, r, masks, rfb, sha, miss = m.build()
    x = dates.astype("datetime64[D]")
    keep = (x >= np.datetime64(start)) & (x <= np.datetime64(end))
    dm = {k: masks[k][keep] for k in masks}
    U = np.zeros(int(keep.sum()), bool)
    for k in NAMES:
        U |= dm[k]
    return x[keep], r[keep], dm, U, sha


def index_returns(sym):
    if sym in _CACHE:
        return _CACHE[sym]
    df = pd.read_csv(BUNDLE / f"{sym}.csv", parse_dates=["Date"])[["Date", "Close"]]
    df = df.dropna().sort_values("Date").drop_duplicates("Date")
    d = df["Date"].values.astype("datetime64[D]")
    c = df["Close"].values.astype(float)
    r = np.full(len(d), np.nan)
    if len(d) > 1:
        step = np.r_[9999, np.diff(d).astype(int)]
        r[1:] = 1e4 * np.log(c[1:] / c[:-1])
        r[step > GAPMAX] = np.nan
    r[np.abs(r) > RCLIP] = np.nan
    _CACHE[sym] = (d, r)
    return d, r


def build(start=START, end=END, drop_masks=(), subset=None):
    spd, spr, dm, U, sha = load_masks(start, end)
    if drop_masks:
        U = np.zeros(len(spd), bool)
        for k in NAMES:
            if k not in drop_masks:
                U |= dm[k]
    where = {d: i for i, d in enumerate(spd)}
    syms = [s for s in SYMS if subset is None or s in subset]
    rows_d, rows_y, per = [], [], {}
    for s in syms:
        d, r = index_returns(s)
        idx = np.array([where.get(x, -1) for x in d], dtype=int)
        ok = (idx >= 0) & np.isfinite(r)
        ii, yy = idx[ok], r[ok]
        if len(yy) < 100:
            continue
        yy = yy - yy.mean()
        rows_d.append(ii)
        rows_y.append(yy)
        per[s] = len(yy)
    di = np.concatenate(rows_d)
    y = np.concatenate(rows_y)
    order = np.argsort(di, kind="stable")
    di, y = di[order], y[order]
    off = np.searchsorted(di, np.arange(len(spd) + 1))
    return dict(spd=spd, spr=spr, U=U, di=di, y=y, off=off,
                rows_per_date=np.diff(off), per=per, n_dates=len(spd),
                syms=list(per), sha=sha)


def f_stat(y, flag):
    ok = np.isfinite(y)
    a, b = flag & ok, (~flag) & ok
    if a.sum() < 2 or b.sum() < 2:
        return np.nan
    return float(y[a].mean() - y[b].mean())


def pool(dat, didx):
    starts = dat["off"][didx]
    lens = dat["rows_per_date"][didx]
    tot = int(lens.sum())
    if tot == 0:
        return np.empty(0), np.empty(0, bool)
    base = starts - np.r_[0, np.cumsum(lens)[:-1]]
    rows = np.repeat(base, lens) + np.arange(tot)
    return dat["y"][rows], np.repeat(dat["U"][didx], lens)


def boot(dat, Bn=B, seed=SEED_B, block=BLOCK):
    rng = np.random.default_rng(seed)
    n = dat["n_dates"]
    nb = int(np.ceil(n / block))
    out = np.empty(Bn)
    for i in range(Bn):
        st = rng.integers(0, n, nb)
        ii = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        y, flag = pool(dat, ii)
        out[i] = f_stat(y, flag)
    return out


def p_boot(draws):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, 2.0 * min(np.mean(d <= 0.0), np.mean(d >= 0.0))))


def p_null(dat, Bn=B, seed=SEED_P):
    rng = np.random.default_rng(seed)
    n = dat["n_dates"]
    y, _ = pool(dat, np.arange(n))
    out = np.empty(Bn)
    for i in range(Bn):
        s = int(rng.integers(1, n))
        out[i] = f_stat(y, np.roll(dat["U"], s)[dat["di"]])
    return out


def p_two(draws, f):
    d = draws[np.isfinite(draws)]
    return float(min(1.0, np.mean(np.abs(d) >= abs(f))))


def halves(dat, split=SPLIT):
    x = dat["spd"]
    n = dat["n_dates"]
    y, flag0 = pool(dat, np.arange(n))
    cut = int(np.searchsorted(x, np.datetime64(split)))
    m1 = (dat["di"] < cut)
    m2 = ~m1
    return (f_stat(y[m1], flag0[m1]), f_stat(y[m2], flag0[m2]),
            int(m1.sum()), int(m2.sum()))


def us_ref(start=START, end=END, split=SPLIT):
    """같은 창 미국 S&P(가격지수, 배당 없음) 참조값. 판정에 쓰지 않는다."""
    x, r, dm, U, sha = load_masks(start, end)
    f = float(r[U].mean() - r[~U].mean())
    xd = x.astype("datetime64[D]")
    cut = int(np.searchsorted(xd, np.datetime64(split)))
    f1 = float(r[:cut][U[:cut]].mean() - r[:cut][~U[:cut]].mean())
    f2 = float(r[cut:][U[cut:]].mean() - r[cut:][~U[cut:]].mean())
    se = float(np.sqrt(r[U].var(ddof=1) / U.sum() + r[~U].var(ddof=1) / (~U).sum()))
    return dict(f=round(f, 4), half1=round(f1, 4), half2=round(f2, 4),
                se_iid=round(se, 4), mde_iid=round(K_MDE * se, 4),
                n_mask_days=int(U.sum()), n_days=int(len(U)))


def power():
    dat = build()
    bd = boot(dat)
    y, flag = pool(dat, np.arange(dat["n_dates"]))
    se = float(np.nanstd(bd, ddof=1))
    out = dict(n_dates=dat["n_dates"], n_rows=int(y.size), n_mask_rows=int(flag.sum()),
               w_mask_rows=round(100 * float(flag.sum()) / y.size, 3),
               n_mask_dates=int(dat["U"].sum()),
               w_mask_dates=round(100 * float(dat["U"].mean()), 3),
               sd_y=round(float(np.std(y, ddof=1)), 4),
               sd_mask=round(float(np.std(y[flag], ddof=1)), 4),
               sd_non=round(float(np.std(y[~flag], ddof=1)), 4),
               se_boot=round(se, 4), mde=round(K_MDE * se, 4),
               per=dat["per"], dates=[str(dat["spd"][0]), str(dat["spd"][-1])])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=DELTA):
    dat = build()
    n = dat["n_dates"]
    y, flag = pool(dat, np.arange(n))
    f = f_stat(y, flag)
    bd = boot(dat)
    nd = p_null(dat)
    pb = p_boot(bd)
    pn = p_two(nd, f)
    se = float(np.nanstd(bd, ddof=1))
    h1, h2, r1, r2 = halves(dat)
    per = {}
    for k in NAMES:
        d2 = build(drop_masks=[j for j in NAMES if j != k])
        yy, ff = pool(d2, np.arange(n))
        per[k] = dict(n_mask_dates=int(d2["U"].sum()), f=round(f_stat(yy, ff), 4))
    market = {}
    for s in dat["syms"]:
        p2 = build(subset={s})
        yy, ff = pool(p2, np.arange(n))
        market[s] = dict(n=int(yy.size), n_mask=int(ff.sum()), f=round(f_stat(yy, ff), 4))
    ms = [v["f"] for v in market.values() if np.isfinite(v["f"])]
    out = dict(f=round(f, 4), p_boot=round(pb, 4), p_null=round(pn, 4),
               p_main=round(max(pb, pn), 4), se=round(se, 4), mde=round(K_MDE * se, 4),
               half1=round(h1, 4), half2=round(h2, 4), n_rows_half1=r1, n_rows_half2=r2,
               n_dates=n, n_rows=int(y.size), n_mask_rows=int(flag.sum()),
               n_mask_dates=int(dat["U"].sum()),
               w_mask=round(100 * float(flag.sum()) / y.size, 3),
               mean_mask=round(float(y[flag].mean()), 4),
               mean_non=round(float(y[~flag].mean()), 4),
               boot_med=round(float(np.nanmedian(bd)), 4),
               pos_markets=int(np.sum(np.array(ms) > 0)), n_markets=len(ms),
               delta=delta, per=per, market=market,
               us=us_ref(), dates=[str(dat["spd"][0]), str(dat["spd"][-1])])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    res = {}
    variants = {
        "block63": dict(block=63),
        "clip1500": dict(clip=True),
        "noTOM": dict(drop=("TOM",)),
        "noWOM": dict(drop=("WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW")),
        "noAsia": dict(noasia=True),
    }
    for name, kw in variants.items():
        drop = kw.get("drop", ())
        subset = None if not kw.get("noasia") else set(SYMS) - ASIA
        d2 = build(drop_masks=list(drop), subset=subset)
        if kw.get("clip"):
            d2 = dict(d2)
            yy = d2["y"].copy()
            yy[np.abs(yy) > 1500] = np.nan
            d2["y"] = yy
        y, flag = pool(d2, np.arange(d2["n_dates"]))
        bd = boot(d2, block=kw.get("block", BLOCK))
        res[name] = dict(f=round(f_stat(y, flag), 4), p_boot=round(p_boot(bd), 4),
                         se=round(float(np.nanstd(bd, ddof=1)), 4),
                         n_mask_rows=int(flag.sum()))
    windows = {
        "w2015": ("2015-01-02", END),
        "w2018": ("2018-01-02", END),
        "w2020": ("2020-01-02", END),
        "full1980": W_FULL,
    }
    for name, (a, b) in windows.items():
        d2 = build(start=a, end=b)
        y, flag = pool(d2, np.arange(d2["n_dates"]))
        bd = boot(d2)
        res[name] = dict(f=round(f_stat(y, flag), 4), p_boot=round(p_boot(bd), 4),
                         se=round(float(np.nanstd(bd, ddof=1)), 4),
                         mde=round(K_MDE * float(np.nanstd(bd, ddof=1)), 4),
                         n_mask_rows=int(flag.sum()), n_dates=d2["n_dates"])
    print(json.dumps(res, indent=1, ensure_ascii=False))
    return res


def selftest():
    dat = build()
    n = dat["n_dates"]
    out = {}
    y, flag = pool(dat, np.arange(n))
    # (a) 부분표본 항등: 한 시장 패널 f는 원 수익률로 직접 센 값과 같다
    s = "ks11"
    d2 = build(subset={s})
    y2, f2 = pool(d2, np.arange(n))
    dd, rr = index_returns(s)
    where = {d: i for i, d in enumerate(dat["spd"])}
    sel = np.array([d in where for d in dd])
    mm = np.array([dat["U"][where[d]] if d in where else False for d in dd])
    okk = sel & np.isfinite(rr)
    direct = rr[okk & mm].mean() - rr[okk & ~mm].mean()
    out["a_subset_minus_direct"] = round(f_stat(y2, f2) - float(direct), 10)
    # (b) 시장 평균 제거 확인
    mkt_mean = []
    for s in dat["syms"]:
        p2 = build(subset={s})
        yy, _ = pool(p2, np.arange(n))
        mkt_mean.append(abs(float(yy.mean())))
    out["b_market_mean_max"] = round(max(mkt_mean), 10)
    # (c) 창 안 일수·마스크일 구성
    out["c_counts"] = dict(n_dates=n, n_rows=int(y.size), n_mask_rows=int(flag.sum()),
                           n_mask_dates=int(dat["U"].sum()),
                           per_max=max(dat["per"].values()), per_min=min(dat["per"].values()))
    # (d) 공정 귀무 위양성: 원형 이동 40회
    rng = np.random.default_rng(SEED_T)
    fp = 0
    for i in range(40):
        sft = int(rng.integers(1, n))
        out_i = f_stat(y, np.roll(dat["U"], sft)[dat["di"]])
        nd = p_null(dat, Bn=200, seed=SEED_T + 100 + i)
        if p_two(nd, out_i) < 0.05:
            fp += 1
    out["d_false_pos"] = f"{fp}/40"
    # (e) 주입 검출: 마스크일 y에 +25bp
    y3 = y.copy()
    y3[flag] += 25.0
    out["e_inject"] = round(f_stat(y3, flag) - f_stat(y, flag) - 25.0, 10)
    # (f) 같은 시드 재현
    b1 = boot(dat, Bn=100, seed=SEED_S)
    b2 = boot(dat, Bn=100, seed=SEED_S)
    out["f_same_seed"] = float(np.max(np.abs(b1 - b2))) if np.isfinite(b1).all() else None
    # (g) 부트 중앙값과 점값
    bd = boot(dat, Bn=400, seed=SEED_S + 1)
    out["g_boot_med_minus_f"] = round(float(np.nanmedian(bd)) - f_stat(y, flag), 4)
    # (h) 미국 참조 독립 재계산
    u = us_ref()
    x, r, dm, U, sha = load_masks()
    alt = float(np.mean(r[U]) - np.mean(r[~U]))
    out["h_us_diff"] = round(u["f"] - round(alt, 4), 10)
    out["h_us_n"] = dict(n_mask_days=u["n_mask_days"], n_days=u["n_days"])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[cmd]()
