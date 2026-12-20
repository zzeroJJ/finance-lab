#!/usr/bin/env python3
"""C173 알트 무기한 60일 BTC 베타 5분위 롱숏 (사전등록 TBD).

신호 s = 60거래일 rolling BTC 베타.shift(1).
하위 20%(저베타) 롱, 상위 20%(고베타) 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩 부과.
f = 365.25 * mean(net) * 100 (%p).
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


def beta_roll(C: pd.DataFrame, win: int) -> pd.DataFrame:
    r = np.log(C).diff()
    b = r["BTCUSDT"]
    mp = max(20, (win * 2) // 3)
    mean_r = r.rolling(win, min_periods=mp).mean()
    mean_b = b.rolling(win, min_periods=mp).mean()
    cov = r.mul(b, axis=0).rolling(win, min_periods=mp).mean().sub(mean_r.mul(mean_b, axis=0))
    var = b.rolling(win, min_periods=mp).var(ddof=0)
    return cov.div(var, axis=0).replace([np.inf, -np.inf], np.nan)


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def make_fn(sig, side=1.0):
        def fn(t):
            s = sig.loc[t].where(elig.loc[t]).dropna()
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(len(s) // 5, 1)
            lo = s.nsmallest(k).index      # 저베타
            hi = s.nlargest(k).index       # 고베타
            w = pd.Series(0.0, index=list(lo) + list(hi))
            w.loc[lo] = side * 0.5 / k
            w.loc[hi] = -side * 0.5 / k
            return w[w.index.notna()]
        return fn

    def run(sig, cost_bp, rb):
        rr = E.run_book(C, F, make_fn(sig), cost_bp, rb)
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

    sig60 = beta_roll(C, 60).shift(1)
    main_res, net = run(sig60, 10.0, rebal)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C173", "prereg": "b80999c7", "main": main_res, "verdict": v,
           "sens": {"win30": run(beta_roll(C, 30).shift(1), 10.0, rebal)[0]["ann_pct"],
                    "win120": run(beta_roll(C, 120).shift(1), 10.0, rebal)[0]["ann_pct"],
                    "cost0": run(sig60, 0.0, rebal)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
