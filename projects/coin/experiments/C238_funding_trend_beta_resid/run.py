#!/usr/bin/env python3
"""C238 알트 무기한 30일 펀딩레이트 OLS 기울기의 30일 BTC 베타 잔차 5분위 롱숏 (C227 베타 통제 후속).

s0 = 최근 w거래일 일별 펀딩레이트 OLS 기울기, xv = 최근 w거래일 알트 로그수익의 BTC 로그수익 OLS 베타 (짝 유효 ≥ceil(w/2), var>0).
리밸런스일마다 적격 종목 s0~xv 단순 OLS 잔차 e, e 하위 20% 롱·상위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩.
"""
from __future__ import annotations
import glob, json, math, os, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
sys.path.insert(0, str(HERE.parent / "C202_taker_xs"))
import engine as E  # noqa: E402
from run import boot  # noqa: E402


def fslope(F, win):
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
    return out.where(n >= math.ceil(win / 2)).shift(1)


def beta_btc(C, win):
    mp = math.ceil(win / 2)
    lr = np.log(C).diff()
    xb = lr["BTCUSDT"]
    out = {}
    for c in C.columns:
        y = lr[c].where(lr[c].notna() & xb.notna())
        x = xb.where(y.notna())
        n = x.notna().rolling(win, min_periods=mp).sum()
        sx = x.rolling(win, min_periods=mp).sum()
        sy = y.rolling(win, min_periods=mp).sum()
        sxy = (x * y).rolling(win, min_periods=mp).sum()
        sx2 = (x * x).rolling(win, min_periods=mp).sum()
        mx, my = sx / n, sy / n
        cov = sxy / n - mx * my
        var = sx2 / n - mx ** 2
        out[c] = (cov / var.where(var > 1e-18)).shift(1)
    return pd.DataFrame(out, index=C.index)


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def make_fn(S0, SX):
        def fn(t):
            if t not in S0.index or t not in SX.index:
                return pd.Series(dtype=float)
            s0 = S0.loc[t].where(elig.loc[t])
            x = SX.loc[t].where(elig.loc[t])
            d = pd.DataFrame({"s": s0, "x": x}).dropna()
            if len(d) < 40:
                return pd.Series(dtype=float)
            xx = d["x"].to_numpy(float)
            ss = d["s"].to_numpy(float)
            vx = float(np.var(xx))
            if vx <= 1e-18:
                e = pd.Series(ss, index=d.index)
            else:
                b = float(np.cov(xx, ss, ddof=0)[0, 1] / vx)
                e = pd.Series(ss - ss.mean() - b * (xx - xx.mean()), index=d.index)
            k = max(len(e) // 5, 1)
            lo = e.nsmallest(k).index
            hi = e.nlargest(k).index
            w = pd.Series(0.0, index=list(lo) + list(hi))
            w.loc[lo] = 0.5 / k
            w.loc[hi] = -0.5 / k
            return w
        return fn

    def run(S0, SX, cost_bp):
        rr = E.run_book(C, F, make_fn(S0, SX), cost_bp, rebal)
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

    S30, X30 = fslope(F, 30), beta_btc(C, 30)
    main_res, net = run(S30, X30, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C238", "prereg": "46359bd6", "main": main_res, "verdict": v,
           "sens": {"w20": run(fslope(F, 20), beta_btc(C, 20), 10.0)[0]["ann_pct"],
                    "w60": run(fslope(F, 60), beta_btc(C, 60), 10.0)[0]["ann_pct"],
                    "cost0": run(S30, X30, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
