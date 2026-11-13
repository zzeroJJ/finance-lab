"""C006 — 교차 거래소 델타중립 캐리: Coinbase BTC-USD 현물 롱 + Binance UM BTCUSDT 무기한 숏.

사전등록: 같은 폴더 prereg.md (커밋 bb7f052).
r_t = (CB_t/CB_{t-1}-1) - (P_t/P_{t-1}-1) + f_t - c_t
주 통계량: 월 집계 연율 샤프 (n=82개월). 일별 t는 보고만.
"""
import json
import os
import platform
from math import erfc, sqrt

import numpy as np
import pandas as pd

RAW = "data/raw"
SIDS = [20261114, 2101, 2102, 2103]
B = 10000
FEE_RT = 0.0015
START, END = "2020-01-01", "2026-10-31"
OUT = "projects/coin/experiments/C006"


def perp_klines(sym):
    d = pd.read_csv(f"{RAW}/um/kl/{sym}.csv", header=None)
    idx = pd.to_datetime(d[0].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def perp_funding(sym):
    d = pd.read_csv(f"{RAW}/um/fr/{sym}.csv", header=None)
    t = pd.to_numeric(d[0], errors="coerce")
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def coinbase(path="btcusd_coinbase_1d.csv"):
    d = pd.read_csv(f"{RAW}/{path}", parse_dates=["date"], index_col="date")
    return d.close.astype(float)


def binance_spot(sym):
    d = pd.read_csv(f"{RAW}/{sym}_binance_1d.csv", parse_dates=["date"], index_col="date")
    return d.close.astype(float)


def build(spot_series, perp_sym="BTCUSDT", fee_rt=FEE_RT):
    p, f = perp_klines(perp_sym), perp_funding(perp_sym)
    df = pd.DataFrame({"spot": spot_series, "perp": p}).dropna().loc[START:END]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df["fund"] = f.reindex(df.index).fillna(0.0)
    df["basis"] = df.perp / df.spot - 1
    df["carry"] = rs - rp + df.fund
    df["fee"] = 0.0
    df.iloc[0, df.columns.get_loc("fee")] = fee_rt
    df.iloc[-1, df.columns.get_loc("fee")] = fee_rt
    df["ret"] = df.carry - df.fee
    return df.dropna(subset=["ret"])


def sharpe_d(r):
    r = np.asarray(r, float)
    return r.mean() / r.std(ddof=1) * np.sqrt(365)


def sharpe_m(r):
    r = np.asarray(r, float)
    return r.mean() / r.std(ddof=1) * np.sqrt(12)


def monthly(r):
    r = pd.Series(r)
    return (1 + r).resample("ME").prod() - 1


def nw_t(x, lag):
    x = np.asarray(x, float)
    n = len(x)
    mu = x.mean()
    xc = x - mu
    s = (xc @ xc) / n
    for L in range(1, lag + 1):
        g = (xc[L:] @ xc[:-L]) / n
        s += 2 * (1 - L / (lag + 1)) * g
    se = sqrt(s / n)
    return float(mu / se)


def iid_t(x):
    x = np.asarray(x, float)
    return float(x.mean() / (x.std(ddof=1) / sqrt(len(x))))


def rho1(x):
    x = np.asarray(x, float)
    return float(np.corrcoef(x[1:], x[:-1])[0, 1])


def p_two_sided(t):
    return erfc(abs(t) / sqrt(2))


def p_boot_m(r, sr_obs, seed, B=B, block=3):
    r = np.asarray(r, float)
    x = r - r.mean()
    n = len(x)
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    hits, done = 0, 0
    while done < B:
        m = min(1000, B - done)
        starts = rng.integers(0, n, size=(m, nb))
        idx = (starts[:, :, None] + np.arange(block)[None, None, :]).reshape(m, -1)[:, :n] % n
        samp = x[idx]
        sr = samp.mean(1) / samp.std(1, ddof=1) * np.sqrt(12)
        hits += int((sr >= sr_obs).sum())
        done += m
    return hits / B


def p_null_m(r, sr_obs, seed, B=B):
    r = np.asarray(r, float)
    n, sd = len(r), r.std(ddof=1)
    rng = np.random.default_rng(seed)
    hits, done = 0, 0
    while done < B:
        m = min(1000, B - done)
        samp = rng.standard_normal((m, n)) * sd
        sr = samp.mean(1) / samp.std(1, ddof=1) * np.sqrt(12)
        hits += int((sr >= sr_obs).sum())
        done += m
    return hits / B


def mdd(r):
    eq = (1 + pd.Series(r)).cumprod()
    return float((eq / eq.cummax() - 1).min())


def summary_daily(r, label):
    r = pd.Series(r).dropna()
    se_iid0 = sqrt(1 / (len(r) / 365))
    ratio = iid_t(r) / nw_t(r, 30)
    return dict(label=label, n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()),
                mean_bp=float(r.mean() * 1e4), sd_bp=float(r.std(ddof=1) * 1e4),
                sharpe=float(sharpe_d(r)), rho1=float(rho1(r)), nw_t_l30=float(nw_t(r, 30)),
                iid_t=float(iid_t(r)), se_hac_over_iid=float(ratio),
                mde_sr0=float(2.8 * se_iid0), mde_sr0_hac=float(2.8 * se_iid0 * ratio),
                cagr=float((1 + r).prod() ** (365 / len(r)) - 1), mdd=float(mdd(r)))


