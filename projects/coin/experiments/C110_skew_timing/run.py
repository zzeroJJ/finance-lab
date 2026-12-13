#!/usr/bin/env python3
"""C110 BTC 30일 실현 왜도 타이밍 (지도 4번).

사전등록 projects/coin/prereg.md §C110 (커밋 a07d165).
f = 최근 30개 일별 로그수익 표본 왜도, z = expanding(252) 표준화, shift 1.
m = clip(1 - 0.50*z, 0.50, 1.50). 책 r_t = m_{t-1}*rBTC_t + (m_{t-1}-1)+ * 조달비용/365.
대조 = 같은 규칙, 배율 상수 c = mean(m). 판정 = ΔCalmar (문턱 사전등록 그대로).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / "data" / "raw"
R0131 = Path("/home/rakazo/coin-frontier-data/cache/computed/r0131_daily.csv")

LAM = 0.50
W = 30
START, END = "2018-06-01", "2026-12-12"
SEED = 20261213
NSHIFT = 200
HAC_L = 30
MINZ = 252


def load_btc():
    d = pd.read_csv(RAW / "btcusdt_binance_1d.csv", parse_dates=["date"], index_col="date")
    closes = d.close.astype(float).sort_index()
    return closes


def load_carry_cost(idx):
    """조달비용 연율 = max(DTB3 + 0.50%, 7일 펀딩 연율)."""
    dt = pd.read_csv(RAW / "dtb3_fred.csv", parse_dates=["observation_date"], index_col="observation_date")
    dtb = dt.DTB3.astype(float) / 100.0
    dtb = dtb.reindex(dtb.index.union(idx)).ffill().reindex(idx)
    f = pd.read_csv(RAW / "btcusdt_funding.csv")
    fr = pd.Series(f.rate.astype(float).values,
                   pd.to_datetime(f.dt).dt.floor("D")).groupby(level=0).sum().sort_index()
    fund7 = 365.0 * fr.rolling(7, min_periods=1).mean().reindex(idx)
    fund7 = fund7.fillna(0.0)
    return pd.concat([dtb + 0.005, fund7], axis=1).max(axis=1)


def signal(ret, window):
    f = ret.rolling(window).skew()
    mu = f.expanding(MINZ).mean().shift(1)
    sd = f.expanding(MINZ).std().shift(1)
    return f, (f - mu) / sd


def book_ret(ret, m, carry):
    """m 은 결정일 t 의 배율. t+1 수익에 건다."""
    m_l = m.shift(1)
    lev = (m_l - 1.0).clip(lower=0.0)
    return m_l * ret + lev * carry / 365.0, m_l


def metrics(r, start, end):
    r = r.dropna()
    nav = (1.0 + r).cumprod()
    yrs = (r.index[-1] - r.index[0]).days / 365.25
    cagr = nav.iloc[-1] ** (1.0 / yrs) - 1.0
    mdd = (nav / nav.cummax() - 1.0).min()
    return dict(cagr=float(cagr), mdd=float(mdd), calmar=float(cagr / abs(mdd)),
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()))


def newywest_t(y, x, L=HAC_L):
    X = np.column_stack([np.ones(len(x)), x])
    XtX_inv = np.linalg.inv(X.T @ X)
    b = XtX_inv @ X.T @ y
    e = y - X @ b
    Xe = X * e[:, None]
    S = Xe.T @ Xe
    n = len(y)
    for l in range(1, L + 1):
        g = Xe[l:].T @ Xe[:-l]
        S += (1.0 - l / (L + 1.0)) * (g + g.T)
    V = XtX_inv @ S @ XtX_inv
    se = np.sqrt(np.diag(V))
    return float(b[1]), float(se[1]), float(b[1] / se[1])


def run(sym_ret, carry, window=W, lam=LAM, verbose=False):
    f, z = signal(sym_ret, window)
    df = pd.DataFrame({"ret": sym_ret, "f": f, "z": z, "carry": carry})
    df = df.loc[START:END].dropna(subset=["z", "ret", "carry"])
    m = (1.0 - lam * df.z).clip(0.50, 1.50)
    rb, _ = book_ret(df.ret, m, df.carry)
    c = float(m.mean())
    mc = pd.Series(c, index=df.index)
    rc, _ = book_ret(df.ret, mc, df.carry)
    out = {"main": metrics(rb, df.index[0], df.index[-1]),
           "ctrl": metrics(rc, df.index[0], df.index[-1]),
           "mean_mult": c,
           "share_m_up": float((m > 1.0).mean()), "share_m_dn": float((m < 1.0).mean()),
           "mean_carry": float(df.carry.mean()), "carry_obs_fund": int((df.carry > 0.005).sum())}
    dcal = out["main"]["calmar"] - out["ctrl"]["calmar"]
    out["dcalmar"] = float(dcal)
    out["dcagr"] = out["main"]["cagr"] - out["ctrl"]["cagr"]
    out["dmdd"] = out["main"]["mdd"] - out["ctrl"]["mdd"]

    # 반쪽 (관측 수 절반)
    half = len(df) // 2
    h1, h2 = df.index[:half], df.index[half:]
    for nm, idx in (("h1", h1), ("h2", h2)):
        a = metrics(rb.reindex(idx), None, None)
        b = metrics(rc.reindex(idx), None, None)
        out[nm] = dict(start=str(idx[0].date()), end=str(idx[-1].date()),
                       dcalmar=float(a["calmar"] - b["calmar"]),
                       dcagr=float(a["cagr"] - b["cagr"]),
                       main=a, ctrl=b)

    # 순열 귀무: z 원형 이동
    zv = df.z.values
    ks = []
    for k in range(1, NSHIFT + 1):
        zk = pd.Series(np.roll(zv, k), index=df.index)
        mk = (1.0 - lam * zk).clip(0.50, 1.50)
        rk, _ = book_ret(df.ret, mk, df.carry)
        ck = pd.Series(float(mk.mean()), index=df.index)
        rck, _ = book_ret(df.ret, ck, df.carry)
        ks.append(metrics(rk, None, None)["calmar"] - metrics(rck, None, None)["calmar"])
    ks = np.array(ks, float)
    out["perm"] = dict(mean=float(ks.mean()), sd=float(ks.std(ddof=1)),
                       mde=float(2.8 * ks.std(ddof=1)),
                       p=float(((ks >= dcal).sum() + 1) / (NSHIFT + 1)),
                       q05=float(np.quantile(ks, .05)), q95=float(np.quantile(ks, .95)),
                       n=NSHIFT, seed=SEED, lam=lam, window=window)

    # 보조: 기울기 (t+1 수익 ~ z_t)
    y = df.ret.shift(-1).values
    ok = ~np.isnan(y)
    b, se, t = newywest_t(y[ok], zv[ok])
    out["slope_bp"] = float(b * 1e4)
    out["slope_se_bp"] = float(se * 1e4)
    out["slope_t_hac"] = t
    out["slope_mde_bp"] = float(2.8 * se * 1e4)

    # 지속성 진단
    x = rb.dropna().values
    rho1 = float(np.corrcoef(x[:-1], x[1:])[0, 1])
    out["rho1"] = rho1
    se_iid = x.std(ddof=1) / np.sqrt(len(x))
    xc = x - x.mean()
    S = float(xc @ xc)
    for l in range(1, HAC_L + 1):
        S += 2 * (1 - l / (HAC_L + 1.0)) * float(xc[l:] @ xc[:-l])
    se_hac = np.sqrt(S) / len(x)
    out["se_ratio"] = float(se_hac / se_iid)

    if verbose:
        out["_rb"] = rb
    return out, rb, rc, df


def main():
    closes = load_btc()
    ret = closes.pct_change()
    carry = load_carry_cost(closes.index)

    res, rb, rc, df = run(ret, carry, verbose=True)
    res.pop("_rb", None)

    # 민감도 (Holm 밖)
    sens = {}
    for lam in (0.25, 0.75):
        s, _, _, _ = run(ret, carry, lam=lam)
        sens[f"lam{lam}"] = dict(dcalmar=s["dcalmar"], dcagr=s["dcagr"], dmdd=s["dmdd"],
                                 p=s["perm"]["p"], mde=s["perm"]["mde"])
    for w in (20, 60):
        s, _, _, _ = run(ret, carry, window=w)
        sens[f"win{w}"] = dict(dcalmar=s["dcalmar"], dcagr=s["dcagr"], dmdd=s["dmdd"],
                               p=s["perm"]["p"], mde=s["perm"]["mde"])

    # R0131 판 (Holm 밖): 코어 일별 수익에 같은 배율
    if R0131.exists():
        d = pd.read_csv(R0131)
        col = [c for c in d.columns if c.lower() in ("ret", "r0131", "ret_net")]
        d["date"] = pd.to_datetime(d.iloc[:, 0])
        r31 = d.set_index("date")[col[0] if col else d.columns[1]].astype(float)
        _, z31 = signal(ret, W)          # 신호는 BTC 에서 그대로
        m31 = (1.0 - LAM * z31).clip(0.50, 1.50)
        allidx = r31.index.union(m31.index).union(carry.index)
        df31 = pd.DataFrame({"ret": r31.reindex(allidx), "m": m31.reindex(allidx),
                             "carry": carry.reindex(allidx)}).ffill()
        df31 = df31.loc[START:END].dropna()
        a = metrics(df31.m.shift(1) * df31.ret, None, None)
        cc = float(df31.m.mean())
        b = metrics(cc * df31.ret, None, None)
        sens["r0131"] = dict(dcalmar=float(a["calmar"] - b["calmar"]),
                             dcagr=float(a["cagr"] - b["cagr"]),
                             dmdd=float(a["mdd"] - b["mdd"]),
                             main=a, ctrl=b)

    # 자기검정
    st = {}
    zero, zb, _, _ = run(ret, carry, lam=0.0)
    common = zb.dropna().index.intersection(df.ret.dropna().index)
    st["lam0_maxdiff_vs_btc"] = float((zb.reindex(common) - df.ret.reindex(common)).abs().max())
    st["ret_empty_days"] = int(ret.loc[START:END].isna().sum())
    st["carry_empty_days"] = int(carry.loc[START:END].isna().sum())
    again, _, _, _ = run(ret, carry)
    st["rerun_identical"] = bool(json.dumps(again, sort_keys=True, default=float) ==
                                 json.dumps(res, sort_keys=True, default=float))
    st["n_days"] = int(res["main"]["n"])

    # 사후 진단 (등급 밖): z 분위별 다음 날 수익·|수익|
    nxt = df.ret.shift(-1)
    q = pd.qcut(df.z, 5, labels=False)
    diag = {}
    for k in range(5):
        sel = q == k
        diag[f"q{k}"] = dict(z_lo=float(df.z[sel].min()), z_hi=float(df.z[sel].max()),
                             next_mean_bp=float(nxt[sel].mean() * 1e4),
                             next_abs_bp=float(nxt[sel].abs().mean() * 1e4),
                             n=int(sel.sum()))
    diag["corr_z_nextret"] = float(df.z.corr(nxt))
    diag["corr_z_nextabs"] = float(df.z.corr(nxt.abs()))

    out = dict(prereg="a07d165", diag_posthoc=diag, window=[START, END], lam=LAM, window_skew=W,
               res=res, sens=sens, selftest=st,
               btc_bh=metrics(df.ret, None, None))
    (HERE / "result.json").write_text(json.dumps(out, indent=1, ensure_ascii=False, default=float))
    pd.DataFrame({"ret": df.ret, "f": df.f, "z": df.z, "m": (1 - LAM * df.z).clip(.5, 1.5),
                  "carry": df.carry}).to_csv(HERE / "series.csv", float_format="%.8f")
    print(json.dumps({k: v for k, v in out.items() if k != "res"}, indent=1,
                     ensure_ascii=False, default=float))
    print(json.dumps(res, indent=1, ensure_ascii=False, default=float))


if __name__ == "__main__":
    main()
