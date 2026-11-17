"""C011 — 크로스섹션 펀딩 캐리(델타중립): 비싼 펀딩 숏, 싼 펀딩 롱.

사전등록: projects/coin/prereg.md ## C011 (커밋 TBD).
신호: carry_i = K일 펀딩 합(연율) → 횡단면 z → f = clip(−z, ±3) → 평균 제거 → w = f/Σ|f|.
수익: 가격 다리 Σ w·r + 펀딩 다리 −Σ w·F. 주간 리밸런스(일요일 종가), 비용 5bp/회전.
주 통계량: 비용 후 일별 수익의 연율 샤프 SR. p_main = max(p_boot, p_null).
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

import data as D

OUT = Path(__file__).resolve().parent

ANN = 365.0
FEE = 0.0005
TOP = 100
MIN_NAMES = 120
MIN_AGE = 60
N_SIDE = 20
K_MAIN = 7
K_GRID = [3, 7, 14]
CLIP = 3.0
START = pd.Timestamp("2021-07-01")
B = 10000
BLOCK = 21
HAC_L = 30
DELTA_STAR = 1.5
SEEDS = [20261117, 20261118, 20261119, 20261120]


# ---------- 유니버스 ----------
def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


def build_universe(C, Q, F, top=TOP, min_names=MIN_NAMES, start=START):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    ok_f = F.notna().rolling(7, min_periods=1).sum().ge(1)
    uni = {}
    for me in month_ends(C.index):
        if me < start:
            continue
        ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna() & ok_f.loc[me]
        cand = qv30.loc[me][ok].dropna()
        if len(cand) < min_names:
            continue
        uni[me] = list(cand.nlargest(top).index)
    return uni


# ---------- 신호·가중치 ----------
def carry_signal(F, k=K_MAIN):
    """연율 펀딩 캐리. F는 일별 펀딩 합(비율)."""
    return F.rolling(k, min_periods=max(1, k // 2)).mean() * ANN


def rebal_dates(C, start=START, weekday=6):
    """일요일 종가 리밸런스."""
    return [t for t in C.index if t.weekday() == weekday and t >= start]


def make_weights(C, F, uni, k=K_MAIN, n_side=N_SIDE, shuffle_rng=None):
    car = carry_signal(F, k)
    cols = C.columns
    W = pd.DataFrame(np.nan, index=C.index, columns=cols)
    keys = sorted(uni)
    sig_days = []
    for t in rebal_dates(C):
        past = [x for x in keys if x <= t]
        if not past:
            continue
        names = uni[past[-1]]
        s = car.loc[t, names].dropna()
        if len(s) < 2 * n_side:
            continue
        z = (s - s.mean()) / s.std(ddof=0)
        f = -z.clip(-CLIP, CLIP)
        if shuffle_rng is not None:
            f = pd.Series(shuffle_rng.permutation(f.values), index=f.index)
        f = f - f.mean()
        w = pd.Series(0.0, index=cols)
        w[f.index] = f.values / f.abs().sum()
        W.loc[t] = w.values
        sig_days.append(t)
    W = W.ffill().shift(1)
    W = W.loc[W.index >= START].fillna(0.0)
    return W, sig_days


def book(C, F, W):
    r = C.pct_change(fill_method=None)
    miss = W.notna() & r.isna() & (W.abs() > 0)
    price = (W * r.fillna(0.0)).sum(1)
    fund = -(W * F.fillna(0.0)).sum(1)
    turn = W.diff().abs().sum(1).fillna(0.0)
    cost = FEE * turn
    net = price + fund - cost
    live = W.abs().sum(1) > 0
    keep = W.index
    price, fund, cost, turn, net = (x.reindex(keep).fillna(0.0)
                                    for x in (price, fund, cost, turn, net))
    return dict(price=price[live], fund=fund[live], cost=cost[live], turn=turn[live],
                net=net[live], miss=int(miss.reindex(keep).fillna(False)[live].sum().sum()),
                gross=float(W.abs().sum(1)[live].mean()),
                netexp=float(W.sum(1)[live].mean()),
                rebals=int((turn[live] > 0).sum()))


# ---------- 통계 ----------
def nw_se(x, lag=HAC_L):
    x = np.asarray(x, float)
    n = len(x)
    xc = x - x.mean()
    s = xc @ xc / n
    for L in range(1, lag + 1):
        w = 1.0 - L / (lag + 1.0)
        s += 2.0 * w * (xc[L:] @ xc[:-L]) / n
    return float(np.sqrt(max(s, 0.0) / n)), float(s / max(xc @ xc / n, 1e-30))


def hac_t(x, lag=HAC_L):
    return float(np.asarray(x, float).mean() / nw_se(x, lag)[0])


def station_boot_sr(x, block=BLOCK, B=B, seed=SEEDS[0], ann=ANN):
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    nblk = int(np.ceil(n / block))
    st = rng.integers(0, n, nblk)
    idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
    s = x[idx].reshape(nblk, block)
    m = s.sum(1) / block
    v = s.var(1, ddof=1)
    return m / np.sqrt(v) * np.sqrt(ann)


def boot_sr(x, block=BLOCK, B=B, seed=SEEDS[0], ann=ANN):
    x = np.asarray(x, float)
    n = len(x)
    rng = np.random.default_rng(seed)
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, int(np.ceil(n / block)))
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
    return float((c / np.maximum.accumulate(c) - 1).min())


def cagr(r, n_days=None):
    r = np.asarray(r, float)
    n_days = n_days or len(r)
    return float(np.prod(1 + r) ** (ANN / n_days) - 1.0)


def summarize(name, r):
    r = np.asarray(r, float)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))
    t_h = hac_t(r)
    t_i = float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r))))
    return dict(name=name, n=int(len(r)), sr=round(sr, 4),
                mean_bp=round(float(r.mean() * 1e4), 3),
                sd_bp=round(float(r.std(ddof=1) * 1e4), 2),
                t_hac=round(t_h, 3), t_iid=round(t_i, 3),
                se_hac_ratio=round(nw_se(r)[1], 3),
                rho1=round(float(pd.Series(r).autocorr(1)), 4),
                cagr=round(cagr(r), 4), mdd=round(mdd(r), 4))


def judge(r):
    s = summarize("main", r)
    br = boot_sr(r)
    p_boot = float((br >= s["sr"]).mean())
    nl = null_sr(float(np.std(r, ddof=1)), len(r))
    p_null = float((nl >= s["sr"]).mean())
    p_main = max(p_boot, p_null)
    T = len(r) / ANN
    se_sr = float(np.sqrt((1 + s["sr"] ** 2 / 2) / T))
    mde = 2.8 * se_sr
    out = dict(s, p_boot=round(p_boot, 4), p_null=round(p_null, 4),
               p_main=round(p_main, 4), se_sr=round(se_sr, 4), mde=round(mde, 3),
               delta_star=DELTA_STAR)
    h = len(r) // 2
    return out, dict(split=str(pd.Timestamp(r.index[h]).date()),
                     h1=summarize("h1", r[:h]), h2=summarize("h2", r[h:]))


R_rebal = rebal_dates


def main():
    P = D.build()
    C, Q, F = P["close"], P["qv"], P["fund"]
    uni = build_universe(C, Q, F)
    W, days = make_weights(C, F, uni)
    bk = book(C, F, W)
    r = bk["net"]

    res = {"meta": P["meta"], "sample": dict(
        start=str(r.index[0].date()), end=str(r.index[-1].date()), days=int(len(r)),
        years=round(len(r) / ANN, 3), rebals=bk["rebals"],
        universe_mean=round(float(np.mean([len(v) for v in uni.values()])), 1),
        universe_months=len(uni), first_universe=str(pd.Timestamp(min(uni)).date()),
        miss_weight_days=bk["miss"], gross_mean=round(bk["gross"], 4),
        net_exp_mean=round(bk["netexp"], 5))}

    main_s, halves = judge(r)
    main_s.update(turn_mean=round(float(bk["turn"].mean()), 4),
                  cost_drag=round(float(bk["cost"].sum() * ANN / len(r)), 4))
    res["main"] = main_s
    res["halves"] = halves

    # 격자
    for k in K_GRID:
        Wk, _ = make_weights(C, F, uni, k=k)
        rk = book(C, F, Wk)["net"]
        sk, hk = judge(rk)
        res[f"grid_{k}"] = dict(sr=sk["sr"], mean_bp=sk["mean_bp"], t_hac=sk["t_hac"],
                                p_boot=sk["p_boot"], p_main=sk["p_main"], mde=sk["mde"],
                                halves=[hk["h1"]["sr"], hk["h2"]["sr"]])
    corrs = []
    base = None
    for k in K_GRID:
        Wk, _ = make_weights(C, F, uni, k=k)
        rk = book(C, F, Wk)["net"]
        base = rk if base is None else base
        corrs.append(float(rk.corr(r)))
    res["grid_corr"] = dict(pairs=[round(c, 4) for c in corrs],
                            median=round(float(np.median(corrs)), 4),
                            effective_n1=bool(np.median(corrs) > 0.9))

    # 다리 분해
    res["legs"] = dict(funding=summarize("funding", bk["fund"]),
                       price=summarize("price", bk["price"]),
                       cost=round(float(bk["cost"].sum()), 4))

    # 벤치
    cov = W.abs().gt(0).astype(float)
    ew = ((C.pct_change(fill_method=None) * cov).sum(1) / cov.sum(1).replace(0, np.nan))
    btc = C["BTCUSDT"].pct_change(fill_method=None)
    res["bench"] = {
        "btc": summarize("btc", btc.reindex(r.index).fillna(0.0)),
        "ew_long": summarize("ew_long", ew.reindex(r.index).fillna(0.0)),
        "corr_btc": round(float(r.corr(btc.reindex(r.index))), 4),
        "corr_ew": round(float(r.corr(ew.reindex(r.index))), 4)}

    # 플라시보
    rng = np.random.default_rng(SEEDS[2])
    srs = []
    for i in range(200):
        Wi, _ = make_weights(C, F, uni, shuffle_rng=np.random.default_rng(SEEDS[3] + i))
        ri = book(C, F, Wi)["net"]
        srs.append(float(ri.mean() / ri.std(ddof=1) * np.sqrt(ANN)))
    srs = np.array(srs)
    res["placebo"] = dict(n=int(len(srs)), mean=round(float(srs.mean()), 4),
                          sd=round(float(srs.std(ddof=1)), 4),
                          q05=round(float(np.quantile(srs, .05)), 4),
                          q95=round(float(np.quantile(srs, .95)), 4),
                          p_placebo=round(float((srs >= main_s["sr"]).mean()), 4),
                          obs=round(float(main_s["sr"]), 4))

    # 강건성
    W2, _ = make_weights(C, F, uni)
    bk2 = book(C, F, W2)
    robust = dict(
        cost_zero=summarize("cost_zero", (bk2["price"] + bk2["fund"]).values)["sr"],
        cost_2x=summarize("cost_2x", (bk2["price"] + bk2["fund"] - 2 * bk2["cost"]).values)["sr"],
        funding_only=summarize("funding_only", bk2["fund"].values)["sr"],
        price_only=summarize("price_only", bk2["price"].values)["sr"])
    W5, _ = make_weights(C, F, build_universe(C, Q, F, top=50, min_names=80), k=K_MAIN)
    robust["top50"] = summarize("top50", book(C, F, W5)["net"].values)["sr"]
    Wd, _ = make_weights(C, F, uni, k=1)
    robust["k1_daily"] = summarize("k1_daily", book(C, F, Wd)["net"].values)["sr"]
    res["robust"] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in robust.items()}

    # 연도
    yr = {}
    for y, g in pd.Series(r.values, index=r.index).groupby(r.index.year):
        s = summarize(str(y), g)
        yr[str(y)] = dict(n=s["n"], sr=s["sr"], mean_bp=s["mean_bp"])
    res["by_year"] = yr

    # 진단: 캐리 신호가 변동성 순위와 얼마나 겹치나(C008 재판인지 확인)
    vol = np.log(C).diff().rolling(30, min_periods=20).std(ddof=1)
    car_main = carry_signal(F, K_MAIN)
    cors = []
    for t in R_rebal(C):
        past = [x for x in sorted(uni) if x <= t]
        if not past:
            continue
        names = uni[past[-1]]
        a = car_main.loc[t, names].dropna()
        b = vol.loc[t, names].dropna()
        j = a.index.intersection(b.index)
        if len(j) >= 40:
            cors.append(float(a[j].rank().corr(b[j].rank())))
    res["diag"] = dict(carry_vol_rank_corr_median=round(float(np.median(cors)), 4),
                       n_rebal=int(len(cors)))

    # 상장폐지·거래중단 처리 진단
    held = W.abs().gt(0)
    last_seen = C.notna().cumsum()
    res["delist"] = dict(names_traded=int(held.any().sum()),
                         weight_days_missing_price=int((held & C.isna()).sum(1).gt(0).sum()))

    ok = (main_s["sr"] > 0 and main_s["p_main"] < 0.05 and main_s["mde"] <= DELTA_STAR
          and halves["h1"]["sr"] > 0 and halves["h2"]["sr"] > 0)
    res["verdict"] = dict(verdict="PASS" if ok else "FAIL",
                          sr_pos=bool(main_s["sr"] > 0),
                          p_ok=bool(main_s["p_main"] < 0.05),
                          mde_ok=bool(main_s["mde"] <= DELTA_STAR),
                          halves_ok=bool(halves["h1"]["sr"] > 0 and halves["h2"]["sr"] > 0))

    res["env"] = dict(python=platform.python_version(), pandas=pd.__version__,
                      numpy=np.__version__, seeds=SEEDS, block=BLOCK, boot=B, hac_lag=HAC_L)
    (OUT / "result.json").write_text(json.dumps(res, indent=1, ensure_ascii=False))
    pd.DataFrame({"net": r, "price": bk["price"], "fund": bk["fund"],
                  "cost": bk["cost"]}).to_csv(OUT / "book_daily.csv")
    print(json.dumps(res["sample"], ensure_ascii=False))
    print("main", json.dumps(res["main"], ensure_ascii=False))
    print("halves", halves["h1"]["sr"], halves["h2"]["sr"])
    print("grid", {k: res[f"grid_{k}"]["sr"] for k in K_GRID})
    print("legs", {k: (v["sr"] if isinstance(v, dict) else v) for k, v in res["legs"].items()})
    print("bench", {k: (v["sr"] if isinstance(v, dict) else v) for k, v in res["bench"].items()})
    print("placebo", res["placebo"])
    print("robust", res["robust"])
    print("verdict", res["verdict"])


if __name__ == "__main__":
    main()
