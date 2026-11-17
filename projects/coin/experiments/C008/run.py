"""C008 — 암호화폐 무기한 크로스섹션 저변동(거래대금 상위 100, 달러중립).

사전등록: projects/coin/prereg.md ## C008 (코드 커밋은 이 파일과 같은 커밋).
주 통계량: 가격만 쓴 달러중립 일별 수익의 연율 샤프 SR (√365). p_main = max(p_boot, p_null).
자료: data/raw/um/panels.pkl (um_perp_klines_c004 캐시), data/raw/um/fr (민감도).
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
N_SIDE = 20
MIN_SIG = 90
START = pd.Timestamp("2021-08-02")
LB_MAIN = 30
LB_GRID = [30, 60, 90]
B = 10000
BLOCK = 21
HAC_L = 30
DELTA_STAR = 1.5
SEEDS = [20261116, 3101, 3102, 3103, 3104]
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


# ---------- 가중치 ----------
def make_weights(C, uni, lb=LB_MAIN, n_side=N_SIDE, min_sig=MIN_SIG, start=START,
                 shuffle_rng=None):
    """일요일 종가에 유니버스 안 σ 오름차순 n_side 롱, 내림차순 n_side 숏."""
    lr = np.log(C).diff()
    sig = lr.rolling(lb, min_periods=lb).std(ddof=1)
    keys = sorted(uni)
    W = {}
    for t in C.index[(C.index.weekday == 6) & (C.index >= start)]:
        prev = [k for k in keys if k <= t]
        if not prev:
            continue
        u = uni[prev[-1]]
        s = sig.loc[t, u].dropna()
        if len(s) < min_sig:
            continue
        if shuffle_rng is not None:
            s = pd.Series(shuffle_rng.permutation(s.values), index=s.index)
        w = pd.Series(0.0, index=C.columns)
        w[s.nsmallest(n_side).index] = 1.0 / n_side
        w[s.nlargest(n_side).index] = -1.0 / n_side
        W[t] = w
    Wd = pd.DataFrame(W).T.reindex(C.index).ffill().fillna(0.0)
    return Wd, sig


def run_book(P, lb=LB_MAIN, fee=FEE, top=TOP, min_names=MIN_NAMES, shuffle_rng=None,
             min_sig=MIN_SIG):
    C = P["close"]
    uni = build_universe(C, P["qv"], top=top, min_names=min_names)
    Wd, sig = make_weights(C, uni, lb=lb, shuffle_rng=shuffle_rng, min_sig=min_sig)
    R = C.pct_change(fill_method=None)
    Wl = Wd.shift(1).fillna(0.0)
    price = (Wl * R.fillna(0.0)).sum(1)
    turn = Wd.diff().abs().sum(1).fillna(0.0)
    cost = (turn * fee).shift(1).fillna(0.0)
    fund = -(Wl * P["fund"].reindex(columns=C.columns).fillna(0.0)).sum(1)
    first = Wd.abs().sum(1).gt(0).idxmax()
    out = pd.DataFrame(dict(
        price=price, cost=cost, net=price - cost, fund=fund,
        gross=Wl.abs().sum(1), net_exp=Wl.sum(1), turn=turn,
    )).loc[first:]
    return out, uni, sig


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
    """귀무중심(평균 0) 원형 블록 부트스트랩."""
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
    m = x.mean(1)
    s = x.std(1, ddof=1)
    return m / s * np.sqrt(ann)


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
    return dict(
        name=name, n=int(len(r)), sr=float(sr(r)),
        mean_bp=float(r.mean() * 1e4), sd_bp=float(r.std(ddof=1) * 1e4),
        t_hac=float(t_h), t_iid=float(t_iid), se_hac_ratio=float(se_ratio),
        rho1=float(pd.Series(r).autocorr(1)),
        cagr=cagr(r, len(r)), mdd=mdd(r),
    )


def main():
    P = load_panel()
    C = P["close"]
    res = {"config": dict(ann=ANN, fee=FEE, top=TOP, min_names=MIN_NAMES, n_side=N_SIDE,
                          min_sig=MIN_SIG, start=str(START.date()), lb_main=LB_MAIN,
                          lb_grid=LB_GRID, B=B, block=BLOCK, hac_l=HAC_L,
                          delta_star=DELTA_STAR, seeds=SEEDS, placebo=PLACEBO),
           "env": dict(python=platform.python_version(), pandas=pd.__version__,
                       numpy=np.__version__,
                       panel_shape=list(C.shape),
                       panel_start=str(C.index.min().date()),
                       panel_end=str(C.index.max().date()))}

    book, uni, sig = run_book(P)
    r = book["net"]
    res["sample"] = dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
                         days=int(len(r)), years=float(len(r) / ANN),
                         months=len(uni),
                         universe_mean=float(np.mean([len(v) for v in uni.values()])),
                         universe_months=pd.Timestamp(list(uni.keys())[0]).strftime("%Y-%m-%d"))

    # 주 통계량
    s_main = summarize("lb30", r)
    t_h, se_ratio = hac_t(r)
    use_hac = (s_main["rho1"] > 0.2) or (se_ratio > 1.2)
    br = boot_sr(r.values)
    p_boot = float((br >= s_main["sr"]).mean())
    nl = null_sr(float(np.std(r.values, ddof=1)), len(r))
    p_null = float((nl >= s_main["sr"]).mean())
    p_main = max(p_boot, p_null)
    T = len(r) / ANN
    se_sr = float(np.sqrt((1 + s_main["sr"] ** 2 / 2) / T))
    mde = 2.8 * se_sr
    res["main"] = dict(**s_main, p_boot=p_boot, p_null=p_null, p_main=p_main,
                       use_hac=bool(use_hac), t_main=float(t_h),
                       se_sr=se_sr, mde=mde, delta_star=DELTA_STAR,
                       gross_mean=float(book["gross"].mean()),
                       net_exp_mean=float(book["net_exp"].mean()),
                       turn_mean=float(book["turn"].replace(0, np.nan).mean()),
                       rebalances=int((book["turn"] > 0).sum()))

    # 격자 60·90
    grid = {}
    for lb in LB_GRID:
        bk, _, _ = run_book(P, lb=lb)
        grid[lb] = bk["net"]
        res[f"grid_{lb}"] = summarize(f"lb{lb}", bk["net"])
    c12 = float(grid[30].corr(grid[60]))
    c13 = float(grid[30].corr(grid[90]))
    c23 = float(grid[60].corr(grid[90]))
    res["grid_corr"] = dict(lb30_60=c12, lb30_90=c13, lb60_90=c23,
                            median=float(np.median([c12, c13, c23])),
                            effective_n1=bool(np.median([c12, c13, c23]) > 0.9))

    # 반쪽 분할
    mid = r.index[len(r) // 2]
    h1, h2 = r.loc[:mid], r.loc[mid:]
    res["halves"] = dict(split=str(mid.date()),
                         h1=summarize("h1", h1), h2=summarize("h2", h2))
    h1p = float((boot_sr(h1.values) >= sr(h1.values)).mean())
    h2p = float((boot_sr(h2.values) >= sr(h2.values)).mean())
    res["halves"]["h1_p_boot"] = h1p
    res["halves"]["h2_p_boot"] = h2p

    # 연도별
    yr = {}
    for y, g in r.groupby(r.index.year):
        yr[int(y)] = dict(n=int(len(g)), sr=float(sr(g)), mean_bp=float(g.mean() * 1e4))
    res["by_year"] = yr

    # 강건성 (등급 미사용)
    rob = {}
    rob["funding_included"] = summarize("net+fund", book["net"] + book["fund"])
    long_only = (book["price"] + 0)  # 다리 분해는 별도 계산
    rob["cost_zero"] = summarize("fee0", book["price"])
    rob["cost_2x"] = summarize("fee10bp", book["price"] - 2 * book["cost"])
    bk50, _, _ = run_book(P, top=50, min_names=MIN_NAMES, min_sig=40)
    rob["top50"] = summarize("top50", bk50["net"])
    res["robust"] = rob

    # 다리 분해: 롱 다리(저변동)와 숏 다리(고변동) 각각의 유니버스 대비 기여
    Wd, _ = make_weights(C, uni)
    R = C.pct_change(fill_method=None)
    Wl = Wd.shift(1).fillna(0.0)
    longw = Wl.clip(lower=0)
    shortw = Wl.clip(upper=0)
    # 롱/숏 다리 수익과 유니버스 동일가중 수익을 리밸런스 날짜별로 계산
    lr_long, lr_short, lr_ew = [], [], []
    reb = [t for t in Wd.index if Wd.loc[t].abs().sum() > 0]
    for i, t in enumerate(reb):
        nxt = reb[i + 1] if i + 1 < len(reb) else C.index[-1]
        seg = C.index[(C.index > t) & (C.index <= nxt)]
        if len(seg) == 0:
            continue
        w = Wd.loc[t]
        lr_long.append((longw.loc[seg] * 2 * R.loc[seg].fillna(0)).sum(1))
        lr_short.append((shortw.loc[seg] * 2 * R.loc[seg].fillna(0)).sum(1))
        u = [c for c in w.index[w != 0]]
        lr_ew.append(R.loc[seg, u].mean(1))
    lg = pd.concat(lr_long).sort_index()
    sh = pd.concat(lr_short).sort_index()
    ew = pd.concat(lr_ew).sort_index()
    res["legs"] = dict(long=summarize("long_2x", lg), short=summarize("short_2x", sh),
                       ew_long=summarize("ew_universe", ew))
    btc = C["BTCUSDT"].pct_change(fill_method=None).reindex(r.index).dropna()
    res["bench"] = dict(btc=summarize("BTCUSDT_um", btc), ew=summarize("ew_universe_1x", ew))

    # 플라시보: 같은 유니버스·같은 회전, 무작위 선택 200회
    rng = np.random.default_rng(SEEDS[3])
    pl = np.empty(PLACEBO)
    for i in range(PLACEBO):
        bk, _, _ = run_book(P, shuffle_rng=rng)
        pl[i] = sr(bk["net"].values)
    res["placebo"] = dict(n=PLACEBO, mean=float(pl.mean()), sd=float(pl.std(ddof=1)),
                          q05=float(np.quantile(pl, .05)), q95=float(np.quantile(pl, .95)),
                          p_placebo=float((pl >= s_main["sr"]).mean()),
                          obs=s_main["sr"])

    # 판정
    sign_ok = s_main["sr"] > 0
    halves_ok = res["halves"]["h1"]["sr"] > 0 and res["halves"]["h2"]["sr"] > 0
    if not sign_ok or p_main >= .05:
        verdict = "FAIL"
    elif mde > DELTA_STAR:
        verdict = "미확정"
    elif halves_ok:
        strong = (res["halves"]["h1"]["t_hac"] > 1.96 and res["halves"]["h2"]["t_hac"] > 1.96
                  and res["grid_60"]["sr"] > 0 and res["grid_90"]["sr"] > 0)
        verdict = "WATCH(강)" if strong else "WATCH"
    else:
        verdict = "미확정 (반쪽 부호 불일치)"
    res["verdict"] = dict(verdict=verdict, sign_ok=bool(sign_ok), halves_ok=bool(halves_ok))

    (OUT / "result.json").write_text(json.dumps(res, indent=2, ensure_ascii=False))
    (OUT / "result_raw.json").write_text(json.dumps(res, ensure_ascii=False))
    book.to_csv(OUT / "book_daily.csv", float_format="%.10g")
    print(json.dumps({k: res[k] for k in ["sample", "main", "grid_corr", "verdict"]},
                     indent=2, ensure_ascii=False))
    for k in ["grid_60", "grid_90"]:
        print(k, round(res[k]["sr"], 3), "p?", res[k]["t_hac"])
    print("halves", round(res["halves"]["h1"]["sr"], 3), round(res["halves"]["h2"]["sr"], 3))
    print("placebo", res["placebo"])
    print("legs", {k: round(v["sr"], 3) for k, v in res["legs"].items()})
    print("bench", {k: round(v["sr"], 3) for k, v in res["bench"].items()})
    print("robust", {k: round(v["sr"], 3) for k, v in res["robust"].items()})


if __name__ == "__main__":
    main()
