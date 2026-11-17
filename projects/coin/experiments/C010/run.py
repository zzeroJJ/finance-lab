"""C010 — BTC → 알트 리드랙(정보 확산), 달러중립 횡단면.

가설: BTC가 움직인 만큼 자기 베타에 못 미친 알트가 다음 주에 따라온다.
신호: g_i = β_i·R_BTC(k) − R_i(k), f_i = clip(z_i, −3, 3), w = f / Σ|f|.
주 통계량: 주간 리밸런스 북의 비용 후 연율 샤프 SR. p_main = max(p_boot, p_null).
사전등록: projects/coin/prereg.md ## C010 (커밋 0ea4e80).
"""
import json
import platform
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RAW = ROOT / "data" / "raw"
OUT = Path(__file__).resolve().parent

ANN = 365.0
FEE = 0.0005
TOP = 100
MIN_NAMES = 120
MIN_AGE = 60
MIN_SIG = 40
BETA_WIN = 120
BETA_MIN = 60
K_MAIN = 5
K_GRID = [1, 5, 10]
CLIP = 3.0
START = pd.Timestamp("2021-08-02")
B = 10000
BLOCK = 21
HAC_L = 30
DELTA_STAR = 1.5
SEEDS = [20261117, 4001, 4002, 4003, 4004]
PLACEBO = 200

EXCL_RE = re.compile(
    r"^(USDC|BUSD|TUSD|FDUSD|USDP|DAI|EUR|GBP|AEUR|BTCDOM|DEFI|FOOTBALL|BLUEBIRD"
    r"|USDE|RLUSD|PAXG|XAUT)USDT$"
)


# ---------- 자료 ----------
def load_panel():
    P = pd.read_pickle(RAW / "um" / "panels.pkl")
    common = set(P["close"].columns)
    for k in ("qv", "fund"):
        if k in P:
            common &= set(P[k].columns)
    cols = [c for c in P["close"].columns
            if c in common and not EXCL_RE.match(c) and "_" not in c and "SETTLED" not in c]
    P = {k: v[cols] for k, v in P.items()}
    return P


def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


def build_universe(C, QV, top=TOP, min_names=MIN_NAMES):
    age = C.notna().cumsum()
    qv30 = QV.rolling(30, min_periods=20).mean()
    uni = {}
    for me in month_ends(C.index):
        ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna()
        cand = qv30.loc[me][ok].dropna()
        if len(cand) < min_names:
            continue
        uni[me] = list(cand.nlargest(top).index)
    return uni


# ---------- 신호 ----------
def betas(C):
    lr = np.log(C).diff()
    b = lr["BTCUSDT"]
    mx = lr.rolling(BETA_WIN, min_periods=BETA_MIN).mean()
    mb = b.rolling(BETA_WIN, min_periods=BETA_MIN).mean()
    cov = (lr.mul(b, axis=0)).rolling(BETA_WIN, min_periods=BETA_MIN).mean() - mx.mul(mb, axis=0)
    var = (b * b).rolling(BETA_WIN, min_periods=BETA_MIN).mean() - mb ** 2
    return cov.div(var, axis=0)


def gap(C, k, use="both"):
    """β 보정 갭. use='btc'는 BTC 몫만, 'own'은 자기 몫만(분해 진단)."""
    L = np.log(C)
    Rk = L - L.shift(k)
    Bt = betas(C)
    btc_part = Bt.mul(Rk["BTCUSDT"], axis=0)
    if use == "btc":
        return btc_part
    if use == "own":
        return -Rk
    return btc_part - Rk


def make_weights(C, uni, k=K_MAIN, start=START, use="both", shuffle_rng=None):
    G = gap(C, k, use=use)
    keys = sorted(uni)
    W = {}
    for t in C.index[(C.index.weekday == 6) & (C.index >= start)]:
        prev = [x for x in keys if x <= t]
        if not prev:
            continue
        u = uni[prev[-1]]
        g = G.loc[t, [c for c in u if c in G.columns]].dropna()
        if len(g) < MIN_SIG:
            continue
        z = (g - g.mean()) / g.std(ddof=1)
        f = z.clip(-CLIP, CLIP)
        if shuffle_rng is not None:
            f = pd.Series(shuffle_rng.permutation(f.values), index=f.index)
        f = f - f.mean()  # 달러중립 강제
        w = pd.Series(0.0, index=C.columns)
        w[f.index] = f.values / f.abs().sum()
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(C.index).ffill().fillna(0.0)
    return Wd, G


