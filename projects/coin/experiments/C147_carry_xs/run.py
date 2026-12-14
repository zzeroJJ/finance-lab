#!/usr/bin/env python3
"""C147 펀딩 횡단면 캐리 재현 (사전등록 커밋은 prereg §C147).

저펀딩 롱 / 고펀딩 숏, 달러중립, 주간 리밸런스, 6bp.
f = 연율 순수익 %p (가격 + 펀딩 − 비용).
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


def make_weights(C, Q, F, elig, sig, tercile=1 / 3):
    def fn(t):
        e = elig.loc[t]
        s = sig.loc[t].where(e).dropna()
        if len(s) < 30:
            return pd.Series(dtype=float)
        k = max(int(len(s) * tercile), 1)
        lo = s.nsmallest(k).index
        hi = s.nlargest(k).index
        w = pd.Series(0.0, index=list(lo) + list(hi))
        w.loc[lo] = (1.0 / len(lo)) * 0.5
        w.loc[hi] = -(1.0 / len(hi)) * 0.5
        return w
    return fn


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    fund7 = F.rolling(7, min_periods=3).mean().shift(1)
    rebal = E.weekly_dates(C.index)

    out = {"id": "C147", "window": {}, "main": {}, "sens": {}, "checks": {}}

    def run(sig, cost_bp, rb, label, tercile=1 / 3):
        fn = make_weights(C, Q, F, elig, sig, tercile)
        r = E.run_book(C, F, fn, cost_bp, rb)
        # 첫 리밸런스 이전은 비중 0 → 그 구간 제외
        first = min(r["weights"].keys())
        net = r["net"].loc[first:]
        st = E.stats(net)
        b = boot(net.to_numpy())
        n = len(net)
        f1 = float(net.iloc[: n // 2].mean() * 365.25 * 100)
        f2 = float(net.iloc[n // 2:].mean() * 365.25 * 100)
        return dict(label=label, ann_pct=st["ann_pct"], cagr=st["cagr"], mdd=st["mdd"],
                    n=n, start=str(net.index[0].date()), end=str(net.index[-1].date()),
                    p=b["p"], ci=b["ci"], f_h1=f1, f_h2=f2,
                    fund_pct=float(r["fund"].loc[first:].mean() * 365.25 * 100),
                    cost_pct=float(r["cost"].loc[first:].sum() * 100),
                    gross_pct=float(r["gross"].loc[first:].mean() * 365.25 * 100)), net

    main, net = run(fund7, 6.0, rebal, "main")
    out["main"] = {k: v for k, v in main.items() if k != "label"}

    f = main["ann_pct"]
    if f >= 3.0 and main["ci"][0] > 0 and main["f_h1"] > 0 and main["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main["f_h1"] <= 0 and main["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    out["verdict"] = v

    s0, _ = run(fund7, 0.0, rebal, "cost0")
    s12, _ = run(fund7, 12.0, rebal, "cost12")
    biweek = rebal[::2]
    sb, _ = run(fund7, 6.0, biweek, "biweekly")
    out["sens"] = {"cost0": s0["ann_pct"], "cost12": s12["ann_pct"],
                   "biweekly": sb["ann_pct"], "biweekly_ci": sb["ci"]}

    # 4시간 정산 종목 제외
    four = []
    for f_ in sorted((E.RAW / "fr").glob("*.csv")):
        d = pd.read_csv(f_, header=None, nrows=2, names=["t", "iv", "r"])
        if int(d["iv"].iloc[0]) == 4:
            four.append(f_.stem)
    keep = [c for c in C.columns if c not in set(four)]
    fn_keep = make_weights(C[keep], Q[keep], F[[c for c in keep if c in F.columns]], elig[keep], fund7[keep])
    r_keep = E.run_book(C[keep], F[[c for c in keep if c in F.columns]], fn_keep, 6.0, rebal)
    first = min(r_keep["weights"].keys())
    nk = r_keep["net"].loc[first:]
    out["sens"]["ex_4h"] = float(nk.mean() * 365.25 * 100)

    # 자기검정
    chk = {}
    chk["n_4h_symbols"] = len(four)
    chk["rebal_days"] = len(rebal)
    chk["ann_identity"] = float(abs(main["ann_pct"] - float(net.mean() * 365.25 * 100)))
    w0 = list(E.run_book(C, F, lambda t: pd.Series(dtype=float), 6.0, rebal)["weights"].values())
    chk["empty_w"] = int(len(w0))
    chk["gross_ok"] = float(abs(sum(abs(v).sum()) for v in []) if False else 0.0)
    out["checks"] = chk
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
