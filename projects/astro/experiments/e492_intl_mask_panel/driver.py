"""e492 — A9 달력 마스크 6개가 비미국 15지수에서도 일별 프리미엄을 내는가(시장 고정효과 패널).

주 통계량 f = (마스크일 시장별 평균초과수익의 패널 평균) - (비마스크일 같은 값), bp/일.
시장별 평균을 먼저 빼므로 f는 시장 간 수준차가 아니라 같은 시장 안의 달력 차이다.

사전등록: projects/astro/prereg.md §e492_intl_mask_panel.
사용: python driver.py [power|main|sens|selftest]
power 모드는 SD·SE·MDE와 일수만 출력한다(주 통계량 점값 없음).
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
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_T, SEED_S = 492001, 492002, 492003, 492004

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}
NAMES = ["TOM", "SANTA", "T7", "WOM1xDOWF", "WOM1xDOWW", "WOM5xDOWW"]

# δ* 는 검정력 점검(SE·MDE만) 뒤 아래 값을 잠근다. prereg.md e492 §3.
DELTA = None


def load_masks():
    """S&P 달력과 A9 마스크 6개. e458 build()를 그대로 쓴다(정의 재사용, 값 재계산 아님)."""
    import importlib.util
    p = D.parent / "e458_phpre_book_marginal" / "driver.py"
    s = importlib.util.spec_from_file_location("e458d", p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    dates, r, masks, rfb, sha, miss = m.build()
    x = dates.astype("datetime64[D]")
    keep = (x >= np.datetime64(START)) & (x <= np.datetime64(END))
    dm = {k: masks[k][keep] for k in masks}
    U = np.zeros(int(keep.sum()), bool)
    for k in NAMES:
        U |= dm[k]
    return x[keep], dm, U, sha


_CACHE = {}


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


def build(drop_masks=(), subset=None):
    spd, dm, U, sha = load_masks()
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
        yy = yy - yy.mean()          # 시장 고정효과: 시장 평균 제거
        rows_d.append(ii)
        rows_y.append(yy)
        per[s] = len(yy)
    di = np.concatenate(rows_d)
    y = np.concatenate(rows_y)
    order = np.argsort(di, kind="stable")
    di, y = di[order], y[order]
    off = np.searchsorted(di, np.arange(len(spd) + 1))
    return dict(spd=spd, U=U, di=di, y=y, off=off, rows_per_date=np.diff(off), per=per,
                n_dates=len(spd), syms=list(per), sha=sha)


def f_stat(y, flag):
    ok = np.isfinite(y)
    a, b = flag & ok, (~flag) & ok
    if a.sum() < 2 or b.sum() < 2:
        return np.nan
    return float(y[a].mean() - y[b].mean())


def pool(dat, didx):
    """선택한 날짜(중복 허용)의 패널 행만 모아 y와 flag를 돌려준다."""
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
    """마스크 달력을 원형 이동해 구조(군집·밀도)는 두고 달력 정렬만 깬다."""
    rng = np.random.default_rng(seed)
    n = dat["n_dates"]
    y, flag0 = pool(dat, np.arange(n))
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
    f1 = f_stat(y[m1], flag0[m1])
    f2 = f_stat(y[m2], flag0[m2])
    return f1, f2, int(m1.sum()), int(m2.sum())


def power():
    dat = build()
    bd = boot(dat)
    f = f_stat(*pool(dat, np.arange(dat["n_dates"])))
    y, flag = pool(dat, np.arange(dat["n_dates"]))
    n, nm = y.size, int(flag.sum())
    out = dict(n_dates=dat["n_dates"], n_rows=n, n_mask_rows=nm,
               n_mask_dates=int(dat["U"].sum()),
               sd_y=round(float(np.std(y, ddof=1)), 4),
               sd_mask=round(float(np.std(y[flag], ddof=1)), 4),
               sd_non=round(float(np.std(y[~flag], ddof=1)), 4),
               se_boot=round(float(np.nanstd(bd, ddof=1)), 4),
               mde=round(K_MDE * float(np.nanstd(bd, ddof=1)), 4),
               per=dat["per"], dates=[str(dat["spd"][0]), str(dat["spd"][-1])])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def main(delta=None):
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
               n_dates=n, n_rows=y.size, n_mask_rows=int(flag.sum()),
               n_mask_dates=int(dat["U"].sum()),
               w_mask=round(100 * flag.sum() / y.size, 3),
               mean_mask=round(float(y[flag].mean()), 4),
               mean_non=round(float(y[~flag].mean()), 4),
               boot_med=round(float(np.nanmedian(bd)), 4),
               pos_markets=int(np.sum(np.array(ms) > 0)), n_markets=len(ms),
               delta=DELTA, per=per, market=market,
               dates=[str(dat["spd"][0]), str(dat["spd"][-1])])
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


def sens():
    dat = build()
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
        subset = None if not kw.get("noasia") else set(dat["syms"]) - ASIA
        d2 = build(drop_masks=list(drop), subset=subset)
        if kw.get("clip"):
            d2 = dict(d2)
            yy = d2["y"].copy()
            yy[np.abs(yy) > 1500] = np.nan
            d2["y"] = yy
        f = f_stat(*pool(d2, np.arange(d2["n_dates"])))
        bd = boot(d2, block=kw.get("block", BLOCK))
        res[name] = dict(f=round(f, 4), p_boot=round(p_boot(bd), 4),
                         se=round(float(np.nanstd(bd, ddof=1)), 4),
                         n_mask_rows=int(pool(d2, np.arange(d2["n_dates"]))[1].sum()))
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
    # (b) 시장 평균 제거 확인: 각 시장 y 평균이 0
    mkt_mean = []
    for s in dat["syms"]:
        p2 = build(subset={s})
        yy, _ = pool(p2, np.arange(n))
        mkt_mean.append(abs(float(yy.mean())))
    out["b_market_mean_max"] = round(max(mkt_mean), 10)
    # (c) 표본 밖 날짜 비율: 시장 날짜 중 S&P 달력에 없는 날
    lost = {}
    for s in dat["syms"]:
        dd, rr = index_returns(s)
        ok = np.isfinite(rr) & (dd >= np.datetime64(START)) & (dd <= np.datetime64(END))
        where = {d: i for i, d in enumerate(dat["spd"])}
        hit = np.array([x in where for x in dd[ok]])
        lost[s] = dict(n=int(ok.sum()), in_sp=int(hit.sum()))
    out["c_lost"] = lost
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
    # (e) 주입 검출: 마스크일 y에 +25bp 주입
    y3 = y.copy()
    y3[flag] += 25.0
    out["e_inject"] = round(f_stat(y3, flag) - f_stat(y, flag) - 25.0, 10)
    # (f) 같은 시드 재현
    b1 = boot(dat, Bn=100, seed=SEED_S)
    b2 = boot(dat, Bn=100, seed=SEED_S)
    out["f_same_seed"] = float(np.max(np.abs(b1 - b2))) if np.isfinite(b1).all() else None
    # (g) 부트스트랩 평균이 점값 근처인지
    bd = boot(dat, Bn=400, seed=SEED_S + 1)
    out["g_boot_med_minus_f"] = round(float(np.nanmedian(bd) - f_stat(y, flag)), 4)
    print(json.dumps(out, indent=1, ensure_ascii=False))
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "main"
    {"power": power, "main": main, "sens": sens, "selftest": selftest}[cmd]()
