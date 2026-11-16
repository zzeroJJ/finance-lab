"""C007 — BTC 일별 단기 되돌림: 5일 표준화 수익의 롱 온리 오버레이.

사전등록: projects/coin/prereg.md ## C007 (커밋 531a309).
주 통계량: r_{t+1}(bp) = a + beta*f_t + e 의 기울기. HAC(10) t, 블록 부트스트랩(21일) p.
자료: data/raw/btcusdt_binance_1d.csv, data/raw/ethusdt_binance_1d.csv
"""
import json
import os
import platform
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
RAW = ROOT / "data" / "raw"
OUT = Path(__file__).resolve().parent
CH = OUT

SEEDS = [20261116, 3101, 3102, 3103]
B = 10000
BLOCK = 21
K_MAIN = 5
K_GRID = [3, 5, 10]
SIG_N = 60
ZCLIP = 3.0
FEE = 10.0          # bp per unit turnover
DELTA_STAR = 10.0   # bp/day per 1 f
ANN = 365.0


def load(sym="btcusdt"):
    d = pd.read_csv(RAW / f"{sym}_binance_1d.csv", parse_dates=["date"], index_col="date")
    d = d[~d.index.duplicated()].sort_index()
    return d.close.astype(float)


def signal(p, k=K_MAIN, sig_n=SIG_N):
    lp = np.log(p)
    r = lp.diff() * 10000.0
    sig = r.rolling(sig_n, min_periods=sig_n).std(ddof=1)
    z = ((lp - lp.shift(k)) * 10000.0) / (sig * np.sqrt(k))
    f = (-z).clip(-ZCLIP, ZCLIP)
    return r, f


def ols_beta(f, y):
    f = np.asarray(f, float)
    y = np.asarray(y, float)
    fc = f - f.mean()
    return float((fc * (y - y.mean())).sum() / (fc * fc).sum())


def nw_se(x, y, lag=10):
    """Newey-West SE of the OLS slope of y on x (single regressor)."""
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    n = len(x)
    xc = x - x.mean()
    yc = y - y.mean()
    sxx = (xc * xc).sum() / n
    b = (xc * yc).sum() / (xc * xc).sum()
    u = yc - b * xc
    xu = xc * u
    s = (xu * xu).sum() / n
    for l in range(1, lag + 1):
        w = 1.0 - l / (lag + 1.0)
        g = (xu[l:] * xu[:-l]).sum() / n
        s += 2.0 * w * g
    se = np.sqrt(s / sxx / n)
    se_iid = np.sqrt(((u * u).sum() / (n - 2)) / ((xc * xc).sum()))
    return float(b), float(se), float(se_iid)


def block_boot_beta(f, y, B=B, block=BLOCK, seed=SEEDS[0], chunk=1000, ret_all=False):
    """Circular block bootstrap p for beta under the observed pair sample."""
    f = np.asarray(f, float)
    y = np.asarray(y, float)
    n = len(f)
    fc = f - f.mean()
    yc = y - y.mean()
    obs = (fc * yc).sum() / (fc * fc).sum()
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    hits = 0
    above0 = 0
    below0 = 0
    done = 0
    while done < B:
        m = min(chunk, B - done)
        starts = rng.integers(0, n, size=(m, nb))
        idx = (starts[:, :, None] + np.arange(block)[None, None, :]) % n
        idx = idx.reshape(m, nb * block)[:, :n]
        fs = fc[idx]
        ys = yc[idx]
        bs = (fs * ys).sum(axis=1) / (fs * fs).sum(axis=1)
        hits += int((bs >= obs).sum())
        above0 += int((bs >= 0).sum())
        below0 += int((bs <= 0).sum())
        done += m
    if ret_all:
        return {"p_ge_obs": hits / B, "p_ge_0": above0 / B, "p_le_0": below0 / B, "obs": float(obs)}
    return float(hits / B), float(obs)


