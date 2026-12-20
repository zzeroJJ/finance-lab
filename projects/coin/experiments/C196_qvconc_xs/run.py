#!/usr/bin/env python3
"""C196 알트 무기한 30일 거래대금 집중도 5분위 롱숏.
s = (30거래일 중 상위 5일 거래대금 합) ÷ (30거래대금 합), .shift(1).
사전등록 방향: s 하위 20% 롱(고른 거래대금), 상위 20% 숏(소수 날짜 몰림)."""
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


def conc(Qm: pd.DataFrame, win: int, k: int, minobs: int) -> pd.DataFrame:
    a = Qm.to_numpy(dtype=float)
    T, N = a.shape
    out = np.full((T, N), np.nan)
    sv = np.lib.stride_tricks.sliding_window_view(a, win, axis=0)  # (T-win+1, N, win)
    for j in range(N):
        w = sv[:, j, :]
        cnt = np.isfinite(w).sum(axis=1)
        fill = np.where(np.isfinite(w), w, -np.inf)
        top = np.sort(fill, axis=1)[:, -k:].sum(axis=1)
        tot = np.where(np.isfinite(w), w, 0.0).sum(axis=1)
        ok = (cnt >= minobs) & (tot > 0)
        res = np.full(len(w), np.nan)
        res[ok] = top[ok] / tot[ok]
        out[win - 1:, j] = res
    return pd.DataFrame(out, index=Qm.index, columns=Qm.columns)


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    Qm = Q.where(C.notna())
    S30 = conc(Qm, 30, 5, 20).shift(1)
    S60 = conc(Qm, 60, 5, 40).shift(1)
    S30k10 = conc(Qm, 30, 10, 20).shift(1)

    def make_fn(S, q=0.2):
        def fn(t):
            s = S.loc[t].where(elig.loc[t]).dropna() if t in S.index else pd.Series(dtype=float)
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(int(len(s) * q), 1)
            long_ = s.nsmallest(k).index
            short_ = s.nlargest(k).index
            w = pd.Series(0.0, index=list(long_) + list(short_))
            w.loc[long_] = 0.5 / k
            w.loc[short_] = -0.5 / k
            return w
        return fn

    def run(S, cost_bp, q=0.2):
        rr = E.run_book(C, F, make_fn(S, q), cost_bp, rebal)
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

    main_res, net = run(S30, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C196", "prereg": "d4dc2aa4", "main": main_res, "verdict": v,
           "sens": {"w60": run(S60, 10.0)[0]["ann_pct"],
                    "top10": run(S30k10, 10.0)[0]["ann_pct"],
                    "cost0": run(S30, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "tournament_days": int((pd.Series(len(rebal), index=rebal).index.isin(rebal)).sum()),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
