#!/usr/bin/env python3
"""C212 알트 무기한 30일 일평균 체결 건수(ln) 5분위 롱숏.
s = ln(mean30(체결 건수)), 유효 20관측↑·건수>0, .shift(1).
사전등록 방향: s 상위 20% 롱, 하위 20% 숏, 동일가중, gross 1, 월요일 주간, 10bp, 펀딩."""
from __future__ import annotations
import glob, json, os, sys
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "C147_carry_xs"))
sys.path.insert(0, str(HERE.parent / "C202_taker_xs"))
import engine as E  # noqa: E402
from run import boot  # noqa: E402

NTR_CACHE = Path("/tmp/xs_panel_ntr.pkl")


def ntr_panel():
    if NTR_CACHE.exists():
        return pd.read_pickle(NTR_CACHE)["ntr"]
    out = {}
    for f in sorted(glob.glob(str(E.RAW / "kl" / "*.csv"))):
        s = os.path.basename(f)[:-4]
        if "_" in s or "SETTLED" in s:
            continue
        d = pd.read_csv(f, header=None, usecols=[0, 8],
                        names=["t", "ntr"]).drop_duplicates("t")
        d["date"] = pd.to_datetime(d["t"], unit="ms", utc=True).dt.tz_localize(None).dt.normalize()
        out[s] = d.set_index("date")["ntr"].astype(float)
    T = pd.DataFrame(out).sort_index()
    pd.to_pickle({"ntr": T}, NTR_CACHE)
    return T


def main() -> int:
    C, Q, F = E.panels()
    N = ntr_panel().reindex(index=C.index, columns=C.columns)
    Nm = N.where(C.notna() & Q.notna() & (N > 0))
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def sig(w):
        m = Nm.rolling(w, min_periods=min(20, w)).mean()
        return np.log(m.where(m > 0)).shift(1)

    def make_fn(S, q=0.2):
        def fn(t):
            s = S.loc[t].where(elig.loc[t]).dropna() if t in S.index else pd.Series(dtype=float)
            if len(s) < 40:
                return pd.Series(dtype=float)
            k = max(int(len(s) * q), 1)
            long_ = s.nlargest(k).index
            short_ = s.nsmallest(k).index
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

    s30 = sig(30)
    main_res, net = run(s30, 10.0)
    f = main_res["ann_pct"]
    if f >= 3.0 and main_res["p"] < 0.05 and main_res["ci"][0] > 0 and main_res["f_h1"] > 0 and main_res["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main_res["f_h1"] <= 0 and main_res["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"

    r = C.pct_change(fill_method=None)
    out = {"id": "C212", "prereg": "PENDING", "main": main_res, "verdict": v,
           "sens": {"w14": run(sig(14), 10.0)[0]["ann_pct"],
                    "w60": run(sig(60), 10.0)[0]["ann_pct"],
                    "cost0": run(s30, 0.0)[0]["ann_pct"]},
           "checks": {"rebal_days": len(rebal),
                      "ann_identity": float(abs(main_res["ann_pct"] - float(net.mean() * 365.25 * 100))),
                      "btc_beta_of_book": float(np.polyfit(r["BTCUSDT"].reindex(net.index).fillna(0), net, 1)[0])},
           "window": {"start": main_res["start"], "end": main_res["end"], "n": main_res["n"]}}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
