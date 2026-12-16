#!/usr/bin/env python3
"""C150 Ea3 첫 판: BTC 5일 전망 회귀값으로 노출을 연속 조절하는 타이밍 책 (사전등록 846c7b74).

특성 6개: BTC 5d·20d 수익, 20/60d 변동비, 7d 평균 펀딩 252d z, 거래대금 7/60, 30d 고점 거리.
타깃 다음 5일 BTC 수익(연속). 릿지 α=1, 학습창 500일, 월 재적합, 경계 5일 purge.
노출 e = clip(0.5 + pred/scale, 0, 1), 현금 이자 0, 비용 10bp×|Δe|.
f = CAGR(책) - CAGR(B0) %p.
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
START = pd.Timestamp("2021-06-07")
LOOK = 5
BOARD = HERE.parents[2] / "coin" / "knowledge" / "board" / "equity_daily.csv"


def boot(x: np.ndarray) -> dict:
    rng = np.random.default_rng(SEED)
    n = len(x)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(B)
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        out[i] = out[i] if False else (CAGR(x[ix]) * 100)
    return dict(p=float(((out <= 0).sum() + 1) / (B + 1)),
                ci=[float(np.percentile(out, 5)), float(np.percentile(out, 95))])


def CAGR(x: np.ndarray) -> float:
    eq = np.cumprod(1 + x)
    yrs = len(x) / 365.25
    return float(eq[-1] ** (1 / yrs) - 1) if eq[-1] > 0 else -1.0


def main() -> int:
    C, Q, F = E.panels()
    p = C["BTCUSDT"]
    r = p.pct_change()
    Fr = F["BTCUSDT"].reindex(C.index)
    qv = Q["BTCUSDT"]
    feats = pd.DataFrame({
        "m5": np.log(p).diff(5).shift(1),
        "m20": np.log(p).diff(20).shift(1),
        "vr": (r.rolling(20).std() / r.rolling(60).std()).shift(1),
        "fz": ((Fr.rolling(7, min_periods=3).mean() - Fr.rolling(7, min_periods=3).mean().rolling(252, min_periods=120).mean())
               / Fr.rolling(7, min_periods=3).mean().rolling(252, min_periods=120).std()).shift(1),
        "qvtr": (qv.rolling(7).mean() / qv.rolling(60).median()).shift(1),
        "dhigh": (p / p.rolling(30).max() - 1).shift(1),
    })
    y = (p.shift(-LOOK) / p - 1)
    ok = feats.notna().all(axis=1) & y.notna()
    X = feats.to_numpy(np.float32)
    Y = y.to_numpy(np.float32)
    idx = C.index
    i0 = int(np.searchsorted(idx, START))

    def run(alpha: float, window: int, scale: float, cost_bp: float):
        e = np.zeros(len(idx))
        last_fit = None
        w = None
        for i in range(i0, len(idx)):
            if last_fit is None or (idx[i].month != idx[last_fit].month) or (idx[i].year != idx[last_fit].year):
                lo = max(0, i - window - LOOK)
                hi = i - LOOK + 1
                m = ok[lo:hi]
                if m.sum() < 60:
                    e[i] = 0.0
                    continue
                Xm, ym = X[lo:hi][m], Y[lo:hi][m]
                A = Xm.T @ Xm + alpha * np.eye(Xm.shape[1], dtype=np.float32)
                w = np.linalg.solve(A, Xm.T @ ym)
                last_fit = i
            if w is None or not ok.iloc[i]:
                e[i] = 0.0
                continue
            pred = float(X[i] @ w)
            e[i] = float(np.clip(0.5 + pred / scale, 0.0, 1.0))
        ee = pd.Series(e, index=idx)
        rr = r.fillna(0.0).to_numpy()
        de = np.abs(np.diff(ee.to_numpy(), prepend=0.0))
        net = ee.to_numpy() * rr - de * cost_bp / 1e4
        net = pd.Series(net, index=idx).loc[idx[i0]:]
        return net, ee.loc[idx[i0]:]

    b0 = pd.read_csv(BOARD, parse_dates=["date"]).set_index("date")["B0"]
    b0r = b0.pct_change().dropna()

    def stats_for(net: pd.Series, label: str):
        common = net.index.intersection(b0r.index)
        x = net.loc[common]
        b = b0r.loc[common]
        diff = x - b
        f = (CAGR(x.to_numpy()) - CAGR(b.to_numpy())) * 100
        bt = boot(diff.to_numpy())
        n = len(x)
        h1 = (CAGR(x.iloc[: n // 2].to_numpy()) - CAGR(b.iloc[: n // 2].to_numpy())) * 100
        h2 = (CAGR(x.iloc[n // 2:].to_numpy()) - CAGR(b.iloc[n // 2:].to_numpy())) * 100
        out = dict(label=label, f=float(f), cagr_book=float(CAGR(x.to_numpy()) * 100),
                   cagr_b0=float(CAGR(b.to_numpy()) * 100), n=n,
                   start=str(common[0].date()), end=str(common[-1].date()),
                   p=bt["p"], ci=bt["ci"], f_h1=float(h1), f_h2=float(h2))
        return out

    out = {"id": "C150", "prereg": "846c7b74", "checks": {}}
    net, ee = run(1.0, 500, 0.10, 10.0)
    main = stats_for(net, "main")
    out["main"] = main
    f = main["f"]
    if f >= 3.0 and main["ci"][0] > 0 and main["f_h1"] > 0 and main["f_h2"] > 0:
        v = "통과"
    elif f <= 1.0 or (main["f_h1"] <= 0 and main["f_h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    out["verdict"] = v
    out["sens"] = {
        "alpha10": stats_for(run(10.0, 500, 0.10, 10.0)[0], "a10")["f"],
        "win250": stats_for(run(1.0, 250, 0.10, 10.0)[0], "w250")["f"],
        "scale20": stats_for(run(1.0, 500, 0.20, 10.0)[0], "s20")["f"],
    }
    out["checks"] = {"mean_exposure": float(ee.mean()), "share_zero": float((ee <= 1e-9).mean()),
                     "share_one": float((ee >= 1 - 1e-9).mean()), "purge_days": LOOK}
    out["window"] = {"start": main["start"], "end": main["end"], "n": main["n"]}
    txt = json.dumps(out, ensure_ascii=False, indent=2, sort_keys=True)
    (HERE / "result.json").write_text(txt + "\n")
    md5 = hashlib.md5((txt + "\n").encode()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(txt)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
