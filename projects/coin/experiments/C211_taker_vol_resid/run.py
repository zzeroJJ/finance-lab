#!/usr/bin/env python3
"""C211 알트 무기한 30일 테이커 매수 우위의 30일 실현변동성 잔차 5분위 롱숏 (사전등록 PENDING).
s0 = Σ30(테이커 매수 대금)/Σ30(거래대금), x = ln(30일 일별 로그수익 표준편차), 둘 다 .shift(1), 리밸런스일 OLS 잔차 e.
e 상위 20% 롱·하위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩."""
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
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def sigs(w):
        num = Tm.rolling(w, min_periods=min(20, w)).sum()
        den = Qm.rolling(w, min_periods=min(20, w)).sum()
        s0 = (num / den.where(den > 0)).shift(1)
        lr = np.log(C / C.shift(1))
        sd = lr.rolling(w, min_periods=min(20, w)).std(ddof=1)
        x = np.log(sd.where(sd > 0)).shift(1)
        return s0, x

    def make_fn(S, X):
        def fn(t):
            s = S.loc[t].where(elig.loc[t]).dropna() if t in S.index else pd.Series(dtype=float)
            if len(s) < 40:
                return pd.Series(dtype=float)
            x = X.loc[t].reindex(s.index)
            ok = x.notna()
            s, x = s[ok], x[ok]
            if len(s) < 40:
                return pd.Series(dtype=float)
            xc = x.to_numpy() - x.mean()
            sc = s.to_numpy() - s.mean()
            b = float((xc * sc).sum() / max((xc * xc).sum(), 1e-18))
            e = pd.Series(sc - b * xc, index=s.index)
            k = max(len(e) // 5, 1)
            hi = e.nlargest(k).index
            lo = e.nsmallest(k).index
            w = pd.Series(0.0, index=list(hi) + list(lo))
            w.loc[hi] = 0.5 / k
            w.loc[lo] = -0.5 / k
            return w
        return fn

    def run(S, X, cost_bp):
        rr = E.run_book(C, F, make_fn(S, X), cost_bp, rebal)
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

    s30, x30 = sigs(30)
    main_res, net = run(s30, x30, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    s14, x14 = sigs(14)
    s60, x60 = sigs(60)
    r = C.pct_change(fill_method=None)
    out = {"id": "C211", "prereg": "c28f5cdf", "main": main_res, "verdict": v,
           "sens": {"w14": run(s14, x14, 10.0)[0]["ann_pct"],
                    "w60": run(s60, x60, 10.0)[0]["ann_pct"],
                    "cost0": run(s30, x30, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
