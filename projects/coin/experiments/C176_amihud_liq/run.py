#!/usr/bin/env python3
"""C176 Amihud 비유동성 사이즈 잔차 롱숏, 30일 거래대금 상위 절반 제약 (사전등록 f5f73505).

C175 와 같은 잔차 신호. 리밸런스일마다 적격 종목 중 x(=log1p 30일 평균 qv) >= 분위 컷인 종목만 남긴다.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
import engine as E  # noqa: E402

SEED = 20261214
BLOCK = 20
B = 2000


def boot(x: np.ndarray) -> dict:
    rng = np.random.default_rng(SEED)
    n = len(x)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = 365.25 * 100 * x[ix].mean()
    return dict(p=float(((out <= 0).sum() + 1) / (B + 1)),
                ci=[float(np.percentile(out, 5)), float(np.percentile(out, 95))])


def sigs(C, Q, win):
    r = C.pct_change(fill_method=None).abs()
    q = Q.where(Q > 0)
    mp = max(10, (win * 2) // 3)
    s0 = -np.log1p(r.div(q, axis=0).rolling(win, min_periods=mp).mean())
    x = np.log1p(Q.where(Q > 0).rolling(win, min_periods=mp).mean())
    return s0.shift(1), x.shift(1)


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def make_fn(S, X, qcut):
        def fn(t):
            s = S.loc[t].where(elig.loc[t]).dropna()
            if len(s) < 40:
                return pd.Series(dtype=float)
            x = X.loc[t].reindex(s.index)
            ok = x.notna()
            s, x = s[ok], x[ok]
            if len(s) < 40:
                return pd.Series(dtype=float)
            if qcut is not None:
                thr = x.quantile(qcut)
                keep = x >= thr
                s, x = s[keep], x[keep]
            if len(s) < 40:
                return pd.Series(dtype=float)
            xc = x.to_numpy() - x.mean()
            sc = s.to_numpy() - s.mean()
            b = float((xc * sc).sum() / max((xc * xc).sum(), 1e-18))
            e = pd.Series(sc - b * xc, index=s.index)
            k = max(len(e) // 5, 1)
            lo = e.nsmallest(k).index
            hi = e.nlargest(k).index
            w = pd.Series(0.0, index=list(lo) + list(hi))
            w.loc[lo] = 0.5 / k
            w.loc[hi] = -0.5 / k
            return w
        return fn

    def run(S, X, cost_bp, rb, qcut=0.5):
        rr = E.run_book(C, F, make_fn(S, X, qcut), cost_bp, rb)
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

    s30, x30 = sigs(C, Q, 30)
    main_res, net = run(s30, x30, 10.0, rebal, 0.5)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C176", "prereg": "f5f73505", "main": main_res, "verdict": v,
           "sens": {"cut30pct": run(s30, x30, 10.0, rebal, 0.3)[0]["ann_pct"],
                    "cut70pct": run(s30, x30, 10.0, rebal, 0.7)[0]["ann_pct"],
                    "cost0": run(s30, x30, 0.0, rebal, 0.5)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
