#!/usr/bin/env python3
"""C229 알트 무기한 펀딩레이트 추세 가속도 5분위 롱숏 (C227 후속).

s = g1 - g2. g1 = 최근 w거래일(t-w..t-1) 펀딩 OLS 기울기, g2 = 직전 w거래일(t-2w..t-w-1) OLS 기울기.
s 하위 20% 롱·상위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩.
"""
from __future__ import annotations
import json, math, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
sys.path.insert(0, str(HERE.parent / "C202_taker_xs"))
import engine as E  # noqa: E402
from run import boot  # noqa: E402


def fslope_raw(F, win):
    v = F.notna().astype(float)
    x = pd.Series(np.arange(len(F), dtype=float), index=F.index)
    n = v.rolling(win, min_periods=1).sum()
    xm = (v.mul(x, axis=0)).rolling(win, min_periods=1).sum() / n
    x2m = (v.mul(x * x, axis=0)).rolling(win, min_periods=1).sum() / n
    fm = (F.fillna(0.0)).rolling(win, min_periods=1).sum() / n
    xfm = (F.fillna(0.0).mul(x, axis=0)).rolling(win, min_periods=1).sum() / n
    cov = xfm - xm * fm
    var = x2m - xm ** 2
    out = cov / var.where(var > 1e-12)
    return out.where(n >= math.ceil(win / 2))


def faccel(F, win):
    b = fslope_raw(F, win)
    return (b.shift(1) - b.shift(win + 1))


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def make_fn(S):
        def fn(t):
            if t not in S.index:
                return pd.Series(dtype=float)
            s = S.loc[t].where(elig.loc[t]).dropna()
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(len(s) // 5, 1)
            lo = s.nsmallest(k).index
            hi = s.nlargest(k).index
            w = pd.Series(0.0, index=list(lo) + list(hi))
            w.loc[lo] = 0.5 / k
            w.loc[hi] = -0.5 / k
            return w
        return fn

    def run(S, cost_bp):
        rr = E.run_book(C, F, make_fn(S), cost_bp, rebal)
        first = min(rr["weights"].keys())
        net = rr["net"].loc[first:]
        st = E.stats(net)
        bt = boot(net.to_numpy())
        n = len(net)
        return dict(ann_pct=st["ann_pct"], cagr=st["cagr"], mdd=st["mdd"], n=n,
                    start=str(net.index[0].date()), end=str(net.index[-1].date()),
                    p=bt["p"], ci=bt["ci"],
                    f_h1=float(net.iloc[: n // 2].mean() * 365.25 * 100),
                    f_h2=float(net.iloc[n // 2:].mean() * 365.25 * 100),
                    gross_pct=float(rr["gross"].loc[first:].mean() * 365.25 * 100),
                    fund_pct=float(rr["fund"].loc[first:].mean() * 365.25 * 100),
                    cost_pct=float(rr["cost"].loc[first:].sum() * 100)), net

    S15 = faccel(F, 15)
    main_res, net = run(S15, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C229", "prereg": "bcdb9e7d", "main": main_res, "verdict": v,
           "sens": {"w10": run(faccel(F, 10), 10.0)[0]["ann_pct"],
                    "w20": run(faccel(F, 20), 10.0)[0]["ann_pct"],
                    "cost0": run(S15, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
