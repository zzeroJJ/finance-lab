#!/usr/bin/env python3
"""C166 DVOL-실현변동 프리미엄(VRP) z 로 BTC 노출 조절 책 vs B0 (사전등록 e5dca7cf).

s_t = DVOL_t - sigma_t (sigma=직전 20거래일 로그수익 SD * sqrt(365.25) * 100).
z_t = (s - 직전 252관측 평균)/SD(ddof0). e_t = clip(0.5 - 0.5*z, 0, 1.5), 적용 shift(1).
f = Calmar(책) - Calmar(B0). 측정, 등급 없음.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
CACHE = Path("/home/rakazo/coin-frontier-data/cache/raw")
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
END = pd.Timestamp("2026-12-12")
DTHR, PTHR = 0.10, 0.05
COST = 5e-4
ZW = 252
VOLW = 20
SLOPE = 0.5


def perf(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    cagr = float(eq[-1] ** (1 / (len(x) / ANN)) - 1)
    return cagr, mdd, (cagr / abs(mdd) if mdd else np.nan)


def cal_of(x):
    return perf(x)[2]


def boot(a, b):
    rng = np.random.default_rng(SEED)
    n = len(a); nb = int(np.ceil(n / BLOCK))
    d = np.empty(NBOOT)
    for i in range(NBOOT):
        st = rng.integers(0, n, nb)
        ix = np.concatenate([(s + np.arange(BLOCK)) % n for s in st])[:n]
        d[i] = cal_of(a[ix]) - cal_of(b[ix])
    return float((d <= 0).mean()), float(d.std(ddof=1))


def main():
    btc = pd.read_csv(CACHE / "btc_usd_ext_1d.csv", parse_dates=["date"]).sort_values("date")
    btc = btc[["date", "close"]].rename(columns={"close": "btc"}).reset_index(drop=True)
    dvol = pd.read_csv(CACHE / "btc_dvol_daily.csv", parse_dates=["date"])
    dvol = dvol[["date", "close"]].rename(columns={"close": "dvol"}).dropna().drop_duplicates("date").sort_values("date")
    cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"]).rename(columns={"observation_date": "date"})
    cash = cash.dropna().drop_duplicates("date").sort_values("date")
    d = pd.merge_asof(btc, cash, on="date", direction="backward", allow_exact_matches=False)
    d = pd.merge_asof(d, dvol, on="date", direction="backward", allow_exact_matches=True)
    d["lr"] = np.log(d["btc"]).diff()
    d["sigma"] = d["lr"].rolling(VOLW, min_periods=VOLW).std(ddof=0) * np.sqrt(ANN) * 100.0
    d["s"] = d["dvol"] - d["sigma"]
    d["r_btc"] = d["btc"].pct_change()
    d["r_cash"] = d["DTB3"] / 100.0 / 365.0

    def zof(s, zw):
        prev = s.shift(1)
        mu = prev.rolling(zw, min_periods=zw).mean()
        sd = prev.rolling(zw, min_periods=zw).std(ddof=0)
        return (s - mu) / sd

    d["z"] = zof(d["s"], ZW)
    w = d.dropna(subset=["z", "dvol", "r_btc", "r_cash"]).copy()
    w = w[w["date"] <= END].reset_index(drop=True)

    def book(e_sig, cost):
        ex = e_sig.shift(1)
        turn = ex.diff().abs()
        r = ex * w["r_btc"] + (1 - ex) * w["r_cash"] - cost * turn
        m = r.notna() & ex.notna()
        return r[m], w.loc[m, "r_btc"], w.loc[m, "date"].reset_index(drop=True), ex[m]

    def cell(e_sig, cost, label):
        r, b, dates, ex = book(e_sig, cost)
        ra, ba = r.to_numpy(), b.to_numpy()
        ca, ma, ka = perf(ra); cb, mb, kb = perf(ba)
        f = ka - kb
        p, sd = boot(ra, ba)
        half = len(ra) // 2
        h1 = cal_of(ra[:half]) - cal_of(ba[:half])
        h2 = cal_of(ra[half:]) - cal_of(ba[half:])
        out = dict(label=label, cagr=ca * 100, mdd=ma * 100, calmar=ka, b0_cagr=cb * 100,
                   b0_mdd=mb * 100, b0_calmar=kb, f=f, p=p, mde=2.8 * sd,
                   half=[h1, h2], n=len(ra), start=str(dates.iloc[0].date()),
                   end=str(dates.iloc[-1].date()), avg_e=float(ex.mean()))
        print(f"{label:8} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) "
              f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} 평균e {out['avg_e']:.3f} n {len(ra)}")
        return out

    e_main = pd.Series(np.clip(0.5 - SLOPE * w["z"], 0.0, 1.5), index=w.index)
    main_c = cell(e_main, COST, "VRP노출")
    z126 = pd.Series(zof(d["s"], 126).to_numpy(), index=d["date"]).reindex(w["date"]).to_numpy()
    e126 = pd.Series(np.clip(0.5 - SLOPE * z126, 0.0, 1.5), index=w.index)
    e_slope = pd.Series(np.clip(0.5 - 1.0 * w["z"], 0.0, 1.5), index=w.index)
    sens = [cell(e126, COST, "z창126"), cell(e_slope, COST, "기울기1.0"), cell(e_main, 10e-4, "비용10bp")]
    r1, b1, _, _ = book(pd.Series(1.0, index=w.index), 0.0)
    st = dict(e1_diff=float(np.max(np.abs(r1.to_numpy() - b1.to_numpy()))))
    print("selftest", st)
    if main_c["f"] >= DTHR and main_c["p"] < PTHR and all(h > 0 for h in main_c["half"]) and main_c["mde"] <= 1.00:
        verdict = "통과"
    elif main_c["f"] <= 0 or all(h <= 0 for h in main_c["half"]):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out = dict(id="C166", prereg="e5dca7cf", verdict=verdict, main=main_c, sens=sens, selftest=st)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print("판정", verdict)


if __name__ == "__main__":
    main()