def summary_monthly(m, label):
    m = pd.Series(m).dropna()
    n = len(m)
    # 연율 샤프의 iid 표준오차는 sqrt(12/n). sqrt(1/n)은 월 샤프의 SE다(2026-11-14 정정).
    se_iid0 = sqrt(12 / n)
    ratio = iid_t(m) / nw_t(m, 3)
    return dict(label=label, n_months=int(n), sharpe=float(sharpe_m(m)), mean_pct=float(m.mean() * 100),
                sd_pct=float(m.std(ddof=1) * 100), rho1=float(rho1(m)), nw_t_l3=float(nw_t(m, 3)),
                iid_t=float(iid_t(m)), se_hac_over_iid=float(ratio), mde=float(2.8 * se_iid0),
                mde_hac=float(2.8 * se_iid0 * ratio))


def selftest_fp(seed, B_=500):
    """월 집계 위양성: 펀딩 0, 두 다리 독립 iid 정규. 82개월."""
    rng = np.random.default_rng(seed)
    n_days = 2496
    hits = 0
    for _ in range(B_):
        a = rng.standard_normal(n_days) * 0.02
        b = rng.standard_normal(n_days) * 0.02
        r = pd.Series(a - b, index=pd.date_range("2020-01-01", periods=n_days, freq="D"))
        m = monthly(r)
        sr = sharpe_m(m)
        pb = p_boot_m(m, sr, seed, B=200, block=3)
        pn = p_null_m(m, sr, seed + 1, B=200)
        hits += int(max(pb, pn) < 0.05)
    return hits / B_


def selftest_power(seed, B_=200, carry=0.0004):
    rng = np.random.default_rng(seed)
    n_days = 2496
    hits = 0
    for _ in range(B_):
        a = rng.standard_normal(n_days) * 0.02
        b = rng.standard_normal(n_days) * 0.02
        r = pd.Series(a - b + carry, index=pd.date_range("2020-01-01", periods=n_days, freq="D"))
        m = monthly(r)
        sr = sharpe_m(m)
        pb = p_boot_m(m, sr, seed, B=200, block=3)
        pn = p_null_m(m, sr, seed + 1, B=200)
        hits += int(max(pb, pn) < 0.05)
    return hits / B_


def selftest_dep(seed):
    """AR(1) rho1=0.44 일별 계열이 월 집계에서 rho1 0.2 아래로 떨어지는가."""
    rng = np.random.default_rng(seed)
    n = 2496
    e = rng.standard_normal(n) * 0.01
    x = np.zeros(n)
    phi = 0.44
    for i in range(1, n):
        x[i] = phi * x[i - 1] + e[i]
    r = pd.Series(x, index=pd.date_range("2020-01-01", periods=n, freq="D"))
    return dict(daily_rho1=float(rho1(r)), monthly_rho1=float(rho1(monthly(r))))


