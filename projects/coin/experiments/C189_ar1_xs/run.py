#!/usr/bin/env python3
"""C189 알트 무기한 30일 일별 수익 1차 자기상관 5분위 롱숏 (사전등록 412ce1c0).
s = 최근 창 일별 로그수익 짝(r_i, r_{i-1})의 피어슨 상관, 20짝 이상, .shift(1).
상위 20% 롱, 하위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩."""
from __future__ import annotations
import json, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
import engine as E  # noqa: E402

SEED = 20261214
BLOCK = 20
B = 2000


def boot(x):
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


def ar1(R, win):
    mp = min(20, win)
    x = R
    y = R.shift(1)
    both = x.notna() & y.notna()
    xv = x.where(both)
    yv = y.where(both)
    r = xv.rolling(win, min_periods=mp)
    mx = r.mean(); my = yv.rolling(win, min_periods=mp).mean()
    mxy = (xv * yv).rolling(win, min_periods=mp).mean()
    mxx = (xv * xv).rolling(win, min_periods=mp).mean()
    myy = (yv * yv).rolling(win, min_periods=mp).mean()
    cov = mxy - mx * my
    vx = mxx - mx ** 2
    vy = myy - my ** 2
    out = cov / np.sqrt(vx * vy)
    out = out.where((vx > 1e-12) & (vy > 1e-12))
    return out.shift(1)


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)
    R = np.log(C.where(C > 0)).diff()

    def make_fn(S):
        # 사전등록 방향: s 상위 20% 롱, 하위 20% 숏.
        def fn(t):
            s = S.loc[t].where(elig.loc[t]).dropna() if t in S.index else pd.Series(dtype=float)
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(len(s) // 5, 1)
            long_ = s.nlargest(k).index
            short_ = s.nsmallest(k).index
            w = pd.Series(0.0, index=list(long_) + list(short_))
            w.loc[long_] = 0.5 / k
            w.loc[short_] = -0.5 / k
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

    sm = ar1(R, 30)
    main_res, net = run(sm, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C189", "prereg": "412ce1c0", "main": main_res, "verdict": v,
           "sens": {"w15": run(ar1(R, 15), 10.0)[0]["ann_pct"],
                    "w60": run(ar1(R, 60), 10.0)[0]["ann_pct"],
                    "cost0": run(sm, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
