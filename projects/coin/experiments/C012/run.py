"""C012 — BTC 분산 위험프리미엄(숏 30일 분산 스왑).

사전등록: projects/coin/prereg.md ## C012 (커밋 TBD).
K_t = Deribit DVOL BTC 30일 내재변동성 지수(연율 %), RV_t = 다음 H일 실현변동성(1시간 로그수익, 연율 %).
숏 분산 스왑의 베가 정규화 손익 x = K − RV²/K (변동성 포인트). SR은 스케일에 불변이다.
주 통계량: 월별 x의 연율 샤프 SR (√12). p_main = max(p_boot, p_null).
"""
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = next(q for q in Path(__file__).resolve().parents
            if (q / "projects" / "coin").is_dir() and (q / "data" / "raw").exists())
RAW = ROOT / "data" / "raw" / "deribit"
OUT = Path(__file__).resolve().parent
BTC1D = ROOT / "data" / "raw" / "btcusdt_binance_1d.csv"

H_MAIN = 30
H_GRID = [14, 60, 90]
ANN_MONTHS = 12.0
HAC_L = 6
B = 10000
BLOCK = 6
DELTA_STAR = 1.5
SEEDS = [20261117, 20261118, 20261119]


def load():
    dv = pd.read_csv(RAW / "dvol_btc_1d.csv", index_col=0, parse_dates=True)
    h1 = pd.read_csv(RAW / "btc_1h.csv", index_col=0, parse_dates=True)
    dv = dv[dv["close"] > 0]
    return dv, h1


def rv_series(h1, days=H_MAIN):
    """각 시점 t에서 다음 days일 실현변동성(연율 %). 1시간 로그수익 사용."""
    lr = np.log(h1["close"]).diff().dropna()
    sq = (lr ** 2).resample("1h").sum()
    hours = days * 24
    fwd = sq.rolling(hours, min_periods=int(hours * 0.9)).sum().shift(-hours)
    rv = np.sqrt(fwd * (365.0 * 24.0) / hours) * 100
    rv = rv.dropna()
    # 일별 00:00 시점 값만 남긴다
    rv = rv[(rv.index.hour == 0) & (rv.index.minute == 0)]
    rv.index = rv.index.normalize()
    return rv[~rv.index.duplicated()]


def rolls(idx, days, start):
    """비중첩 창 시작점 목록."""
    out, t = [], start
    while t <= idx[-1]:
        j = idx.searchsorted(t)
        if j >= len(idx):
            break
        out.append(idx[j])
        t = idx[j] + pd.Timedelta(days=days)
    return out


def series(dv, rv, days, start, mode="all"):
    idx = dv.index
    starts = rolls(idx, days, start)
    rec = []
    for t in starts:
        if t not in rv.index:
            continue
        K = float(dv.loc[t, "close"])
        R = float(rv.loc[t])
        if mode == "cond" and K <= R:
            continue
        rec.append((t, K, R, K - R * R / K))
    d = pd.DataFrame(rec, columns=["t", "K", "RV", "x"]).set_index("t")
    return d


def hac_t(x, lags=HAC_L):
    x = np.asarray(x, float)
    n = len(x)
    mu = x.mean()
    e = x - mu
    g0 = float(e @ e) / n
    var = g0
    for L in range(1, lags + 1):
        w = 1 - L / (lags + 1)
        g = float(e[L:] @ e[:-L]) / n
        var += 2 * w * g
    se = np.sqrt(max(var, 1e-18) / n)
    return mu / se, se


