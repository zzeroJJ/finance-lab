#!/usr/bin/env python3
"""C170 스테이블코인 총 공급 30일 증가율 z -> 5일 BTC 수익 (사전등록 b01144af).
측정 실험, 등급 없음. f = mean(y | z >= +0.50) - mean(y | z < +0.50) (%p).
"""
from __future__ import annotations
import hashlib, json
from pathlib import Path
import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/coin-frontier-data/cache/raw")
SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")
SEED = 20261214; BLOCK = 20; B = 2000

def load():
    c = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).sort_index()
    s = pd.read_csv(SHARED / "stablecoin_supply_llama_1d.csv", parse_dates=["date"])
    s = s.set_index("date")["supply_usd"].astype(float).sort_index()
    return c, s

def align(c_index, s):
    # t-1일까지 관측된 마지막 값 (관측일 d <= t-1)
    avail = (s.index + pd.Timedelta(days=1)).to_numpy()
    vals = s.to_numpy()
    pos = np.searchsorted(avail, c_index.to_numpy(), side="right") - 1
    out = pd.Series(np.nan, index=c_index, dtype=float)
    ok = pos >= 0
    out.iloc[ok] = vals[pos[ok]]
    return out

def make_z(S, win=30):
    S30 = S.copy(); S30.index = S.index - pd.Timedelta(days=0)
    idx = pd.DataFrame({"S": S})
    lag = S.reindex(S.index).copy()
    # 30 달력일 전 값: 그 날짜에 t-1일까지 관측된 값 = S 의 30일 전 시점 값
    prev = pd.Series(np.nan, index=S.index, dtype=float)
    pos = np.searchsorted((S.index + pd.Timedelta(days=1)).to_numpy(), (S.index - pd.Timedelta(days=win)).to_numpy(), side="right") - 1
    vals = S.to_numpy()
    ok = pos >= 0
    prev.iloc[ok] = vals[pos[ok]]
    g = 100 * (S / prev - 1)
    mu = g.shift(1).rolling(252, min_periods=252).mean()
    sd = g.shift(1).rolling(252, min_periods=252).std(ddof=0)
    return ((g - mu) / sd).dropna()

def f_stat(y, z, thr=0.50):
    hi = y[z >= thr]; lo = y[z < thr]
    if len(hi) < 30 or len(lo) < 30:
        return np.nan, len(hi), len(lo)
    return float(hi.mean() - lo.mean()), len(hi), len(lo)

def boot(y, z, thr=0.50):
    rng = np.random.default_rng(SEED)
    n = len(y); nb = int(np.ceil(n / BLOCK)); out = np.empty(B)
    yv = y.to_numpy(); zv = z.to_numpy()
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        hi = yv[ix][zv[ix] >= thr]; lo = yv[ix][zv[ix] < thr]
        out[i] = hi.mean() - lo.mean() if len(hi) > 0 and len(lo) > 0 else np.nan
    out = out[~np.isnan(out)]
    p = float(((out <= 0).sum() + 1) / (len(out) + 1))
    return p, float(out.std(ddof=1))

def main() -> int:
    c, s = load()
    S = align(c.index, s)
    def run(thr=0.50, win=30, horizon=5):
        z = make_z(S, win)
        y = 100 * (c.shift(-horizon) / c - 1)
        sig = pd.DataFrame({"z": z, "y": y}).dropna()
        f, nh, nl = f_stat(sig["y"], sig["z"], thr)
        p, sd = boot(sig["y"], sig["z"], thr)
        n = len(sig)
        h1 = f_stat(sig["y"].iloc[: n // 2], sig["z"].iloc[: n // 2], thr)[0]
        h2 = f_stat(sig["y"].iloc[n // 2:], sig["z"].iloc[n // 2:], thr)[0]
        return dict(f=f, p=p, sd=sd, mde=2.8 * sd, h1=h1, h2=h2, n=n, nh=nh, nl=nl,
                    start=str(sig.index[0].date()), end=str(sig.index[-1].date()))
    m = run()
    ok = (m["f"] >= 1.00 and m["p"] < 0.05 and m["h1"] > 0 and m["h2"] > 0 and m["mde"] <= 4.00)
    miss = (m["f"] <= 0 or (m["h1"] <= 0 and m["h2"] <= 0))
    v = "통과" if ok else ("미달" if miss else "판별 불가")
    sens = {"thr1.0": run(1.00)["f"], "win60": run(0.50, 60, 5)["f"], "horizon1": run(0.50, 30, 1)["f"]}
    out = {"id": "C170", "prereg": "b01144af", "main": m, "sens": sens, "verdict": v,
           "note": "측정, 등급 없음, 확인 구간 없음, 새 자료 0"}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    md5 = hashlib.md5((HERE / "result.json").read_bytes()).hexdigest()
    (HERE / "result.md5").write_text(md5 + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1)); print("md5", md5)
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
