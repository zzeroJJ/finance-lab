#!/usr/bin/env python3
"""C221 알트 무기한 30일 종가 범위 위치 5분위 롱숏.

s = (C_t − min_w(C)) ÷ (max_w(C) − min_w(C)), 최근 w거래일 종가 범위 안 위치, 유효 >= ceil(w/2), max>min, .shift(1).
상위 20% 롱, 하위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩 부과.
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

def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def sig(w):
        lo = C.rolling(w, min_periods=math.ceil(w / 2)).min()
        hi = C.rolling(w, min_periods=math.ceil(w / 2)).max()
        cnt = C.notna().astype(float).rolling(w, min_periods=1).sum()
        rng = hi - lo
        s = (C - lo) / rng.where(rng > 0)
        return s.where((cnt >= math.ceil(w / 2)) & (rng > 0)).shift(1)

    def make_fn(S):
        def fn(t):
            if t not in S.index:
                return pd.Series(dtype=float)
            s = S.loc[t].where(elig.loc[t]).dropna()
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(len(s) // 5, 1)
            hi = s.nlargest(k).index
            lo = s.drop(hi).nsmallest(k).index
            w = pd.Series(0.0, index=list(lo) + list(hi))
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

    S30 = sig(30)
    main_res, net = run(S30, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C221", "prereg": "74f4b611", "main": main_res, "verdict": v,
           "sens": {"w20": run(sig(20), 10.0)[0]["ann_pct"],
                    "w60": run(sig(60), 10.0)[0]["ann_pct"],
                    "cost0": run(S30, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
