#!/usr/bin/env python3
"""C216 테이커 매수 우위 잔차·비유동성 잔차 표준화 합성 5분위 롱숏 (사전등록 ba12984c).

c = (z(e_T) - z(e_A)) / 2. 리밸런스일 적격 종목 안에서 각 잔차를 표준화.
c 상위 20% 롱, 하위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩.
"""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
sys.path.insert(0, str(HERE.parent / "C202_taker_xs"))
import engine as E  # noqa: E402
from run import tbq_panel, boot  # noqa: E402


def main() -> int:
    C, Q, F = E.panels()
    T = tbq_panel().reindex(index=C.index, columns=C.columns)
    Tm = T.where(C.notna() & Q.notna() & (T >= 0))
    Qm = Q.where(C.notna() & (Q > 0))
    Rabs = C.pct_change(fill_method=None).abs()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def sigs(w):
        mp = min(20, w)
        num = Tm.rolling(w, min_periods=mp).sum()
        den = Qm.rolling(w, min_periods=mp).sum()
        sT = (num / den.where(den > 0)).shift(1)
        x = np.log1p(Qm.rolling(w, min_periods=mp).mean()).shift(1)
        a = Rabs.div(Qm, axis=0).rolling(w, min_periods=mp).mean()
        sA = (-np.log1p(a)).shift(1)
        return sT, sA, x

    def make_fn(ST, SA, X):
        def fn(t):
            if t not in ST.index:
                return pd.Series(dtype=float)
            s = ST.loc[t].where(elig.loc[t])
            aa = SA.loc[t].reindex(s.index)
            xx = X.loc[t].reindex(s.index)
            ok = s.notna() & aa.notna() & xx.notna()
            s, aa, xx = s[ok], aa[ok], xx[ok]
            if len(s) < 40:
                return pd.Series(dtype=float)
            xc = xx.to_numpy() - xx.mean()
            xv = max((xc * xc).sum(), 1e-18)
            def resid(v):
                vc = v - v.mean()
                b = float((xc * vc).sum() / xv)
                e = vc - b * xc
                sd = float(e.std(ddof=0))
                return e / sd if sd > 0 else e
            zT = resid(s.to_numpy())
            zA = resid(aa.to_numpy())
            c = pd.Series((zT - zA) / 2.0, index=s.index)
            k = max(len(c) // 5, 1)
            hi = c.nlargest(k).index
            lo = c.nsmallest(k).index
            w = pd.Series(0.0, index=list(hi) + list(lo))
            w.loc[hi] = 0.5 / k
            w.loc[lo] = -0.5 / k
            return w
        return fn

    def run(ST, SA, X, cost_bp):
        rr = E.run_book(C, F, make_fn(ST, SA, X), cost_bp, rebal)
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

    sT, sA, x = sigs(30)
    main_res, net = run(sT, sA, x, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    sT20, sA20, x20 = sigs(20)
    sT60, sA60, x60 = sigs(60)
    out = {"id": "C216", "prereg": "ba12984c", "main": main_res, "verdict": v,
           "sens": {"w20": run(sT20, sA20, x20, 10.0)[0]["ann_pct"],
                    "w60": run(sT60, sA60, x60, 10.0)[0]["ann_pct"],
                    "cost0": run(sT, sA, x, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
