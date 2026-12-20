#!/usr/bin/env python3
"""C164 달러지수(C143)·기간스프레드(C159) 합성 신호 BTC 노출 조절 책 vs B0 (사전등록 39b22022).

s_t = 0.5*(-z_dxy) + 0.5*z_term, e_t = clip(0.5 + 0.5*s_t, 0, 1.5), 적용은 다음 날 수익.
f = Calmar(책) - Calmar(B0). 창 두 신호 z 정의 첫날 ~ 2026-12-12.
"""
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")
CACHE = Path("/home/rakazo/coin-frontier-data/cache/raw")
SEED = 20261214
BLOCK = 20
NBOOT = 2000
ANN = 365.25
END = pd.Timestamp("2026-12-12")
DTHR, PTHR = 0.10, 0.05
COST = 5e-4
ZW = 252


def zprior(s: pd.Series) -> pd.Series:
    prev = s.shift(1)
    mu = prev.rolling(ZW, min_periods=ZW).mean()
    sd = prev.rolling(ZW, min_periods=ZW).std(ddof=0)
    return (s - mu) / sd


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
    dxy = pd.read_csv(SHARED / "dxy_yahoo_1d.csv", usecols=["date", "close"], parse_dates=["date"])
    dxy = dxy.rename(columns={"close": "dxy"}).dropna().drop_duplicates("date").sort_values("date")
    d = pd.merge_asof(btc, dxy, on="date", direction="backward", allow_exact_matches=False)
    term = pd.read_csv(SHARED / "t10y2y_fred.csv", parse_dates=["observation_date"])
    term = term.rename(columns={"observation_date": "date"}).dropna().sort_values("date")
    term["date"] = term["date"] + pd.Timedelta(days=1)  # 관측일 d+1 <= t
    d = pd.merge_asof(d, term, on="date", direction="backward")
    cash = pd.read_csv(CACHE / "cash_DTB3.csv", parse_dates=["observation_date"])
    cash = cash.rename(columns={"observation_date": "date"}).dropna().drop_duplicates("date").sort_values("date")
    d = pd.merge_asof(d, cash, on="date", direction="backward", allow_exact_matches=False)
    d = d.dropna(subset=["dxy", "T10Y2Y", "DTB3"]).reset_index(drop=True)
    d["z_dxy"] = zprior(d["dxy"])
    d["z_term"] = zprior(d["T10Y2Y"])
    d["r_btc"] = d["btc"].pct_change()
    d["r_cash"] = d["DTB3"] / 100.0 / 365.0  # 전일 고시 연율, 그날 하루치
    w = d.dropna(subset=["z_dxy", "z_term"]).copy()
    w = w[w["date"] <= END].reset_index(drop=True)
    s = 0.5 * (-w["z_dxy"]) + 0.5 * w["z_term"]
    base_e = np.clip(0.5 + 0.5 * s, 0.0, 1.5)

    def book(e_sig: pd.Series, cost: float):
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
        print(f"{label:10} {ca*100:6.2f}% {ma*100:7.2f}% Cal {ka:.4f} (B0 {cb*100:5.2f}% {mb*100:7.2f}% {kb:.4f}) "
              f"f {f:+.4f} p {p:.4f} MDE {2.8*sd:.4f} 반쪽 {h1:+.3f}/{h2:+.3f} 평균e {out['avg_e']:.3f} n {len(ra)}")
        return out

    main_c = cell(base_e, COST, "합성")
    sens = [cell(np.clip(0.5 + 0.5 * w["z_term"], 0, 1.5), COST, "기간만"),
            cell(np.clip(0.5 + 0.5 * (-w["z_dxy"]), 0, 1.5), COST, "DXY만"),
            cell(base_e, 10e-4, "비용10bp")]
    # 자기검정
    r1, b1, _ = book(pd.Series(1.0, index=w.index), 0.0)
    r2, b2, _ = book(pd.Series(0.5, index=w.index), 0.0)
    st = dict(e1_diff=float(np.max(np.abs(r1.to_numpy() - b1.to_numpy()))),
              e_half_cash=float(np.nanmax(np.abs(r2.to_numpy() - (0.5 * b2.to_numpy() + 0.5 * w.loc[b2.index, "r_cash"].to_numpy())))))
    print("selftest", st)
    if main_c["f"] >= DTHR and main_c["p"] < PTHR and all(h > 0 for h in main_c["half"]):
        verdict = "통과"
    elif main_c["f"] <= 0 or all(h <= 0 for h in main_c["half"]):
        verdict = "미달"
    else:
        verdict = "판별 불가"
    out = dict(id="C164", prereg="39b22022", verdict=verdict, main=main_c, sens=sens, selftest=st)
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=2))
    print("판정", verdict)


if __name__ == "__main__":
    main()
