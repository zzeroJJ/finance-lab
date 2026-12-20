#!/usr/bin/env python3
"""C208 알트 무기한 테이커 매수 우위 추세(7일÷30일 비율 로그비) 5분위 롱숏 (사전등록 7c60c864)."""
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
    Qm = Q.where(C.notna())
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def ratio(w, mp):
        num = Tm.rolling(w, min_periods=mp).sum()
        den = Qm.rolling(w, min_periods=mp).sum()
        return num / den.where(den > 0)

    def sig(ws, wl, ms, ml):
        bs, bl = ratio(ws, ms), ratio(wl, ml)
        return np.log(bs / bl.where(bl > 0)).shift(1)

    def make_fn(S):
        def fn(t):
            s = S.loc[t].where(elig.loc[t]).dropna() if t in S.index else pd.Series(dtype=float)
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(int(len(s) * 0.2), 1)
            hi = s.nlargest(k).index
            lo = s.nsmallest(k).index
            w = pd.Series(0.0, index=list(hi) + list(lo))
            w.loc[hi] = 0.5 / k
            w.loc[lo] = -0.5 / k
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

    S = sig(7, 30, 5, 20)
    main_res, net = run(S, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C208", "prereg": "7c60c864", "main": main_res, "verdict": v,
           "sens": {"s3l15": run(sig(3, 15, 2, 10), 10.0)[0]["ann_pct"],
                    "s14l60": run(sig(14, 60, 8, 20), 10.0)[0]["ann_pct"],
                    "cost0": run(S, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
