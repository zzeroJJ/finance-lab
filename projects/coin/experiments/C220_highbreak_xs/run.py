#!/usr/bin/env python3
"""C220 알트 무기한 30일 신고가 돌파 빈도 5분위 롱숏.

s = 최근 w거래일 중 고가 H_t > 직전 w거래일 최고가 경신일 수 ÷ 유효 관측 수, 유효 >= ceil(w/2), .shift(1).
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

H_CACHE = Path("/tmp/xs_panel_high.pkl")


def high_panel(C):
    if H_CACHE.exists():
        H = pd.read_pickle(H_CACHE)["high"]
        return H.reindex(index=C.index, columns=C.columns)
    out = {}
    for f in sorted(glob.glob(str(E.RAW / "kl" / "*.csv"))):
        s = os.path.basename(f)[:-4]
        if "_" in s or "SETTLED" in s:
            continue
        d = pd.read_csv(f, header=None, usecols=[0, 2],
                        names=["t", "h"]).drop_duplicates("t")
        d["date"] = pd.to_datetime(d["t"], unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
        out[s] = d.groupby("date")["h"].last().astype(float)
    H = pd.DataFrame(out).sort_index().reindex(index=C.index, columns=C.columns)
    pd.to_pickle({"high": H}, H_CACHE)
    return H


def main() -> int:
    C, Q, F = E.panels()
    H = high_panel(C).where(C.notna())
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def sig(w):
        prev = H.rolling(w, min_periods=w).max().shift(1)
        valid = H.notna() & prev.notna() & (H > 0) & (prev > 0)
        hit = (valid & (H > prev)).astype(float).where(valid)
        n = valid.astype(float).rolling(w, min_periods=1).sum()
        s = hit.fillna(0.0).rolling(w, min_periods=1).sum() / n.where(n > 0)
        return s.where(n >= math.ceil(w / 2)).shift(1)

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
    out = {"id": "C220", "prereg": "9808a157", "main": main_res, "verdict": v,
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
