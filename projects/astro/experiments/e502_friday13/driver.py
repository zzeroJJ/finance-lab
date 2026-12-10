"""e502 — 13일의 금요일 프리미엄이 비미국 15지수 패널에서 남는가.

문헌 후보 마지막 칸(e499 §6이 남긴 "13일의 금요일"). 단일 시장(S&P)은 100년치라도
관측이 160일 남짓이라 검정력이 없으므로, 비미국 15지수 패널로 검정력을 올려 잰다.

주 통계량 f = mean(y | 13일의 금요일) − mean(y | 그 밖의 금요일), bp/일.
기준선을 "그 밖의 금요일"로 잡아 요일 효과를 정의상 제거한다(e496의 교훈).
시장별 창 안 평균을 먼저 빼므로 f는 시장 간 수준차가 아니라 같은 시장 안의 달력 차다.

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
SPSRC = ROOT / "data" / "raw" / "sp500_yahoo_1d_20261022.csv"

START, END = "1965-01-05", "2026-10-22"
SPLIT = "1995-01-01"
GAPMAX = 10
RCLIP = 2500.0
BLOCK = 21
B = 2000
K_MDE = 2.8
SEED_B, SEED_P, SEED_S = 502001, 502002, 502003

SYMS = ["aex", "axjo", "bsesn", "bvsp", "fchi", "gdaxi", "gsptse", "hsi",
        "ibex", "ks11", "ssmi", "sti", "twii", "ftse", "n225"]
ASIA = {"axjo", "bsesn", "hsi", "ks11", "sti", "twii", "n225"}

# δ* 는 검정력 점검(SE·MDE만) 뒤 잠근다. prereg.md §e502_friday13 §3.
DELTA = 25.00

_CACHE = {}


def index_returns(path, start=START, end=END):
    """Date/Close → (date[D], y bp). 간격 10일 초과·|y|>2500bp 결측."""
    key = (str(path), start, end)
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
    keep = (d >= np.datetime64(start)) & (d <= np.datetime64(end)) & np.isfinite(r)
    out = (d[keep], r[keep])
    _CACHE[key] = out
    return out


def panel(syms=SYMS, start=START, end=END):
    """시장별 창 안 평균을 뺀 y를 풀링. (date, y, mid) 반환."""
    ds, ys, ms = [], [], []
    for i, s in enumerate(syms):
        d, r = index_returns(BUNDLE / f"{s}.csv", start, end)
        ys.append(r - r.mean())
        ds.append(d)
        ms.append(np.full(len(d), i, int))
    return np.concatenate(ds), np.concatenate(ys), np.concatenate(ms)


def cal_flags(dt):
    """요일과 일자. 금요일 = weekday 4, 13일의 금요일 = 금요일 ∧ 일자 13."""
    d64 = dt.astype("datetime64[D]")
    wd = (d64.astype("int64") + 3) % 7          # 1970-01-01 = 목요일(3)
    day = (d64 - d64.astype("datetime64[M]")).astype(int) + 1
    fri = wd == 4
    return fri, fri & (day == 13)


def date_stats(dt, y, fri, f13):
    """날짜별 충분통계. 모든 부트·순열·부분표본이 이 배열로 계산된다."""
    ud, inv = np.unique(dt, return_inverse=True)
    k = len(ud)
    n = np.bincount(inv, minlength=k).astype(float)
    s = np.bincount(inv, weights=y, minlength=k)
    nf = np.bincount(inv, weights=fri.astype(float), minlength=k)
    sf = np.bincount(inv, weights=y * fri, minlength=k)
    n13 = np.bincount(inv, weights=f13.astype(float), minlength=k)
    s13 = np.bincount(inv, weights=y * f13, minlength=k)
    c = fri & ~f13
    nc = np.bincount(inv, weights=c.astype(float), minlength=k)
    sc = np.bincount(inv, weights=y * c, minlength=k)
    return dict(ud=ud, n=n, s=s, nf=nf, sf=sf, n13=n13, s13=s13, nc=nc, sc=sc)


def f_of(st):
    a, b = st["n13"].sum(), st["nc"].sum()
    if a <= 0 or b <= 0:
        return float("nan")
    return st["s13"].sum() / a - st["sc"].sum() / b


def f_rows(y, fri, f13):
    t = y[f13]
    c = y[fri & ~f13]
    return t.mean() - c.mean()


def boot_f(st, nd=None, block=BLOCK, B=B, seed=SEED_B):
    """날짜 블록 부트스트랩. 같은 날짜의 시장 간 동시 상관을 보존한다."""
    ud = st["ud"]
    k = len(ud)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(k / block))
    off = np.arange(block)
    out = np.empty(B)
    n13, s13, nc, sc = st["n13"], st["s13"], st["nc"], st["sc"]
    for b in range(B):
        st0 = rng.integers(0, k, nb)
        idx = ((st0[:, None] + off[None, :]) % k).ravel()
        a, bb = n13[idx].sum(), nc[idx].sum()
        out[b] = (s13[idx].sum() / a - sc[idx].sum() / bb) if (a > 0 and bb > 0) else np.nan
    return out


def perm_f(st, k_draw=2000, seed=SEED_P):
    """같은 개수의 금요일을 무작위로 13일로 라벨한 귀무."""
    fri_dates = st["nf"] > 0
    nf_idx = np.flatnonzero(fri_dates)
    K = int((st["n13"] > 0).sum())
    SF, NF = st["sf"].sum(), st["nf"].sum()
    n, s = st["n"], st["s"]
    rng = np.random.default_rng(seed)
    out = np.empty(k_draw)
    for b in range(k_draw):
        pick = rng.choice(nf_idx, K, replace=False)
        N = n[pick].sum(); S = s[pick].sum()
        out[b] = S / N - (SF - S) / (NF - N)
    return out


def summarize(f, fb, fp):
    se = float(np.std(fb, ddof=1))
    p_boot = float(min(1.0, 2 * min((fb <= 0).mean(), (fb >= 0).mean())))
    p_null = float((np.abs(fp) >= abs(f)).mean())
    ci = (float(np.percentile(fb, 2.5)), float(np.percentile(fb, 97.5)))
    return dict(f=f, se=se, mde=K_MDE * se, p_boot=p_boot, p_null=p_null,
                p_main=max(p_boot, p_null), ci=ci,
                boot_med=float(np.median(fb)))


def stats_block(dt, y, mid=None, start=None, end=None, clip=None):
    fri, f13 = cal_flags(dt)
    sel = np.ones(len(y), bool)
    if start is not None:
        sel &= dt >= np.datetime64(start)
    if end is not None:
        sel &= dt <= np.datetime64(end)
    yy = y.copy()
    if clip is not None:
        yy = np.clip(yy, -clip, clip)
    return date_stats(dt[sel], yy[sel], fri[sel], f13[sel]), yy, fri, f13, sel


def run_power():
    dt, y, mid = panel()
    st = date_stats(dt, y, *cal_flags(dt))
    fb = boot_f(st)
    se = float(np.std(fb, ddof=1))
    fri, f13 = cal_flags(dt)
    out = dict(mode="power", days=int(len(np.unique(dt))), mktdays=int(len(y)),
               f13_days=int((st["n13"] > 0).sum()), f13_rows=int(st["n13"].sum()),
               fri_days=int((st["nf"] > 0).sum()), fri_rows=int(st["nf"].sum()),
               share_f13=float(st["n13"].sum() / len(y)),
               sd=float(np.std(y, ddof=1)), se_boot=se, mde=K_MDE * se)
    return out


def run_main():
    dt, y, mid = panel()
    fri, f13 = cal_flags(dt)
    st = date_stats(dt, y, fri, f13)
    f = f_of(st)
    fb = boot_f(st)
    fp = perm_f(st)
    r = summarize(f, fb, fp)
    r["delta"] = DELTA
    pre = dt < np.datetime64(SPLIT)
    r["half"] = dict(early=float(f_rows(y[pre], fri[pre], f13[pre])),
                     late=float(f_rows(y[~pre], fri[~pre], f13[~pre])),
                     early_rows=int(pre.sum()), late_rows=int((~pre).sum()))
    rules = None
    if np.isfinite(DELTA):
        if f <= -DELTA and r["p_main"] < .05 and r["half"]["early"] < 0 and r["half"]["late"] < 0:
            rules = "1"
        elif abs(f) < DELTA and r["mde"] <= DELTA:
            rules = "2"
        elif f >= DELTA and r["p_main"] < .05:
            rules = "3"
        else:
            rules = "판별 불가"
    r["rule"] = rules
    r["counts"] = dict(days=int(len(np.unique(dt))), mktdays=int(len(y)),
                       f13_days=int((st["n13"] > 0).sum()), f13_rows=int(st["n13"].sum()),
                       fri_rows=int(st["nf"].sum()),
                       share_f13=float(st["n13"].sum() / len(y)))
    # 지속성(판정에 안 씀)
    r["rho1"] = float(np.corrcoef(y[:-1], y[1:])[0, 1])
    return r


def run_sens():
    dt, y, mid = panel()
    fri, f13 = cal_flags(dt)
    out = {}

    def add(name, yv=y, sel=None, block=BLOCK):
        if sel is None:
            sel = np.ones(len(yv), bool)
        f = f_rows(yv[sel], fri[sel], f13[sel])
        st = date_stats(dt[sel], yv[sel], fri[sel], f13[sel])
        fb = boot_f(st, block=block)
        out[name] = dict(f=float(f), se=float(np.std(fb, ddof=1)),
                         p=float(min(1.0, 2 * min((fb <= 0).mean(), (fb >= 0).mean()))),
                         n=int(sel.sum()))

    add("주")
    add("블록63", block=63)
    add("절단1500", yv=np.clip(y, -1500, 1500))
    add("1995~", sel=dt >= np.datetime64(SPLIT))
    add("~1995", sel=dt < np.datetime64(SPLIT))
    gfc = (dt >= np.datetime64("2007-10-09")) & (dt <= np.datetime64("2009-03-09"))
    cov = (dt >= np.datetime64("2020-02-19")) & (dt <= np.datetime64("2020-03-23"))
    add("위기 제외", sel=~(gfc | cov))
    add("아시아 제외", sel=~np.isin(mid, [SYMS.index(s) for s in ASIA]))
    # 요일 기준선을 넓히기: 13일을 모든 요일과 비교
    _fri_only = False
    f_all = y[f13].mean() - y[~f13].mean()
    st2 = date_stats(dt, y, np.ones(len(y), bool), f13)
    fb2 = boot_f(st2)
    out["기준=그 밖의 모든 날"] = dict(f=float(f_all), se=float(np.std(fb2, ddof=1)),
                                   p=float(min(1.0, 2 * min((fb2 <= 0).mean(), (fb2 >= 0).mean()))),
                                   n=int(len(y)))
    # 다른 일자의 금요일(위약)
    d64 = dt.astype("datetime64[D]")
    wd = (d64.astype("int64") + 3) % 7
    day = (d64 - d64.astype("datetime64[M]")).astype(int) + 1
    for dd in (6, 20, 27):
        m = (wd == 4) & (day == dd)
        out[f"금요일 {dd}일"] = dict(f=float(y[m].mean() - y[fri & ~m].mean()),
                                  n=int(m.sum()))
    # 시장별
    per = {}
    for i, s in enumerate(SYMS):
        sel = mid == i
        per[s] = dict(f=float(f_rows(y[sel], fri[sel], f13[sel])), n=int(sel.sum()),
                      n13=int(f13[sel].sum()))
    out["시장별"] = per
    # 동일가중(시장별 f의 평균)
    fs = np.array([v["f"] for v in per.values()])
    out["시장 동일가중"] = dict(f=float(fs.mean()), pos=int((fs > 0).sum()), mkt=len(fs))
    # 미국 단독(참조): S&P 1928~
    d2, r2 = index_returns(SPSRC, "1928-01-03", END)
    y2 = r2 - r2.mean()
    fri2, f132 = cal_flags(d2)
    st3 = date_stats(d2, y2, fri2, f132)
    fb3 = boot_f(st3)
    out["S&P 1928~ (참조)"] = dict(f=float(f_of(st3)), se=float(np.std(fb3, ddof=1)),
                                 p=float(min(1.0, 2 * min((fb3 <= 0).mean(), (fb3 >= 0).mean()))),
                                 n=int(len(y2)), n13=int(st3["n13"].sum()))
    return out


def run_selftest():
    out = {}
    dt, y, mid = panel()
    fri, f13 = cal_flags(dt)
    st = date_stats(dt, y, fri, f13)
    f = f_of(st)
    # (a) 독립 재계산: 시장별로 따로 빼서 가중 평균
    num = y[f13].sum(); den = f13.sum()
    numc = y[fri & ~f13].sum(); denc = (fri & ~f13).sum()
    out["a_partial"] = abs(f - (num / den - numc / denc))
    # (b) 시장별 평균 제거
    out["b_demean"] = float(max(abs(y[mid == i].mean()) for i in range(len(SYMS))))
    # (c) 회계
    out["c_counts"] = dict(days=int(len(st["ud"])), mktdays=int(len(y)),
                           f13_days=int((st["n13"] > 0).sum()),
                           f13_rows=int(st["n13"].sum()),
                           fri_days=int((st["nf"] > 0).sum()))
    # (d) 순열 위약 40회 오검출률
    rng = np.random.default_rng(SEED_S)
    fri_idx = np.flatnonzero(st["nf"] > 0)
    K = int((st["n13"] > 0).sum())
    SF, NF = st["sf"].sum(), st["nf"].sum()
    n, s = st["n"], st["s"]
    rej = 0
    for _ in range(40):
        pick = rng.choice(fri_idx, K, replace=False)
        N = n[pick].sum(); S = s[pick].sum()
        f0 = S / N - (SF - S) / (NF - N)
        ss = date_stats(dt, y, fri, np.isin(dt, st["ud"][pick]))
        fb = boot_f(ss, B=200, seed=int(rng.integers(1, 10**6)))
        pp = float(min(1.0, 2 * min((fb <= 0).mean(), (fb >= 0).mean())))
        rej += int(pp < .05)
    out["d_placebo_rej"] = f"{rej}/40"
    # (e) 주입
    st_inj = date_stats(dt, y + 25.0 * f13, fri, f13)
    out["e_inject"] = float(f_of(st_inj) - f)
    # (f) 같은 시드 재현
    b1 = boot_f(st, B=100); b2 = boot_f(st, B=100)
    out["f_reseed"] = float(np.max(np.abs(b1 - b2)))
    # (g) 부트 중앙값과 점값
    fb = boot_f(st)
    out["g_median_gap"] = float(abs(np.median(fb) - f))
    # (h) 미국 참조 독립 재계산
    d2, r2 = index_returns(SPSRC, "1928-01-03", END)
    y2 = r2 - r2.mean()
    fri2, f132 = cal_flags(d2)
    out["h_sp"] = float(abs(f_rows(y2, fri2, f132) - f_of(date_stats(d2, y2, fri2, f132))))
    # (i) 라벨 회계: 13일의 금요일 날짜 수
    out["i_f13_days"] = int((st["n13"] > 0).sum())
    out["i_f13_rows"] = int(st["n13"].sum())
    return out


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    fn = dict(power=run_power, main=run_main, sens=run_sens, selftest=run_selftest)[mode]
    res = fn()
    txt = json.dumps(res, ensure_ascii=False, indent=1, default=float)
    print(txt)
    (D / f"{mode}.json").write_text(txt + "\n", encoding="utf-8")