def run_book(P, k=K_MAIN, fee=FEE, top=TOP, min_names=MIN_NAMES, use="both",
             shuffle_rng=None):
    C = P["close"]
    uni = build_universe(C, P["qv"], top=top, min_names=min_names)
    Wd, G = make_weights(C, uni, k=k, use=use, shuffle_rng=shuffle_rng)
    R = C.pct_change(fill_method=None)
    Wl = Wd.shift(1).fillna(0.0)
    price = (Wl * R.fillna(0.0)).sum(1)
    turn = Wd.diff().abs().sum(1).fillna(0.0)
    cost = (turn * fee).shift(1).fillna(0.0)
    fund = -(Wl * P["fund"].reindex(columns=C.columns).fillna(0.0)).sum(1)
    first = Wd.abs().sum(1).gt(0).idxmax()
    out = pd.DataFrame(dict(price=price, cost=cost, net=price - cost, fund=fund,
                            gross=Wl.abs().sum(1), net_exp=Wl.sum(1), turn=turn)).loc[first:]
    return out, uni, Wd


def run_book_daily(P, k=K_MAIN, fee=FEE):
    """일별 리밸런스 참고 열(비용 민감도)."""
    C = P["close"]
    uni = build_universe(C, P["qv"])
    G = gap(C, k)
    keys = sorted(uni)
    cols = {}
    for t in C.index[C.index >= START]:
        prev = [x for x in keys if x <= t]
        if not prev:
            continue
        g = G.loc[t, uni[prev[-1]]].dropna()
        if len(g) < MIN_SIG:
            continue
        z = (g - g.mean()) / g.std(ddof=1)
        f = z.clip(-CLIP, CLIP)
        f = f - f.mean()
        w = pd.Series(0.0, index=C.columns)
        w[f.index] = f.values / f.abs().sum()
        cols[t] = w
    Wd = pd.DataFrame(cols).T.reindex(C.index).ffill().fillna(0.0)
    R = C.pct_change(fill_method=None)
    Wl = Wd.shift(1).fillna(0.0)
    price = (Wl * R.fillna(0.0)).sum(1)
    turn = Wd.diff().abs().sum(1).fillna(0.0)
    cost = (turn * fee).shift(1).fillna(0.0)
    first = Wd.abs().sum(1).gt(0).idxmax()
    return pd.DataFrame(dict(price=price, cost=cost, net=price - cost,
                             turn=turn)).loc[first:]


# ---------- 통계 ----------
def sr(r, ann=ANN):
    r = np.asarray(r, float)
    return r.mean() / r.std(ddof=1) * np.sqrt(ann)


def hac_t(r, L=HAC_L):
    x = np.asarray(r, float)
    xc = x - x.mean()
    n = len(xc)
    s = (xc * xc).mean()
    for k in range(1, L + 1):
        s += 2.0 * (1.0 - k / (L + 1.0)) * (xc[k:] * xc[:-k]).mean()
    return x.mean() / np.sqrt(s / n), np.sqrt(s / xc.var(ddof=1))


def boot_sr(r, B=B, block=BLOCK, seed=SEEDS[0], ann=ANN):
    x = np.asarray(r, float)
    x = x - x.mean()
    n = len(x)
    nb = int(np.ceil(n / block))
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        s = x[idx]
        out[b] = s.mean() / s.std(ddof=1) * np.sqrt(ann)
    return out


def null_sr(std, n, B=B, seed=SEEDS[1], ann=ANN):
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((B, n)) * std
    return x.mean(1) / x.std(1, ddof=1) * np.sqrt(ann)


def mdd(r):
    c = (1 + np.asarray(r, float)).cumprod()
    peak = np.maximum.accumulate(c)
    return float((c / peak - 1).min())


def cagr(r, n_days):
    c = float(np.prod(1 + np.asarray(r, float)))
    return c ** (ANN / n_days) - 1.0


def summarize(name, r):
    r = np.asarray(r, float)
    t_h, se_ratio = hac_t(r)
    t_iid = r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))
    return dict(name=name, n=int(len(r)), sr=float(sr(r)),
                mean_bp=float(r.mean() * 1e4), sd_bp=float(r.std(ddof=1) * 1e4),
                t_hac=float(t_h), t_iid=float(t_iid), se_hac_ratio=float(se_ratio),
                rho1=float(pd.Series(r).autocorr(1)),
                cagr=cagr(r, len(r)), mdd=mdd(r))