def null_p(f, y, B=B, seed=SEEDS[1], lag=10, chunk=1000):
    """p from an iid normal null for y, same f, same estimator, HAC-free normal approx."""
    f = np.asarray(f, float)
    y = np.asarray(y, float)
    obs, se, _ = nw_se(f, y, lag)
    rng = np.random.default_rng(seed)
    sd = y.std(ddof=1)
    mu = y.mean()
    hits = 0
    done = 0
    while done < B:
        m = min(chunk, B - done)
        ysim = rng.normal(mu, sd, size=(m, len(f)))
        fc = f - f.mean()
        bs = (fc[None, :] * (ysim - ysim.mean(axis=1, keepdims=True))).sum(axis=1) / (fc * fc).sum()
        hits += int((bs >= obs).sum())
        done += m
    return float(hits / B)


def _erf(x):
    from math import erf
    return erf(x)


def rho1(x):
    x = np.asarray(x, float)
    return float(np.corrcoef(x[1:], x[:-1])[0, 1])


def perf(r_bp, fee_bp_series=None):
    """r_bp: daily net return in bp (before fee). fee subtracted here if given."""
    x = np.asarray(r_bp, float)
    if fee_bp_series is not None:
        x = x - np.asarray(fee_bp_series, float)
    eq = np.cumprod(1.0 + x / 10000.0)
    n = len(x)
    cagr = eq[-1] ** (ANN / n) - 1.0 if n else np.nan
    peak = np.maximum.accumulate(eq)
    mdd = float((eq / peak - 1.0).min())
    sd = x.std(ddof=1)
    sharpe = x.mean() / sd * np.sqrt(ANN) if sd > 0 else np.nan
    calmar = cagr / abs(mdd) if mdd < 0 else np.nan
    return {
        "n": int(n),
        "cagr": float(cagr),
        "mdd": float(mdd),
        "sharpe": float(sharpe),
        "calmar": float(calmar),
        "total": float(eq[-1] - 1.0),
        "end_date": None,
    }


def build(p, k=K_MAIN, fee=FEE, sig_n=SIG_N, w_of_f=None):
    """f_t and simple return r_{t+1} in bp, weight w_t, turnover fee in bp."""
    r, f = signal(p, k, sig_n)
    rs = (p.shift(-1) / p - 1.0) * 10000.0
    df = pd.DataFrame({"f": f, "r": rs}).dropna()
    if w_of_f is None:
        w = (0.5 + 0.5 * df.f).clip(0, 1)
    else:
        w = w_of_f(df.f)
    if fee is None:
        fee_ser = pd.Series(0.0, index=df.index)
    else:
        fee_ser = w.diff().abs().fillna(w.iloc[0]) * fee
    gross = w * df.r
    net = gross - fee_ser
    return df, w, gross, net, fee_ser


def bh(p):
    r = np.log(p).diff().dropna() * 10000.0
    return pd.Series((np.exp(r / 10000.0) - 1.0) * 10000.0, index=r.index)


