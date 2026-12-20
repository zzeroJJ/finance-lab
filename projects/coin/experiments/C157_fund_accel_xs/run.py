#!/usr/bin/env python3
"""C157 알트 펀딩 가속도 횡단면 롱숏 (사전등록 4cc5e722).

f = 365.25 x 평균 일별 순수익 x 100 (%p).
절단일 2021-12-31. 개발 2020-01-06~2021-12-31, 확인 2022-01-01~2023-06-30.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import engine as E  # noqa: E402

SEED = 20261214
BLOCK = 20
B = 2000
DEV_END = pd.Timestamp("2021-12-31")
CONF_START = pd.Timestamp("2022-01-01")
CONF_END = pd.Timestamp("2023-06-30")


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


def make_weights(elig, sig, tercile=1 / 3):
    def fn(t):
        e = elig.loc[t]
        s = sig.loc[t].where(e).dropna()
        if len(s) < 30:
            return pd.Series(dtype=float)
        k = max(int(len(s) * tercile), 1)
        lo = s.nsmallest(k).index   # 가속도 하위 롱
        hi = s.nlargest(k).index    # 가속도 상위 숏
        w = pd.Series(0.0, index=list(lo) + list(hi))
        w.loc[lo] = (1.0 / len(lo)) * 0.5
        w.loc[hi] = -(1.0 / len(hi)) * 0.5
        return w
    return fn


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    rebal = E.weekly_dates(C.index)

    def signal(a, b, min_a, min_b):
        fa = F.rolling(a, min_periods=min_a).mean().shift(1)
        fb = F.rolling(b, min_periods=min_b).mean().shift(1)
        return fa - fb

    s0 = signal(7, 30, 3, 15)

    out = {"id": "C157", "window": {}, "main": {}, "sens": {}, "checks": {}}

    def seg_stats(net):
        st = E.stats(net)
        return dict(ann_pct=st["ann_pct"], cagr=st["cagr"], mdd=st["mdd"], n=int(len(net)),
                    start=str(net.index[0].date()), end=str(net.index[-1].date()))

    def run(sig, cost_bp, rb):
        fn = make_weights(elig, sig)
        r = E.run_book(C, F, fn, cost_bp, rb)
        first = min(r["weights"].keys())
        net = r["net"].loc[first:]
        conf = net.loc[(net.index >= CONF_START) & (net.index <= CONF_END)]
        dev = net.loc[net.index <= DEV_END]
        b = boot(conf.to_numpy())
        n = len(conf)
        f1 = float(conf.iloc[: n // 2].mean() * 365.25 * 100)
        f2 = float(conf.iloc[n // 2:].mean() * 365.25 * 100)
        cs = seg_stats(conf)
        cs.update(p=b["p"], ci=b["ci"], boot_sd=b["sd"], f_h1=f1, f_h2=f2,
                  dev_ann=float(dev.mean() * 365.25 * 100), dev_n=int(len(dev)),
                  fund_pct=float(r["fund"].loc[conf.index].mean() * 365.25 * 100),
                  cost_pct=float(r["cost"].loc[conf.index].sum() * 100),
                  gross_pct=float(r["gross"].loc[conf.index].mean() * 365.25 * 100))
        return cs, net

    main, net = run(s0, 6.0, rebal)
    out["main"] = main

    f = main["ann_pct"]
    if f >= 3.0 and main["ci"][0] > 0 and main["f_h1"] > 0 and main["f_h2"] > 0 and main["dev_ann"] > 0:
        v = "통과"
    elif f <= 1.0 or (main["f_h1"] <= 0 and main["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    out["verdict"] = v

    s1, _ = run(signal(3, 30, 2, 15), 6.0, rebal)
    s2, _ = run(signal(14, 60, 7, 30), 6.0, rebal)
    s3, _ = run(s0, 0.0, rebal)
    out["sens"] = {"win_3_30": s1["ann_pct"], "win_14_60": s2["ann_pct"], "cost0": s3["ann_pct"],
                   "win_3_30_ci": s1["ci"], "win_14_60_ci": s2["ci"], "cost0_ci": s3["ci"]}

    out["checks"] = {
        "rebal_days": int(len(rebal)),
        "ann_identity": float(abs(main["ann_pct"] - float(net.loc[(net.index >= CONF_START) & (net.index <= CONF_END)].mean() * 365.25 * 100))),
        "n_signal_cols": int(s0.shape[1]),
    }
    out["window"] = {"dev_end": str(DEV_END.date()), "conf_start": str(CONF_START.date()),
                     "conf_end": str(CONF_END.date())}

    txt = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(txt + "\n")
    md5 = hashlib.md5((txt + "\n").encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(txt)
    print("md5", md5)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
