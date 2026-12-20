#!/usr/bin/env python3
"""C165 20일 실현변동성 역수 노출 조절(변동성 타겟) BTC 책 vs B0 (사전등록 aabb6859).

σ_t = std(직전 20거래일 로그수익) * sqrt(365.25) * 100 (연율 %).
e_t = clip(40 / σ_t, 0, 1.5). 적용은 다음 날 수익. f = Calmar(책) - Calmar(B0).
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
VOLW = 20
TARGET = 40.0


def perf(x: np.ndarray):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    cagr = float(eq[-1] ** (1 / (len(x) / ANN)) - 1)
    return cagr, mdd, (cagr / abs(mdd) if mdd else np.nan)


def cal_of(x: np.ndarray):
    return perf(x)[2]


def boot(a: np.ndarray, b: np.ndarray):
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
    cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"])
    cash = cash.rename(columns={"observation_date": "date"}).dropna().drop_duplicates("date").sort_values("date")
    d = pd.merge_asof(btc, cash, on="date", direction="backward", allow_exact_matches=False)
    d["lr"] = np.log(d["btc"]).diff()
    d["sig"] = d["lr"].rolling(VOLW, min_periods=VOLW).std(ddof=0) * np.sqrt(ANN) * 100.0
    d["r_btc"] = d["btc"].pct_change()
    d["r_cash"] = d["DTB3"] / 100.0 / 365.0
    w = d.dropna(subset=["sig", "DTB3", "r_btc"]).copy()
    w = w[w["date"] <= END].reset_index(drop=True)

    def make_e(target, volw):
        if volw != VOLW:
            s = d["lr"].rolling(volw, min_periods=volw).std(ddof=0) * np.sqrt(ANN) * 100.0
            sig = s[d.index.isin(w.index)]
        else:
            sig = w["sig"]
        return np.clip(target / sig, 0.0, 1.5)

    def book(e_sig, cost):
        ex = e_sig.shift(1)
        turn = ex.diff().abs()
        r = ex * w["r_btc"] + (1 - ex) * w["r_cash"] - cost * turn
        m = r.notna() & ex.notna() & w["r_btc"].notna()
        return r[m], w.loc[m, "r_btc"], w.loc[m, "date"].reset_index(drop=True)

    def cell(e_sig, cost, label):
        r, b, dates = book(e_sig, cost)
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
                   end=str(dates.iloc[-1].date()), avg_e=float(e_sig.shift(1)[r.index].mean()))
        print(f"{label:10} {ca*100:7.2f}% {ma*100:8.2f}% Cal {ka:.4f} (B0 {cb*100:6.2f}% {mb*100:7.2f}% {kb:.4f}) "
              f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} 평균e {out['avg_e']:.3f} n {len(ra)}")
        return out

    e_main = np.clip(TARGET / w["sig"], 0.0, 1.5)
    e_sig_series = pd.Series(e_main, index=w.index)
    main_c = cell(e_sig_series, COST, "변동성타겟")
    sens = [cell(pd.Series(np.clip(30.0 / w["sig"], 0.0, 1.5), index=w.index), COST, "목표30"),
            cell(pd.Series(make_e(TARGET, 60), index=pd.Index(w.index)), COST, "창60일"),
            cell(e_sig_series, 10e-4, "비용10bp")]
    r1, b1, _ = book(pd.Series(1.0, index=w.index), 0.0)
    st = dict(e1_diff=float(np.max(np.abs(r1.to_numpy() - b1.to_numpy()))))
    print("selftest", st)
    if main_c["f"] >= DTHR and main_c["p"] < PTHR and all(h > 0 for h in main_c["half"]):
        verdict = "통과"
    elif main_c["f"] <= 0 or all(h <= 0 for h in main_c["half"]):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out = dict(id="C165", prereg="aabb6859", verdict=verdict, main=main_c, sens=sens, selftest=st)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print("판정", verdict)


if __name__ == "__main__":
    main()
