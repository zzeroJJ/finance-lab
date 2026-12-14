#!/usr/bin/env python3
"""C148 14일 횡단면 모멘텀 5분위 롱숏, 베타중립 (사전등록 c229896).

신호 m = log P(t-1) - log P(t-15). 5분위 상위 롱 / 하위 숏, 역변동 60일 사전가중,
[1, beta90] 직교 투영, gross 1, 주간, 10bp, 펀딩 부과.
f = 365.25 * mean(net) * 100  (%p)
"""
from __future__ import annotations

import hashlib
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
                ci=[float(np.percentile(out, 5)), float(np.percentile(out, 95))],
                sd=float(out.std(ddof=1)))


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    r = C.pct_change(fill_method=None)
    rm = r["BTCUSDT"]
    vol60 = r.rolling(60, min_periods=40).std()
    beta = r.rolling(90, min_periods=60).cov(rm).div(rm.rolling(90, min_periods=60).var(), axis=0)
    rebal = E.weekly_dates(C.index)

    def signal(look: int) -> pd.DataFrame:
        return (np.log(C).diff(look)).shift(1)

    def make_fn(sig, use_beta=True):
        def fn(t):
            e = elig.loc[t]
            s = sig.loc[t].where(e).dropna()
            b = beta.loc[t].reindex(s.index)
            v = vol60.loc[t].reindex(s.index)
            keep = b.notna() & v.notna() & (v > 0) & s.notna()
            s, b, v = s[keep], b[keep], v[keep]
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(len(s) // 5, 1)
            hi = s.nlargest(k).index
            lo = s.nsmallest(k).index
            w = pd.Series(0.0, index=list(hi) + list(lo))
            w.loc[hi] = 0.5 * (1 / v.loc[hi]) / (1 / v.loc[hi]).sum()
            w.loc[lo] = -0.5 * (1 / v.loc[lo]) / (1 / v.loc[lo]).sum()
            w = w[w.index.notna()]
            if use_beta:
                X = np.column_stack([np.ones(len(w)), b.reindex(w.index).to_numpy()])
                wv = w.to_numpy()
                coef, *_ = np.linalg.lstsq(X, wv, rcond=None)
                wv = wv - X @ coef
                g = np.abs(wv).sum()
                if g > 0:
                    wv = wv / g
                w = pd.Series(wv, index=w.index)
            return w
        return fn

    out = {"id": "C148", "prereg": "c229896", "main": {}, "sens": {}, "checks": {}}

    def run(sig, cost_bp, rb, use_beta=True):
        rr = E.run_book(C, F, make_fn(sig, use_beta), cost_bp, rb)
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

    main, net = run(signal(14), 10.0, rebal)
    out["main"] = main
    f = main["ann_pct"]
    if f >= 3.0 and main["ci"][0] > 0 and main["f_h1"] > 0 and main["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main["f_h1"] <= 0 and main["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    out["verdict"] = v

    out["sens"] = {
        "look7": run(signal(7), 10.0, rebal)[0]["ann_pct"],
        "look28": run(signal(28), 10.0, rebal)[0]["ann_pct"],
        "cost0": run(signal(14), 0.0, rebal)[0]["ann_pct"],
        "no_beta": run(signal(14), 10.0, rebal, use_beta=False)[0]["ann_pct"],
    }
    out["checks"] = {"rebal_days": len(rebal),
                     "ann_identity": float(abs(main["ann_pct"] - float(net.mean() * 365.25 * 100))),
                     "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])}
    out["window"] = {"start": main["start"], "end": main["end"], "n": main["n"]}

    txt = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(txt + "\n")
    md5 = hashlib.md5((txt + "\n").encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(txt)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