def judge(r, mde_test=True):
    s = summarize("main", r)
    br = boot_sr(r)
    p_boot = float((br >= s["sr"]).mean())
    nl = null_sr(float(np.std(r.values, ddof=1)), len(r))
    p_null = float((nl >= s["sr"]).mean())
    p_main = max(p_boot, p_null)
    T = len(r) / ANN
    se_sr = float(np.sqrt((1 + s["sr"] ** 2 / 2) / T))
    mde = 2.8 * se_sr
    return dict(**s, p_boot=p_boot, p_null=p_null, p_main=p_main,
                se_sr=se_sr, mde=mde, delta_star=DELTA_STAR)


def main():
    P = load_panel()
    C = P["close"]
    res = {"config": dict(ann=ANN, fee=FEE, top=TOP, min_names=MIN_NAMES, min_sig=MIN_SIG,
                          beta_win=BETA_WIN, beta_min=BETA_MIN, k_main=K_MAIN,
                          k_grid=K_GRID, clip=CLIP, start=str(START.date()), B=B,
                          block=BLOCK, hac_l=HAC_L, delta_star=DELTA_STAR,
                          seeds=SEEDS, placebo=PLACEBO),
           "env": dict(python=platform.python_version(), pandas=pd.__version__,
                       numpy=np.__version__, panel_shape=list(C.shape),
                       panel_start=str(C.index.min().date()),
                       panel_end=str(C.index.max().date()))}

    book, uni, Wd = run_book(P)
    r = book["net"]
    res["sample"] = dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
                         days=int(len(r)), years=float(len(r) / ANN),
                         months=len(uni),
                         universe_mean=float(np.mean([len(v) for v in uni.values()])),
                         universe_months=pd.Timestamp(list(uni.keys())[0]).strftime("%Y-%m-%d"))
    m = judge(r)
    res["main"] = dict(**m,
                       gross_mean=float(book["gross"].mean()),
                       net_exp_mean=float(book["net_exp"].mean()),
                       turn_mean=float(book["turn"].replace(0, np.nan).mean()),
                       rebalances=int((book["turn"] > 0).sum()),
                       cost_drag=float(book["cost"].mean() * ANN))

    grid = {}
    for k in K_GRID:
        if k == K_MAIN:
            grid[k] = book
            res["grid_5"] = summarize("k5", r)
            continue
        bk, _, _ = run_book(P, k=k)
        grid[k] = bk
        res[f"grid_{k}"] = dict(**summarize(f"k{k}", bk["net"]),
                                p_boot=float((boot_sr(bk["net"].values) >= sr(bk["net"].values)).mean()),
                                mean_bp_net=float(bk["net"].mean() * 1e4),
                                mean_bp_price=float(bk["price"].mean() * 1e4))
    ks = sorted(grid)
    cs = [float(grid[a]["net"].corr(grid[b]["net"])) for i, a in enumerate(ks) for b in ks[i + 1:]]
    res["grid_corr"] = dict(pairs=cs, median=float(np.median(cs)),
                            effective_n1=bool(np.median(cs) > 0.9))

    mid = r.index[len(r) // 2]
    h1, h2 = r.loc[:mid], r.loc[mid:]
    res["halves"] = dict(split=str(mid.date()), h1=summarize("h1", h1), h2=summarize("h2", h2))

    yr = {}
    for y, g in r.groupby(r.index.year):
        yr[int(y)] = dict(n=int(len(g)), sr=float(sr(g)), mean_bp=float(g.mean() * 1e4))
    res["by_year"] = yr

    # 분해 진단: BTC 몫만 / 자기 몫만 (등급 미사용)
    dec = {}
    for use in ("btc", "own"):
        bk, _, _ = run_book(P, use=use)
        dec[use] = summarize(use, bk["net"])
        dec[use]["mean_bp_price"] = float(bk["price"].mean() * 1e4)
    res["decomp"] = dec

    # 강건성
    rob = {}
    rob["funding_included"] = summarize("net+fund", book["net"] + book["fund"])
    rob["price_only"] = summarize("fee0", book["price"])
    rob["cost_2x"] = summarize("fee10bp", book["price"] - 2 * book["cost"])
    bk50, _, _ = run_book(P, top=50, min_names=MIN_NAMES)
    rob["top50"] = summarize("top50", bk50["net"])
    dly = run_book_daily(P)
    rob["daily_rebal"] = summarize("daily", dly["net"])
    rob["daily_cost_drag"] = float(dly["cost"].mean() * ANN)
    rob["daily_turn_mean"] = float(dly["turn"].mean())
    res["robust"] = rob

    # 벤치마크
    btc = C["BTCUSDT"].pct_change(fill_method=None).reindex(r.index).dropna()
    uni_keys = sorted(uni)
    # 같은 유니버스 동일가중(월말 명단 고정)
    Wew = {}
    for me in uni_keys:
        w = pd.Series(0.0, index=C.columns)
        w[uni[me]] = 1.0 / len(uni[me])
        Wew[me] = w
    Wewd = pd.DataFrame(Wew).T.reindex(C.index).ffill().fillna(0.0).shift(1).fillna(0.0)
    ew_r = (Wewd * C.pct_change(fill_method=None).fillna(0.0)).sum(1).reindex(r.index)
    res["bench"] = dict(btc=summarize("BTCUSDT_um", btc),
                        ew=summarize("ew_universe", ew_r.dropna()),
                        corr_btc=float(r.corr(btc)),
                        corr_ew=float(r.corr(ew_r)))

    # 플라시보: 같은 회전, 무작위 재배정 200회
    rng = np.random.default_rng(SEEDS[3])
    pl = np.empty(PLACEBO)
    for i in range(PLACEBO):
        bk, _, _ = run_book(P, shuffle_rng=rng)
        pl[i] = sr(bk["net"].values)
    res["placebo"] = dict(n=PLACEBO, mean=float(pl.mean()), sd=float(pl.std(ddof=1)),
                          q05=float(np.quantile(pl, .05)), q95=float(np.quantile(pl, .95)),
                          p_placebo=float((pl >= m["sr"]).mean()), obs=m["sr"])

    # 판정
    sign_ok = m["sr"] > 0
    halves_ok = res["halves"]["h1"]["sr"] > 0 and res["halves"]["h2"]["sr"] > 0
    if not sign_ok or m["p_main"] >= .05:
        verdict = "FAIL"
    elif m["mde"] > DELTA_STAR:
        verdict = "미확정 (MDE>δ*)"
    elif halves_ok:
        strong = (res["halves"]["h1"]["t_hac"] > 1.96 and res["halves"]["h2"]["t_hac"] > 1.96
                  and res["grid_1"]["sr"] > 0 and res["grid_10"]["sr"] > 0)
        verdict = "WATCH(강)" if strong else "WATCH"
    else:
        verdict = "미확정 (반쪽 부호 불일치)"
    res["verdict"] = dict(verdict=verdict, sign_ok=bool(sign_ok), halves_ok=bool(halves_ok))

    (OUT / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    (OUT / "result_raw.json").write_text(json.dumps(res, ensure_ascii=False))
    book.to_csv(OUT / "book_daily.csv", float_format="%.10g")
    print(json.dumps({k: res[k] for k in ["sample", "main", "grid_corr", "verdict"]},
                     indent=2, ensure_ascii=False))
    for k in K_GRID:
        key = "grid_5" if k == K_MAIN else f"grid_{k}"
        print("k", k, round(res[key]["sr"], 3), "t", round(res[key]["t_hac"], 3),
              "bp", round(res[key]["mean_bp"], 2))
    print("halves", round(res["halves"]["h1"]["sr"], 3), round(res["halves"]["h2"]["sr"], 3))
    print("decomp", {k: round(v["sr"], 3) for k, v in res["decomp"].items()})
    print("robust", {k: (round(v["sr"], 3) if isinstance(v, dict) else round(v, 4))
                     for k, v in res["robust"].items()})
    print("bench", {k: (round(v["sr"], 3) if isinstance(v, dict) else round(v, 3))
                    for k, v in res["bench"].items()})
    print("placebo", {k: round(v, 3) for k, v in res["placebo"].items()})
    print("by_year", {k: round(v["sr"], 2) for k, v in res["by_year"].items()})


if __name__ == "__main__":
    main()
