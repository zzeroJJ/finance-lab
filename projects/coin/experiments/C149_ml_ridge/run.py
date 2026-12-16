#!/usr/bin/env python3
"""C149 Ea1 첫 판: 학습한 횡단면 릿지 모형의 알트 롱숏 책 (사전등록 9b3c097d).

특성 6개: 14d·28d 수익, 60d 실현변동, 7d 평균펀딩, 거래대금 추세(7/60), 30d 고점 거리.
날짜별 횡단면 순위 −1..1. 타깃: 다음 7일 수익 횡단면 순위.
릿지 α=1, 학습창 직전 500일, 월 1회 재적합, 경계 7일 purge.
상하위 10% 동일가중 달러중립 gross 1, 주간, 10bp, 펀딩 부과.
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
START = pd.Timestamp("2021-06-01")
LOOK = 7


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


def xs_rank(df: pd.DataFrame, elig: pd.DataFrame) -> pd.DataFrame:
    return (df.where(elig).rank(axis=1, pct=True) * 2 - 1)


def main() -> int:
    C, Q, F = E.panels()
    elig = E.eligible(C, Q)
    r = C.pct_change(fill_method=None)
    Fr = F.reindex(index=C.index, columns=C.columns)
    feats = {
        "mom14": np.log(C).diff(14).shift(1),
        "mom28": np.log(C).diff(28).shift(1),
        "vol60": r.rolling(60, min_periods=40).std().shift(1),
        "fund7": Fr.rolling(7, min_periods=3).mean().shift(1),
        "qvtr": (Q.rolling(7).mean() / Q.rolling(60).median()).shift(1),
        "dhigh": (C / C.rolling(30).max() - 1).shift(1),
    }
    names = list(feats)
    Xr = {k: xs_rank(v, elig) for k, v in feats.items()}
    fwd = (C.shift(-LOOK) / C - 1)
    y = xs_rank(fwd, elig)

    X3 = np.stack([Xr[k].to_numpy(np.float32) for k in names], axis=2)
    Y = y.to_numpy(np.float32)
    el = elig.to_numpy()
    dates = C.index
    cols = list(C.columns)
    rebal = E.weekly_dates(dates)
    rebal = rebal[rebal >= START]

    idx_of = {d: i for i, d in enumerate(dates)}

    def fit_predict(t_i: int, window: int, alpha: float, k_use: int) -> pd.Series:
        lo = max(0, t_i - window - LOOK)
        hi = t_i - LOOK + 1
        if hi - lo < 60:
            return pd.Series(dtype=float)
        xs, ys = [], []
        for s in range(lo, hi):
            m = el[s] & ~np.isnan(Y[s]) & ~np.isnan(X3[s, :, :k_use]).any(axis=1)
            if m.sum() < 20:
                continue
            xs.append(X3[s, m, :k_use])
            ys.append(Y[s, m])
        if not xs:
            return pd.Series(dtype=float)
        Xm = np.vstack(xs)
        ym = np.concatenate(ys)
        # 릿지 정규방정식 (절편 없음: 순위가 이미 중심화)
        A = Xm.T @ Xm + alpha * np.eye(k_use, dtype=np.float32)
        w = np.linalg.solve(A, Xm.T @ ym)
        mt = el[t_i] & ~np.isnan(X3[t_i, :, :k_use]).any(axis=1)
        if mt.sum() < 20:
            return pd.Series(dtype=float)
        pred = X3[t_i, mt, :k_use] @ w
        s = pd.Series(pred, index=np.array(cols)[mt])
        return s

    def make_fn(window: int, alpha: float, k_use: int, decile: float):
        cache = {"month": None, "w": None}

        def fn(t):
            ti = idx_of[t]
            mo = (t.year, t.month)
            if cache["month"] != mo:
                cache["month"] = mo
                cache["w"] = None
            if cache["w"] is None:
                cache["w"] = fit_predict(ti, window, alpha, k_use)
            s = cache["w"]
            if s is None or len(s) < 20:
                return pd.Series(dtype=float)
            k = max(int(len(s) * decile), 1)
            hi = s.nlargest(k).index
            lo = s.nsmallest(k).index
            w = pd.Series(0.0, index=list(hi) + list(lo))
            w.loc[hi] = 0.5 / len(hi)
            w.loc[lo] = -0.5 / len(lo)
            return w
        return fn

    def run(window, alpha, k_use, decile, cost_bp, label):
        rr = E.run_book(C, F, make_fn(window, alpha, k_use, decile), cost_bp, rebal)
        first = min(rr["weights"].keys())
        net = rr["net"].loc[first:]
        st = E.stats(net)
        bt = boot(net.to_numpy())
        n = len(net)
        return dict(label=label, ann_pct=st["ann_pct"], cagr=st["cagr"], mdd=st["mdd"], n=n,
                    start=str(net.index[0].date()), end=str(net.index[-1].date()),
                    p=bt["p"], ci=bt["ci"],
                    f_h1=float(net.iloc[: n // 2].mean() * 365.25 * 100),
                    f_h2=float(net.iloc[n // 2:].mean() * 365.25 * 100),
                    gross_pct=float(rr["gross"].loc[first:].mean() * 365.25 * 100),
                    fund_pct=float(rr["fund"].loc[first:].mean() * 365.25 * 100),
                    cost_pct=float(rr["cost"].loc[first:].sum() * 100)), net

    out = {"id": "C149", "prereg": "9b3c097d", "features": names}
    main, net = run(500, 1.0, 6, 0.10, 10.0, "main")
    out["main"] = {k: v for k, v in main.items() if k != "label"}
    f = main["ann_pct"]
    if f >= 3.0 and main["ci"][0] > 0 and main["f_h1"] > 0 and main["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main["f_h1"] <= 0 and main["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    out["verdict"] = v

    out["sens"] = {
        "alpha10": run(500, 10.0, 6, 0.10, 10.0, "a10")[0]["ann_pct"],
        "win250": run(250, 1.0, 6, 0.10, 10.0, "w250")[0]["ann_pct"],
        "feat3": run(500, 1.0, 3, 0.10, 10.0, "f3")[0]["ann_pct"],
    }
    out["checks"] = {
        "rebal_days": len(rebal),
        "first_rebal": str(rebal[0].date()),
        "ann_identity": float(abs(main["ann_pct"] - float(net.mean() * 365.25 * 100))),
        "purge_days": LOOK,
        "n_features": len(names),
    }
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