def boot_sr(x, ann=ANN_MONTHS, B=B, block=BLOCK, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[0])
    x = np.asarray(x, float)
    n = len(x)
    n_blocks = int(np.ceil(n / block))
    out = np.empty(B)
    mu_all = x.mean()
    for b in range(B):
        st = rng.integers(0, n, n_blocks)
        idx = ((st[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        s = x[idx]
        out[b] = (s.mean() - mu_all) / s.std(ddof=1) * np.sqrt(ann)
    return out


def null_sr(x, ann=ANN_MONTHS, B=B, seed=None):
    rng = np.random.default_rng(seed if seed is not None else SEEDS[1])
    n, sd = len(x), np.std(x, ddof=1)
    z = rng.standard_normal((B, n)) * sd
    return z.mean(1) / z.std(1, ddof=1) * np.sqrt(ann)


def summarize(d, ann=ANN_MONTHS):
    x = d["x"].values
    sr = float(x.mean() / x.std(ddof=1) * np.sqrt(ann))
    t_h, se = hac_t(x)
    rho1 = float(pd.Series(x).autocorr(1))
    T = len(x) / ann
    se_sr = float(np.sqrt((1 + sr ** 2 / 2) / T))
    return dict(sr=sr, mean=float(x.mean()), sd=float(x.std(ddof=1)), n=int(len(x)), t_hac=float(t_h),
                se_hac=float(se), rho1=rho1, se_sr=se_sr, mde=2.8 * se_sr,
                prem_mean=float((d["K"] - d["RV"]).mean()),
                prem_median=float((d["K"] - d["RV"]).median()),
                k_mean=float(d["K"].mean()), rv_mean=float(d["RV"].mean()),
                hit=float((x > 0).mean()))


def main():
    dv, h1 = load()
    rv = rv_series(h1, H_MAIN)
    start = max(dv.index.min(), rv.index.min()) + pd.Timedelta(days=1)
    res = {"meta": dict(built=pd.Timestamp.utcnow().strftime("%Y-%m-%dT%H:%M"),
                        python=platform.python_version(),
                        dvol_start=str(dv.index.min().date()), dvol_end=str(dv.index.max().date()),
                        h1_start=str(h1.index.min()), h1_end=str(h1.index.max()),
                        seeds=SEEDS)}

    d_main = series(dv, rv, H_MAIN, start)
    s = summarize(d_main)
    tr = boot_sr(d_main["x"].values)
    p_boot = float((tr >= s["sr"]).mean())
    nl = null_sr(d_main["x"].values)
    p_null = float((nl >= s["sr"]).mean())
    s["p_boot"] = p_boot
    s["p_null"] = p_null
    s["p_main"] = max(p_boot, p_null)
    s["start"] = str(d_main.index[0].date())
    s["end"] = str(d_main.index[-1].date())
    s["delta_star"] = DELTA_STAR
    res["main"] = s

    # 반쪽 분할
    n = len(d_main)
    mid = n // 2
    res["halves"] = dict(split=str(d_main.index[mid].date()),
                         h1=summarize(d_main.iloc[:mid]), h2=summarize(d_main.iloc[mid:]))

    # 격자(만기)
    res["grid"] = {}
    for h in H_GRID:
        rvh = rv_series(h1, h) if h != H_MAIN else rv
        dh = series(dv, rvh, h, start)
        if len(dh) > 10:
            res["grid"][f"h{h}"] = summarize(dh)

    # 조건부(내재가 직전 실현보다 높을 때만) — 진단
    res["cond"] = summarize(series(dv, rv, H_MAIN, start, mode="cond"))

    # 진단: 만기별 상관, 롱 분산 스왑(부호 반전) 손익
    res["diag"] = dict(
        corr_grid=float(pd.Series({k: v["sr"] for k, v in res["grid"].items()}).corr(
            pd.Series({k: v["sr"] for k, v in res["grid"].items()}))),
        worst=float(d_main["x"].min()), best=float(d_main["x"].max()),
        sd_frac_by_year={str(y): round(float(g["x"].std(ddof=1) if len(g) > 2 else np.nan), 2)
                         for y, g in d_main.groupby(d_main.index.year)},
    )
    res["by_year"] = {str(y): dict(n=int(len(g)), mean=float(g["x"].mean()),
                                   k=float(g["K"].mean()), rv=float(g["RV"].mean()))
                      for y, g in d_main.groupby(d_main.index.year)}

    # 판정
    ok_sign = s["sr"] > 0
    ok_p = s["p_main"] < 0.05
    ok_mde = s["mde"] <= DELTA_STAR
    ok_h = res["halves"]["h1"]["sr"] > 0 and res["halves"]["h2"]["sr"] > 0
    if not ok_mde:
        verdict = "미확정"
    elif ok_sign and ok_p and ok_h:
        verdict = "WATCH"
    else:
        verdict = "FAIL"
    res["verdict"] = dict(verdict=verdict, sign_ok=ok_sign, p_ok=ok_p, mde_ok=ok_mde, halves_ok=ok_h)

    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=float, ensure_ascii=False))
    d_main.to_csv(OUT / "book_monthly.csv")
    print("main", {k: (round(v, 3) if isinstance(v, float) else v) for k, v in s.items()})
    print("halves", res["halves"]["h1"]["sr"], res["halves"]["h2"]["sr"])
    print("grid", {k: (round(v["sr"], 3), round(v["mean"], 2), v["n"]) for k, v in res["grid"].items()})
    print("cond", round(res["cond"]["sr"], 3), res["cond"]["n"])
    print("by_year", {k: (round(v["mean"], 2), round(v["k"], 1), round(v["rv"], 1))
                      for k, v in res["by_year"].items()})
    print("verdict", res["verdict"])


if __name__ == "__main__":
    main()