def main():
    res = {}
    p = load("btcusdt")
    r_full, f_full = signal(p, K_MAIN)
    df, w, gross, net, fee_ser = build(p)
    # regression sample: (f_t, log r_{t+1}) in bp
    pair = pd.DataFrame({"f": f_full, "r": r_full.shift(-1)}).dropna()
    f = pair.f.values
    y = pair.r.values

    b, se, se_iid = nw_se(f, y, lag=10)
    bb = block_boot_beta(f, y, seed=SEEDS[0], ret_all=True)
    p_boot = bb["p_ge_obs"]
    p_null = null_p(f, y, seed=SEEDS[1])
    p_main = max(p_boot, p_null)
    mde = 2.8 * se
    t_hac = b / se
    t_iid = b / se_iid

    r0 = rho1(net.values)
    _, se_s, se_s_iid = nw_se(w.values, net.values, lag=10)
    pers = {"rho1": r0, "se_hac_over_iid": float(se_s / se_s_iid)}

    res["main"] = {
        "k": K_MAIN, "n": int(len(f)),
        "start": str(pair.index[0].date()), "end": str(pair.index[-1].date()),
        "f_sd": float(np.std(f, ddof=1)), "f_mean": float(np.mean(f)),
        "beta_bp_per_day": b, "se_hac": se, "se_iid": se_iid,
        "t_hac": float(t_hac), "t_iid": float(t_iid),
        "p_boot": p_boot, "p_null": p_null, "p_main": p_main,
        "p_boot_ge0": bb["p_ge_0"], "p_boot_le0": bb["p_le_0"],
        "p_two_sided_hac": float(2.0 * min(0.5, 0.5 * (1.0 - _erf(abs(t_hac) / np.sqrt(2.0))))),
        "mde": mde, "delta_star": DELTA_STAR,
        "mde_pass": bool(mde <= DELTA_STAR),
        "n_required": float((2.8 * y.std(ddof=1) / (DELTA_STAR * np.std(f, ddof=1))) ** 2),
        "persistence": pers,
    }

    # performance table
    bh_ret = ((p.shift(-1) / p - 1.0) * 10000.0).reindex(net.index)
    const = 0.5 * bh_ret
    tabs = {}
    tabs["tilt_net"] = perf(net.values); tabs["tilt_net"]["end_date"] = str(net.index[-1].date())
    tabs["tilt_gross"] = perf(gross.values); tabs["tilt_gross"]["end_date"] = str(net.index[-1].date())
    tabs["bh"] = perf(bh_ret.values); tabs["bh"]["end_date"] = str(bh_ret.index[-1].date())
    tabs["const50"] = perf(const.values); tabs["const50"]["end_date"] = str(const.index[-1].date())
    res["perf"] = tabs
    res["avg_exposure"] = float(w.mean())
    res["avg_turnover"] = float(w.diff().abs().mean())

    # grid
    grid = {}
    for k in K_GRID:
        pair_k = pd.DataFrame({"f": signal(p, k)[1], "r": r_full.shift(-1)}).dropna()
        bk, sek, _ = nw_se(pair_k.f.values, pair_k.r.values, lag=10)
        pbk, _ = block_boot_beta(pair_k.f.values, pair_k.r.values, B=2000, seed=SEEDS[0])
        grid[f"k{k}"] = {"n": int(len(pair_k)), "beta": bk, "t_hac": float(bk / sek),
                         "p_boot": pbk, "mde": float(2.8 * sek)}
    res["grid"] = grid

    # ETH replication
    pe = load("ethusdt")
    re_, fe_ = signal(pe, K_MAIN)
    paire = pd.DataFrame({"f": fe_, "r": re_.shift(-1)}).dropna()
    be, see, _ = nw_se(paire.f.values, paire.r.values, lag=10)
    pbe, _ = block_boot_beta(paire.f.values, paire.r.values, B=2000, seed=SEEDS[0])
    res["eth"] = {"n": int(len(paire)), "start": str(paire.index[0].date()), "end": str(paire.index[-1].date()),
                  "beta": be, "t_hac": float(be / see), "p_boot": pbe, "mde": float(2.8 * see)}

    # halves
    halves = {}
    for name, (a, z) in {"h1": ("2017-11-21", "2022-06-30"), "h2": ("2022-07-01", "2026-11-11")}.items():
        m = (pair.index >= a) & (pair.index <= z)
        bh_, seh, _ = nw_se(pair.f[m], pair.r[m], lag=10)
        halves[name] = {"n": int(m.sum()), "beta": bh_, "t_hac": float(bh_ / seh),
                        "p_boot": block_boot_beta(pair.f[m].values, pair.r[m].values, B=2000, seed=SEEDS[0])[0]}
    res["halves"] = halves

    # costs
    costs = {}
    for fee in (0.0, 10.0, 20.0):
        d2, w2, g2, n2, fe2 = build(p, K_MAIN, fee)
        costs[f"fee{fee:g}"] = perf(n2.values)
        costs[f"fee{fee:g}"]["end_date"] = str(n2.index[-1].date())
    res["costs"] = costs

    # weekly rebalance
    d3, w3, g3, n3, fe3 = build(p, K_MAIN, FEE)
    keep = pd.Series(False, index=w3.index)
    keep.iloc[::7] = True
    w3w = w3.where(keep).ffill().fillna(0.0)
    net_w = w3w * d3.r - w3w.diff().abs().fillna(w3w.iloc[0]) * FEE
    res["weekly"] = perf(net_w.values)
    res["weekly"]["end_date"] = str(net_w.index[-1].date())

    # no sigma normalization
    lp = np.log(p)
    z_raw = -((lp - lp.shift(K_MAIN)) * 10000.0) / 50.0
    f_raw = z_raw.clip(-ZCLIP, ZCLIP)
    pair_raw = pd.DataFrame({"f": f_raw, "r": r_full.shift(-1)}).dropna()
    br, ser, _ = nw_se(pair_raw.f.values, pair_raw.r.values, lag=10)
    res["no_sigma_norm"] = {"n": int(len(pair_raw)), "beta": br, "t_hac": float(br / ser),
                            "p_boot": block_boot_beta(pair_raw.f.values, pair_raw.r.values, B=2000, seed=SEEDS[0])[0]}

    # yearly beta
    yr = {}
    for y_, g in pair.groupby(pair.index.year):
        if len(g) > 100:
            by_, sey, _ = nw_se(g.f.values, g.r.values, lag=10)
            yr[str(y_)] = {"n": int(len(g)), "beta": by_, "t_hac": float(by_ / sey)}
    res["yearly"] = yr

    # verdict
    if b > 0 and p_main < 0.05 and mde <= DELTA_STAR:
        grade = "WATCH"
    elif p_main > 0.10 and mde <= DELTA_STAR:
        grade = "FAIL"
    else:
        grade = "미확정"
    res["verdict"] = {"grade": grade, "mde_gate": bool(mde <= DELTA_STAR),
                      "sign": "부호 일치" if b > 0 else "부호 반대"}
    res["seeds"] = SEEDS
    res["env"] = {"os": platform.platform(), "python": platform.python_version(),
                  "numpy": np.__version__, "pandas": pd.__version__}
    res["data"] = {
        "btcusdt_binance_spot_1d": {"path": "data/raw/btcusdt_binance_1d.csv",
                                    "sha256": "dc6cdf9da94c3bc77bcef58117d3915aa8bfaf0e71881d99fad3f10cda5975ef",
                                    "period_start": "2017-08-17", "period_end": "2026-11-11"},
        "ethusdt_binance_spot_1d": {"path": "data/raw/ethusdt_binance_1d.csv",
                                    "sha256": "28e5b6a4ea3a4b7063e6c157c9aa3a5fc33e026e5cf54ea7dab0d981ff25a652",
                                    "period_start": "2017-08-17"},
    }

    print(json.dumps(res, indent=2, ensure_ascii=False, default=float))
    with open(OUT / "result_raw.json", "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=2, ensure_ascii=False, default=float)

    # chart
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.2))
    bh_eq = np.cumprod(1 + bh_ret.values / 10000.0)
    net_eq = np.cumprod(1 + net.values / 10000.0)
    c50_eq = np.cumprod(1 + const.values / 10000.0)
    ax[0].plot(net.index, net_eq, label=f"C007 tilt net (Calmar {tabs['tilt_net']['calmar']:.2f})", lw=1.2)
    ax[0].plot(bh_ret.index, bh_eq, label="BTC buy and hold", lw=1.0, alpha=0.7)
    ax[0].plot(const.index, c50_eq, label="constant 50%", lw=1.0, alpha=0.7)
    ax[0].set_yscale("log"); ax[0].legend(); ax[0].set_title("C007 equity, 2017-11-21 to 2026-11-11")
    ax[1].plot(pair.index, pair.f.rolling(30).mean(), label="f (30d mean)", lw=1.0)
    ax[1].axhline(0, color="k", lw=0.6)
    ax[1].set_title(f"signal f, beta {b:.2f} bp/day (t {t_hac:.2f})")
    ax[1].legend()
    fig.tight_layout()
    fig.savefig(CH / "c007_tilt_vs_bh.png", dpi=110)
    print("saved chart")


if __name__ == "__main__":
    main()