def main():
    cb = build(coinbase())
    bn = build(binance_spot("btcusdt"))
    cb0 = build(coinbase(), fee_rt=0.0)
    cb3 = build(coinbase(), fee_rt=0.0045)

    r, m = cb.ret, monthly(cb.ret)
    out = {"experiment": "C006", "project": "coin", "seeds": SIDS,
           "windows": {"main": [START, END]},
           "env": {"os": platform.platform(), "python": platform.python_version(),
                   "pandas": pd.__version__, "numpy": np.__version__},
           "main_daily": summary_daily(r, "Coinbase 현물 롱 + Binance UM 숏 (주)"),
           "main_monthly": summary_monthly(m, "월 집계 (주 통계량)"),
           "comparator_binance_spot": {
               "daily": summary_daily(bn.ret, "Binance 현물 롱 + Binance UM 숏"),
               "monthly": summary_monthly(monthly(bn.ret), "월 집계")},
           "fees": {"zero": summary_monthly(monthly(cb0.ret), "비용 0"),
                    "three_x": summary_monthly(monthly(cb3.ret), "비용 3배")},
           "components": {},
           "basis": {"first": float(cb.basis.iloc[0]), "last": float(cb.basis.iloc[-1]),
                     "mean_bp": float(cb.basis.mean() * 1e4), "sd_bp": float(cb.basis.std() * 1e4),
                     "p99_abs_bp": float(cb.basis.abs().quantile(0.99) * 1e4)},
           "subperiods": {}, "yearly": {}}

    fund_only = pd.Series(cb.fund.values, cb.index)
    fund_only.iloc[0] -= FEE_RT / 2
    fund_only.iloc[-1] -= FEE_RT / 2
    basis_only = pd.Series((cb.spot.pct_change() - cb.perp.pct_change()).values, cb.index).dropna()
    basis_only.iloc[0] -= FEE_RT / 2
    basis_only.iloc[-1] -= FEE_RT / 2
    out["components"]["funding_only"] = summary_monthly(monthly(fund_only), "펀딩만")
    out["components"]["basis_only"] = summary_monthly(monthly(basis_only), "베이시스만")

    for lab, a, b in [("2020-2021", "2020-01-01", "2021-12-31"), ("2022", "2022-01-01", "2022-12-31"),
                      ("2023-2024", "2023-01-01", "2024-12-31"), ("2025-2026", "2025-01-01", END)]:
        sub = r.loc[a:b]
        out["subperiods"][lab] = dict(n=int(len(sub)), mean_bp=float(sub.mean() * 1e4),
                                      sd_bp=float(sub.std(ddof=1) * 1e4), sharpe_daily=float(sharpe_d(sub)),
                                      sharpe_monthly=float(sharpe_m(monthly(sub))) if len(monthly(sub)) > 2 else None,
                                      mdd=float(mdd(sub)))

    for y in range(2020, 2027):
        sub = cb.loc[f"{y}-01-01":f"{y}-12-31"]
        if len(sub) < 30:
            continue
        out["yearly"][str(y)] = dict(funding_pct=float(sub.fund.sum() * 100),
                                     ret_pct=float(sub.ret.sum() * 100),
                                     n=int(len(sub)))

    sr_m = out["main_monthly"]["sharpe"]
    pb = p_boot_m(m, sr_m, SIDS[0])
    pn = p_null_m(m, sr_m, SIDS[1])
    out["test"] = {"stat": "monthly annualized Sharpe", "obs": float(sr_m),
                   "p_boot": float(pb), "p_null": float(pn), "p_main": float(max(pb, pn)),
                   "B": B, "block_months": 3,
                   "p_daily_hac_l30_report_only": float(p_two_sided(out["main_daily"]["nw_t_l30"])),
                   "MDE": out["main_monthly"]["mde_hac"], "MDE_iid": out["main_monthly"]["mde"],
                   "MDE_basis": "HAC(Newey-West L=3) SE x 2.8, SR=0 기준",
                   "delta_star": 1.5,
                   "MDE_le_delta": bool(out["main_monthly"]["mde_hac"] <= 1.5)}

    out["selftest"] = {"false_positive_rate_82m": selftest_fp(SIDS[2]),
                       "power_carry_4bp": selftest_power(SIDS[3]),
                       "ar1_to_monthly": selftest_dep(SIDS[2])}

    print(json.dumps({k: out[k] for k in ["main_daily", "main_monthly", "test", "comparator_binance_spot",
                                          "components", "basis", "selftest"]}, indent=1, ensure_ascii=False))
    print("subperiods", json.dumps(out["subperiods"], ensure_ascii=False))
    print("yearly", json.dumps(out["yearly"], ensure_ascii=False))
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "result.json"), "w") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)
    print("wrote", os.path.join(OUT, "result.json"))


if __name__ == "__main__":
    main()
