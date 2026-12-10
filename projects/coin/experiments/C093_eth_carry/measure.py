#!/usr/bin/env python3
"""C093 — 이더리움 무기한 펀딩 캐리를 캐리 슬리브에 50/50 으로 넣으면 Calmar 가 오르는가.

사전등록 projects/coin/prereg.md §C093 (커밋 fde2aa7). 등급 없음, 시행 수 불변(492).
주 판정 c=0.5: ΔCalmar ≥ 0.15, p < .10, 반쪽 둘 다 > 0, ΔCAGR ≥ 0 이고 ΔMDD ≥ 0.
MDE = 2.8 × 부트스트랩 ΔCalmar SD, 0.30 초과면 판별 불가.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
RAW = ROOT / "data" / "raw"
ENG = Path("/home/rakazo/tmp/cf_v8/coin-frontier")

CS = [0.0, 0.5, 1.0]
PRIMARY = 0.5
FEE_RT = 0.0015
LO, HI = "2020-04-24", "2026-10-31"
SEED, BLOCK, NBOOT = 20261202, 20, 5000
ANN = 365.25
DTHR, PTHR, MTHR = 0.15, 0.10, 0.30


def um_klines(sym):
    d = pd.read_csv(RAW / "um" / "kl" / f"{sym}.csv", header=None)
    idx = pd.to_datetime(d[0].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def um_funding(sym):
    d = pd.read_csv(RAW / "um" / "fr" / f"{sym}.csv", header=None)
    t = pd.to_numeric(d[0], errors="coerce")
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def cx_series(name, col):
    d = pd.read_csv(RAW / "cross_exchange" / name)
    idx = pd.to_datetime(d["ts"].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[col].astype(float).values, idx).sort_index()


def extend(old, new, label):
    com = old.index.intersection(new.index)
    diff = float((old.reindex(com) - new.reindex(com)).abs().max()) if len(com) else float("nan")
    print(f"[자료] {label} 겹침 {len(com)}일 최대차 {diff:.3e}")
    tail = new[new.index > old.index[-1]]
    return pd.concat([old, tail]).sort_index()


def carry_series(spot_series, perp_series, funding_series, lo, hi, fee_rt=FEE_RT):
    df = pd.DataFrame({"spot": spot_series, "perp": perp_series}).dropna().loc[lo:hi]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df["fund"] = funding_series.reindex(df.index).fillna(0.0)
    df["carry"] = rs - rp + df.fund
    df["fee"] = 0.0
    df.iloc[0, df.columns.get_loc("fee")] = fee_rt
    df.iloc[-1, df.columns.get_loc("fee")] = fee_rt
    return (df.carry - df.fee).dropna()


def perf(r):
    r = pd.Series(r).dropna().astype(float)
    eq = (1 + r).cumprod()
    dd = eq / eq.cummax() - 1
    mdd = float(dd.min())
    years = (r.index[-1] - r.index[0]).days / ANN
    cagr = float(eq.iloc[-1] ** (1 / years) - 1)
    return dict(cagr=cagr, mdd=mdd, calmar=cagr / abs(mdd) if mdd else np.nan,
                n=int(len(r)), start=str(r.index[0].date()), end=str(r.index[-1].date()),
                vol=float(r.std(ddof=1) * np.sqrt(ANN)))


def _calmar(x):
    eq = np.cumprod(1 + x)
    mdd = float((eq / np.maximum.accumulate(eq) - 1).min())
    years = len(x) / ANN
    cagr = float(eq[-1] ** (1 / years) - 1)
    return cagr / abs(mdd) if mdd else np.nan


def boot_p(a, b, seed=SEED, block=BLOCK, nboot=NBOOT):
    rng = np.random.default_rng(seed)
    n = len(a)
    nb = int(np.ceil(n / block))
    d = np.empty(nboot)
    for i in range(nboot):
        st = rng.integers(0, n, nb)
        idx = np.concatenate([(s + np.arange(block)) % n for s in st])[:n]
        d[i] = _calmar(a[idx]) - _calmar(b[idx])
    return float((d <= 0).mean()), float(d.mean()), float(d.std(ddof=1))


def main():
    # --- R0131
    r13 = pd.read_csv(ENG / "cache" / "computed" / "r0131_daily.csv", parse_dates=["date"],
                      index_col="date").iloc[:, 0].astype(float).dropna()

    # --- BTC 캐리 (C005 공식, cross_exchange 로 연장)
    spot_b = pd.read_csv(RAW / "btcusdt_binance_1d.csv", parse_dates=["date"], index_col="date").close.astype(float)
    perp_b = extend(um_klines("BTCUSDT"), cx_series("binance_um_kl_1d.csv", "close"), "BTC UM 일봉")
    fund_b = extend(um_funding("BTCUSDT"), cx_series("binance_um_funding.csv", "rate").groupby(level=0).sum(), "BTC UM 펀딩")
    btc = carry_series(spot_b, perp_b, fund_b, "2020-01-01", "2026-12-09")
    p5 = perf(btc.loc["2020-01-01":"2026-10-31"])
    print(f"C005 재계산 2020-01-01~2026-10-31  {p5['cagr']*100:.2f}% {p5['mdd']*100:.2f}%  (공표 12.17% / -2.33%)")

    # --- ETH 캐리 (같은 공식, 원자료는 2020-01-01~2026-10-31)
    spot_e = pd.read_csv(RAW / "ethusdt_binance_1d.csv", parse_dates=["date"], index_col="date").close.astype(float)
    perp_e = um_klines("ETHUSDT")
    fund_e = um_funding("ETHUSDT")
    print(f"[자료] ETH UM 일봉 {perp_e.index[0].date()}~{perp_e.index[-1].date()} {len(perp_e)}행, "
          f"펀딩 {fund_e.index[0].date()}~{fund_e.index[-1].date()} {len(fund_e)}일, 현물 {spot_e.index[-1].date()}")
    eth = carry_series(spot_e, perp_e, fund_e, "2020-01-01", "2026-10-31")

    idx = r13.index.intersection(btc.index).intersection(eth.index)
    idx = idx[(idx >= LO) & (idx <= HI)]
    a, b, e = r13.reindex(idx), btc.reindex(idx), eth.reindex(idx)
    print(f"창 {idx[0].date()} ~ {idx[-1].date()}  n {len(idx)}")

    legs = {"R0131": perf(a), "BTCcarry": perf(b), "ETHcarry": perf(e)}
    for k, v in legs.items():
        print(f"{k:9s} {v['cagr']*100:6.2f}% {v['mdd']*100:7.2f}% {v['calmar']:8.4f} vol {v['vol']*100:5.2f}% "
              f"n {v['n']}")
    corr = pd.DataFrame({"r0131": a, "btc_carry": b, "eth_carry": e}).corr()
    print(corr.round(3).to_string())

    def book(c):
        return 0.5 * a + 0.5 * ((1 - c) * b + c * e)

    base = book(0.0)
    base_perf = perf(base)
    print(f"[기준 c=0] {base_perf['cagr']*100:.2f}% {base_perf['mdd']*100:.2f}% {base_perf['calmar']:.4f}")

    half = idx[len(idx) // 2]
    base_half = (perf(base[:half])["calmar"], perf(base[half:])["calmar"])
    cells = []
    for c in CS:
        r = book(c)
        pr = perf(r)
        dcal = pr["calmar"] - base_perf["calmar"]
        if c > 0:
            p, dmean, dsd = boot_p(r.to_numpy(), base.to_numpy())
            mde = 2.8 * dsd
        else:
            p, dmean, dsd, mde = np.nan, 0.0, np.nan, np.nan
        h1, h2 = perf(r[:half]), perf(r[half:])
        d1, d2 = h1["calmar"] - base_half[0], h2["calmar"] - base_half[1]
        ok = dict(a=bool(dcal >= DTHR) if c > 0 else False,
                  b=bool(p < PTHR) if c > 0 else False,
                  c_=bool(d1 * d2 > 0) if c > 0 else False,
                  d=bool(pr["cagr"] >= base_perf["cagr"] and pr["mdd"] >= base_perf["mdd"]) if c > 0 else False)
        cells.append(dict(c=c, **pr, dcalmar=dcal, p=p, dmean=dmean, boot_sd=dsd, mde=mde,
                          half=[d1, d2], d_cagr=pr["cagr"] - base_perf["cagr"],
                          d_mdd=pr["mdd"] - base_perf["mdd"], checks=ok,
                          pass_all=bool(all(ok.values())), distinguishable=bool(mde <= MTHR) if c > 0 else False))
        print(f"c={c:<4} {pr['cagr']*100:6.2f}% {pr['mdd']*100:7.2f}% {pr['calmar']:8.4f} "
              f"dCal {dcal:+.4f} p {p:.4f} MDE {mde:.4f} halves {d1:+.3f}/{d2:+.3f} "
              f"dCAGR {pr['cagr']-base_perf['cagr']:+.4f} dMDD {pr['mdd']-base_perf['mdd']:+.4f} {ok}")

    prim = [x for x in cells if x["c"] == PRIMARY][0]
    verdict = "통과" if prim["pass_all"] else ("판별 불가" if not prim["distinguishable"] else "미달")
    print(f"\n주 판정 c={PRIMARY}: {prim['checks']} MDE {prim['mde']:.4f} → {verdict}")

    # 민감도: ETH 캐리 비중 c=0.25·0.75 (판정 밖)
    sens = {}
    for c in (0.25, 0.75):
        r = book(c)
        pr = perf(r)
        p, _, dsd = boot_p(r.to_numpy(), base.to_numpy())
        sens[c] = dict(**pr, dcalmar=pr["calmar"] - base_perf["calmar"], p=p, mde=2.8 * dsd)
        print(f"[민감도] c={c} {pr['cagr']*100:6.2f}% {pr['mdd']*100:7.2f}% {pr['calmar']:.4f} "
              f"dCal {pr['calmar']-base_perf['calmar']:+.4f} p {p:.4f}")

    bk = pd.DataFrame({"date": idx, "ret": book(PRIMARY).to_numpy(),
                       "r0131": a.to_numpy(), "btc_carry": b.to_numpy(), "eth_carry": e.to_numpy()})
    bk.to_csv(HERE / "book_daily.csv", index=False)

    res = dict(experiment="C093", window=[str(idx[0].date()), str(idx[-1].date())], n=int(len(idx)),
               half_boundary=str(half.date()), legs=legs, baseline=base_perf,
               corr=corr.round(6).to_dict(), cells=cells, sensitivity=sens, primary=PRIMARY,
               verdict=verdict, c005_rebuild=dict(window="2020-01-01~2026-10-31", **p5),
               thresholds=dict(dcal=DTHR, p=PTHR, mde=MTHR), seed=SEED, block=BLOCK, nboot=NBOOT,
               eth_source=dict(perp=[str(perp_e.index[0].date()), str(perp_e.index[-1].date()), int(len(perp_e))],
                               funding=[str(fund_e.index[0].date()), str(fund_e.index[-1].date()), int(len(fund_e))]))
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=float))
    print("saved")


if __name__ == "__main__":
    main()
