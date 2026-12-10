#!/usr/bin/env python3
"""C092 — 세 갈래 혼합(R0131 + C020 분기물 베이시스 + C005 델타중립 펀딩 캐리).

사전등록 projects/coin/prereg.md §C092 (커밋 736390b). 등급 없음, 시행 수 불변.
주 판정: c=0.2 에서 ΔCalmar ≥ 0.15, p < .10, 반쪽 둘 다 > 0, ΔCAGR ≥ 0 이고 ΔMDD ≥ 0.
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
C091 = ROOT / "projects" / "coin" / "experiments" / "C091_mix_basis_ext"

CS = [0.0, 0.1, 0.2, 0.3]
PRIMARY = 0.2
FEE_RT = 0.0015
LO, HI = "2020-01-01", "2026-12-09"
SEED, BLOCK, NBOOT = 20261202, 20, 5000
ANN = 365.25
DTHR, PTHR = 0.15, 0.10


def um_klines(sym):
    d = pd.read_csv(RAW / "um" / "kl" / f"{sym}.csv", header=None)
    idx = pd.to_datetime(d[0].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[4].astype(float).values, idx).sort_index()


def cx_series(name, col):
    d = pd.read_csv(RAW / "cross_exchange" / name)
    idx = pd.to_datetime(d["ts"].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d[col].astype(float).values, idx).sort_index()


def extend(old, new, label):
    """old 끝 뒤만 new 로 잇는다. 겹치는 구간 차이를 인쇄한다."""
    com = old.index.intersection(new.index)
    diff = float((old.reindex(com) - new.reindex(com)).abs().max()) if len(com) else float("nan")
    print(f"[자료] {label} 겹침 {len(com)}일 최대차 {diff:.3e}")
    tail = new[new.index > old.index[-1]]
    return pd.concat([old, tail]).sort_index()


def um_funding(sym):
    d = pd.read_csv(RAW / "um" / "fr" / f"{sym}.csv", header=None)
    t = pd.to_numeric(d[0], errors="coerce")
    d = d[t.notna()]
    idx = pd.to_datetime(t[t.notna()].astype("int64"), unit="ms").dt.floor("D")
    return pd.Series(d.iloc[:, -1].astype(float).values, idx).groupby(level=0).sum().sort_index()


def carry_series(spot_series, perp="BTCUSDT", fee_rt=FEE_RT, lo=LO, hi=HI):
    p = extend(um_klines(perp), cx_series("binance_um_kl_1d.csv", "close"), "UM 무기한 일봉")
    f = extend(um_funding(perp), cx_series("binance_um_funding.csv", "rate").groupby(level=0).sum(), "UM 펀딩")
    df = pd.DataFrame({"spot": spot_series, "perp": p}).dropna().loc[lo:hi]
    rs, rp = df.spot.pct_change(), df.perp.pct_change()
    df["fund"] = f.reindex(df.index).fillna(0.0)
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
    # --- 계열 1: R0131
    r13 = pd.read_csv(ENG / "cache" / "computed" / "r0131_daily.csv", parse_dates=["date"],
                      index_col="date").iloc[:, 0].astype(float).dropna()

    # --- 계열 2: C020 (C091 연장 판)
    c020 = pd.read_csv(C091 / "book_daily.csv", parse_dates=["date"]).set_index("date").iloc[:, 0].astype(float).dropna()

    # --- 계열 3: C005 캐리 (재계산)
    spot = pd.read_csv(RAW / "btcusdt_binance_1d.csv", parse_dates=["date"], index_col="date").close.astype(float)
    carry = carry_series(spot)
    # C005 공표 창 재현 확인
    c005 = carry.loc["2020-01-01":"2026-10-31"]
    p5 = perf(c005)
    print(f"C005 재계산 2020-01-01~2026-10-31  {p5['cagr']*100:.2f}% {p5['mdd']*100:.2f}%  (공표 12.17% / -2.33%)")

    idx = r13.index.intersection(c020.index).intersection(carry.index)
    idx = idx[(idx >= "2020-04-24") & (idx <= HI)]
    a, b, c3 = r13.reindex(idx), c020.reindex(idx), carry.reindex(idx)
    print(f"창 {idx[0].date()} ~ {idx[-1].date()}  n {len(idx)}")

    base = 0.5 * a + 0.5 * b          # c = 0 (두 갈래, C091 통과 칸)
    out = {k: perf(s) for k, s in (("R0131", a), ("C020", b), ("C005", c3), ("mix2", base))}
    for k, v in out.items():
        print(f"{k:6s} {v['cagr']*100:6.2f}% {v['mdd']*100:7.2f}% {v['calmar']:7.4f} vol {v['vol']*100:5.2f}%")

    corr = pd.DataFrame({"r0131": a, "c020": b, "c005": c3}).corr()
    print(corr.round(3).to_string())

    half = idx[len(idx) // 2]
    cells = []
    base_half = (perf(base[:half])["calmar"], perf(base[half:])["calmar"])
    for c in CS:
        r = 0.5 * a + (0.5 - c) * b + c * c3
        pr = perf(r)
        dcal = pr["calmar"] - out["mix2"]["calmar"]
        if c > 0:
            p, dmean, dsd = boot_p(r.to_numpy(), base.to_numpy())
        else:
            p, dmean, dsd = np.nan, 0.0, np.nan
        h1, h2 = perf(r[:half]), perf(r[half:])
        d1, d2 = h1["calmar"] - base_half[0], h2["calmar"] - base_half[1]
        ok = dict(a=bool(dcal >= DTHR) if c > 0 else False,
                  b=bool(p < PTHR) if c > 0 else False,
                  c_=bool(d1 * d2 > 0) if c > 0 else False,
                  d=bool(pr["cagr"] >= out["mix2"]["cagr"] and pr["mdd"] >= out["mix2"]["mdd"]) if c > 0 else False)
        cells.append(dict(c=c, **pr, dcalmar=dcal, p=p, dmean=dmean, boot_sd=dsd,
                          half=[d1, d2], d_cagr=pr["cagr"] - out["mix2"]["cagr"],
                          d_mdd=pr["mdd"] - out["mix2"]["mdd"], checks=ok,
                          pass_all=all(ok.values())))
        print(f"c={c:<4} {pr['cagr']*100:6.2f}% {pr['mdd']*100:7.2f}% {pr['calmar']:7.4f} "
              f"dCal {dcal:+.4f} p {p:.4f} halves {d1:+.3f}/{d2:+.3f} "
              f"dCAGR {pr['cagr']-out['mix2']['cagr']:+.4f} dMDD {pr['mdd']-out['mix2']['mdd']:+.4f} {ok}")

    prim = [x for x in cells if x["c"] == PRIMARY][0]
    print(f"\n주 판정 c={PRIMARY}: {prim['checks']} → {'통과' if prim['pass_all'] else '미달'}")

    # 참고: 월말 복원(C026 규약)으로 같은 격자
    def mix_monthly(ra, rb, rc, c, dates):
        wb, wc = 0.5 - c, c
        va, vb, vc = 0.5, wb, wc
        outp, pm = {}, dates[0][:7]
        for i, d in enumerate(dates):
            before = va + vb + vc
            va *= 1 + ra[d]; vb *= 1 + rb[d]; vc *= 1 + rc[d]
            after = va + vb + vc
            outp[d] = after / before - 1
            nxt = dates[i + 1][:7] if i + 1 < len(dates) else None
            if nxt is not None and nxt != pm:
                va, vb, vc = 0.5 * after, wb * after, wc * after
                pm = nxt
        return pd.Series(outp)

    dates = [str(d.date()) for d in idx]
    ra, rb, rc = a.to_dict(), b.to_dict(), c3.to_dict()
    ra = {str(k.date()): v for k, v in ra.items()}
    rb = {str(k.date()): v for k, v in rb.items()}
    rc = {str(k.date()): v for k, v in rc.items()}
    monthly = {}
    for c in CS:
        s = mix_monthly(ra, rb, rc, c, dates)
        s.index = pd.to_datetime(s.index)
        monthly[c] = perf(s)
        print(f"[월말복원] c={c:<4} {monthly[c]['cagr']*100:6.2f}% {monthly[c]['mdd']*100:7.2f}% {monthly[c]['calmar']:7.4f}")

    book = pd.DataFrame({"date": idx, "ret": (0.5 * a + (0.5 - PRIMARY) * b + PRIMARY * c3).to_numpy(),
                         "r0131": a.to_numpy(), "c020": b.to_numpy(), "c005": c3.to_numpy()})
    book.to_csv(HERE / "book_daily.csv", index=False)

    res = dict(experiment="C092", window=[str(idx[0].date()), str(idx[-1].date())], n=int(len(idx)),
               half_boundary=str(half.date()), components=out, corr=corr.round(6).to_dict(),
               cells=cells, primary=PRIMARY, monthly_rebalance=monthly,
               c005_rebuild=dict(window="2020-01-01~2026-10-31", **p5),
               thresholds=dict(dcal=DTHR, p=PTHR), seed=SEED, block=BLOCK, nboot=NBOOT)
    (HERE / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=2, default=float))
    print("saved")


if __name__ == "__main__":
    main()
