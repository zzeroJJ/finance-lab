"""C013 — 크로스섹션 단기 되돌림(상위 100, 달러중립, 일별 리밸런스).

사전등록: projects/coin/prereg.md ## C013 (커밋 TBD).
신호: past_i = 지난 k일 로그수익 → 횡단면 z → f = clip(−z, ±3)(되돌림이므로 부호를 뒤집는다)
      → 평균 제거 → w = f/Σ|f|. 일별 리밸런스, 비용 5bp/회전.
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
MIN_SIG = 40
K_MAIN = 3
K_GRID = [1, 2, 5]
CLIP = 3.0
START = pd.Timestamp("2021-08-02")
B = 10000
BLOCK = 21
HAC_L = 30
DELTA_STAR = 1.5
SEEDS = [20261118, 20261119, 20261120, 20261121]
N_PLACEBO = 60


def month_ends(idx):
    s = pd.Series(idx, index=idx)
    return [pd.Timestamp(x) for x in s.groupby([idx.year, idx.month]).max().values]


def build_universe(C, Q, top=TOP, min_names=MIN_NAMES):
    age = C.notna().cumsum()
    qv30 = Q.rolling(30, min_periods=20).mean()
    uni = {}
    for me in month_ends(C.index):
        ok = (age.loc[me] >= MIN_AGE) & C.loc[me].notna() & qv30.loc[me].notna()
        cand = qv30.loc[me][ok].dropna()
        if len(cand) < min_names:
            continue
        uni[me] = list(cand.nlargest(top).index)
    return uni


def past_return(C, k):
    return np.log(C).diff(k)


def make_weights(C, Q, uni, k=K_MAIN, shuffle_rng=None, start=START):
    pr = past_return(C, k)
    cols = C.columns
    W = pd.DataFrame(0.0, index=C.index, columns=cols)
    days = [t for t in C.index if t >= start]
    uni_keys = sorted(uni)
    for t in days:
        past = [x for x in uni_keys if x < t]
        if not past:
            continue
        names = uni[past[-1]]
        s = pr.loc[t, names].dropna()
        if len(s) < MIN_SIG:
            continue
        z = (s - s.mean()) / s.std(ddof=1)
        f = (-z).clip(-CLIP, CLIP)  # 되돌림: 과거 상승은 숏
        if shuffle_rng is not None:
            f = pd.Series(shuffle_rng.permutation(f.values), index=f.index)
        f = f - f.mean()
        denom = float(f.abs().sum())
        if denom == 0 or not np.isfinite(denom):
            continue
        W.loc[t, f.index] = (f / denom).values
    return W


def book(C, W, fee=FEE, delay=1):
    R = np.log(C).diff().shift(-delay)  # t 종가 신호 → t+1 수익
    gross = (W * R).sum(1)
    turn = W.diff().abs().sum(1)
    cost = turn * fee
    live = W.abs().sum(1) > 0
    net = (gross - cost)[live]
    return dict(gross=gross[live], cost=cost[live], net=net.fillna(0.0), turn=turn[live],
                gross_exp=float(W.abs().sum(1)[live].mean()),
                net_exp=float(W.sum(1)[live].mean()),
                rebals=int((turn[live] > 0).sum()))


def hac_t(x, lags=HAC_L):
    x = np.asarray(x, float)
    n = len(x)
    e = x - x.mean()
    var = float(e @ e) / n
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        var += 2 * w * float(e[L:] @ e[:-L]) / n
    se = np.sqrt(max(var, 1e-18) / n)
    return float(x.mean() / se), float(se)


def boot_sr(x, ann=ANN, B=B, block=BLOCK, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[1])
    x = np.asarray(x, float)
    n = len(x)
    nb = int(np.ceil(n / block))
    out = np.empty(B)
    for b in range(B):
        st = rng.integers(0, n, nb)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        s = x[idx]
        out[b] = s.mean() / s.std(ddof=1) * np.sqrt(ann)
    return out


def null_sr(std, n, B=B, ann=ANN, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[2])
    z = rng.standard_normal((B, n)) * std
    return z.mean(1) / z.std(1, ddof=1) * np.sqrt(ann)


def summarize(r):
    r = np.asarray(r, float)
    sr = float(r.mean() / r.std(ddof=1) * np.sqrt(ANN))
    t_h, se = hac_t(r)
    T = len(r) / ANN
    se_sr = float(np.sqrt((1 + sr ** 2 / 2) / T))
    c = (1 + r).cumprod()
    return dict(sr=sr, mean_bp=float(r.mean() * 1e4), sd_bp=float(r.std(ddof=1) * 1e4),
                n=int(len(r)), t_hac=t_h, t_iid=float(r.mean() / (r.std(ddof=1) / np.sqrt(len(r)))),
                rho1=float(pd.Series(r).autocorr(1)), se_sr=se_sr, mde=2.8 * se_sr,
                cagr=float(c[-1] ** (ANN / len(r)) - 1), mdd=float((c / np.maximum.accumulate(c) - 1).min()))


def judge(r):
    s = summarize(r)
    br = boot_sr(r)
    p_boot = float((br >= s["sr"]).mean())
    nl = null_sr(float(np.std(r, ddof=1)), len(r))
    p_null = float((nl >= s["sr"]).mean())
    s["p_boot"] = p_boot
    s["p_null"] = p_null
    s["p_main"] = max(p_boot, p_null)
    return s, br


def main():
    P = D.build()
    C, Q = P["close"], P["qv"]
    uni = build_universe(C, Q)
    res = {"meta": dict(built=pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M"),
                        python=platform.python_version(), symbols=P["meta"]["symbols"], seeds=SEEDS)}

    W = make_weights(C, Q, uni)
    bk = book(C, W)
    r = bk["net"]
    res["sample"] = dict(start=str(r.index[0].date()), end=str(r.index[-1].date()),
                         days=int(len(r)), years=float(len(r) / ANN), months=len(uni),
                         universe_mean=float(np.mean([len(v) for v in uni.values()])),
                         turn_mean=float(bk["turn"].mean()),
                         cost_drag=float(bk["cost"].mean() * ANN))

    s, br = judge(r.values)
    s["delta_star"] = DELTA_STAR
    res["main"] = s

    mid = len(r) // 2
    res["halves"] = dict(split=str(r.index[mid].date()),
                         h1=summarize(r.values[:mid]), h2=summarize(r.values[mid:]))

    res["grid"] = {}
    for k in K_GRID:
        Wk = make_weights(C, Q, uni, k=k)
        rk = book(C, Wk)["net"]
        res["grid"][f"k{k}"] = summarize(rk.values)

    # 진단
    res["robust"] = dict(
        cost_zero=summarize(bk["gross"].values)["sr"],
        cost_2x=summarize((bk["gross"] - 2 * bk["cost"]).values)["sr"],
        delayed_2d=summarize(book(C, W, delay=2)["net"].values)["sr"],
    )
    # 무작위 가중치 플라시보(같은 회전 규모)
    srs = []
    for i in range(N_PLACEBO):
        Wi = make_weights(C, Q, uni, shuffle_rng=np.random.default_rng(SEEDS[3] + i))
        ri = book(C, Wi)["net"]
        srs.append(float(ri.mean() / ri.std(ddof=1) * np.sqrt(ANN)))
    srs = np.array(srs)
    res["placebo"] = dict(n=N_PLACEBO, mean=float(srs.mean()), sd=float(srs.std(ddof=1)),
                          q05=float(np.quantile(srs, .05)), q95=float(np.quantile(srs, .95)),
                          p_placebo=float((srs >= s["sr"]).mean()), obs=s["sr"])

    res["bench"] = {}
    btc = C["BTCUSDT"].pct_change().reindex(r.index)
    res["bench"]["btc"] = summarize(btc.dropna().values)
    res["bench"]["corr_btc"] = float(np.corrcoef(r.values, btc.fillna(0).values)[0, 1])

    res["by_year"] = {str(y): dict(n=int(len(g)), sr=float(g.mean() / g.std(ddof=1) * np.sqrt(ANN)),
                                   mean_bp=float(g.mean() * 1e4))
                      for y, g in r.groupby(r.index.year)}

    ok_sign = s["sr"] > 0
    ok_p = s["p_main"] < 0.05
    ok_mde = s["mde"] <= DELTA_STAR
    ok_h = res["halves"]["h1"]["sr"] > 0 and res["halves"]["h2"]["sr"] > 0
    verdict = "미확정" if not ok_mde else ("WATCH" if (ok_sign and ok_p and ok_h) else "FAIL")
    res["verdict"] = dict(verdict=verdict, sign_ok=ok_sign, p_ok=ok_p, mde_ok=ok_mde, halves_ok=ok_h)

    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    r.to_csv(OUT / "book_daily.csv")
    print("sample", res["sample"])
    print("main", {k: (round(v, 4) if isinstance(v, float) else v)
                   for k, v in s.items() if k in
                   ("sr", "mean_bp", "sd_bp", "n", "t_hac", "t_iid", "rho1", "mde", "p_main", "cagr", "mdd")})
    print("halves", round(res["halves"]["h1"]["sr"], 3), round(res["halves"]["h2"]["sr"], 3))
    print("grid", {k: (round(v["sr"], 3), round(v["t_hac"], 2)) for k, v in res["grid"].items()})
    print("robust", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in res["robust"].items()})
    print("placebo", res["placebo"])
    print("by_year", {k: (round(v["sr"], 2), round(v["mean_bp"], 1)) for k, v in res["by_year"].items()})
    print("verdict", res["verdict"])


if __name__ == "__main__":
    main()
