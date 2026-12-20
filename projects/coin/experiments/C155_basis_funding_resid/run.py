#!/usr/bin/env python3
"""C155 베이시스·펀딩 괴리 z → 5일 BTC 수익 (사전등록 0e181a21).

절단일 2023-06-30. 개발 2020-09-10~2023-06-30, 확인 2023-07-01~2024-12-31.
f = mean(y | z >= +0.50) - mean(y | z < +0.50)  (%p).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/coin-frontier-data/cache/raw")

SEED = 20261214
BLOCK = 20
B = 2000
CUTOFF = pd.Timestamp("2023-06-30")


def load():
    sp = pd.read_csv(RAW / "spot_btcusdt_binance_1d.csv", parse_dates=["date"]).set_index("date")
    kl = pd.read_csv(RAW / "um" / "kl" / "BTCUSDT.csv", header=None)
    kl = kl.iloc[:, [0, 4]]
    kl.columns = ["ms", "close"]
    kl["date"] = pd.to_datetime(kl["ms"], unit="ms")
    kl = kl.set_index("date")["close"].astype(float)
    fr = pd.read_csv(RAW / "um" / "fr" / "BTCUSDT.csv", header=None, names=["ms", "hrs", "rate"])
    fr["date"] = pd.to_datetime(fr["ms"], unit="ms").dt.floor("D")
    fu = fr.groupby("date")["rate"].sum().astype(float)
    return sp["close"].astype(float), kl, fu


def build(spot, perp, fund, avgwin=7):
    df = pd.concat({"spot": spot, "perp": perp}, axis=1).dropna()
    df["fund"] = fund.reindex(df.index)
    b = 100 * (df["perp"] / df["spot"] - 1) * 365
    F = 100 * 365 * df["fund"].rolling(avgwin, min_periods=avgwin).mean()
    r = (b - F).dropna()
    mu = r.rolling(252, min_periods=252).mean()
    sd = r.rolling(252, min_periods=252).std(ddof=0)
    z = (r - mu) / sd
    return df, z.dropna()


def f_stat(y, z, thr=0.50):
    hi = y[z >= thr]
    lo = y[z < thr]
    if len(hi) < 30 or len(lo) < 30:
        return np.nan, len(hi), len(lo)
    return float(hi.mean() - lo.mean()), len(hi), len(lo)


def boot(y, z, thr=0.50):
    rng = np.random.default_rng(SEED)
    n = len(y)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(B)
    yv = y.to_numpy()
    zv = z.to_numpy()
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        hi = yv[ix][zv[ix] >= thr]
        lo = yv[ix][zv[ix] < thr]
        out[i] = hi.mean() - lo.mean() if len(hi) > 0 and len(lo) > 0 else np.nan
    out = out[~np.isnan(out)]
    p = float(((out >= 0).sum() + 1) / (len(out) + 1))  # 가설 f<0, 우측 꼬리
    return p, float(out.std(ddof=1))


def main() -> int:
    spot, perp, fund = load()
    df, z = build(spot, perp, fund)
    P = df["perp"]
    y5 = 100 * (P.shift(-5) / P - 1)
    y1 = 100 * (P.shift(-1) / P - 1)
    sig = pd.DataFrame({"z": z, "y": y5}).dropna()
    dev = sig[sig.index <= CUTOFF]
    conf = sig[(sig.index > CUTOFF) & (sig.index <= pd.Timestamp("2024-12-31"))]

    f_dev, nh_d, nl_d = f_stat(dev["y"], dev["z"])
    f_conf, nh, nl = f_stat(conf["y"], conf["z"])
    p, sd = boot(conf["y"], conf["z"])
    n = len(conf)
    h1 = f_stat(conf["y"].iloc[: n // 2], conf["z"].iloc[: n // 2])[0]
    h2 = f_stat(conf["y"].iloc[n // 2:], conf["z"].iloc[n // 2:])[0]
    mde = 2.8 * sd

    if f_conf <= -1.00 and p < 0.05 and h1 < 0 and h2 < 0 and f_dev < 0 and mde <= 2.50:
        v = "통과"
    elif f_conf >= 0 or (h1 >= 0 and h2 >= 0):
        v = "미달"
    else:
        v = "판별 불가"

    def run(thr, avgw, horizon):
        df2, z2 = build(spot, perp, fund, avgwin=avgw)
        yy = 100 * (df2["perp"].shift(-horizon) / df2["perp"] - 1)
        s = pd.DataFrame({"z": z2, "y": yy}).dropna()
        c = s[(s.index > CUTOFF) & (s.index <= pd.Timestamp("2024-12-31"))]
        return f_stat(c["y"], c["z"], thr=thr)[0]

    out = {
        "id": "C155", "prereg": "0e181a21",
        "main": {"f_confirm": f_conf, "f_dev": f_dev, "p": p, "mde": mde,
                 "half1": h1, "half2": h2, "n_confirm": n, "n_high": nh, "n_low": nl,
                 "n_dev": len(dev), "n_high_dev": nh_d,
                 "start": str(conf.index[0].date()), "end": str(conf.index[-1].date()),
                 "dev_start": str(dev.index[0].date()), "dev_end": str(dev.index[-1].date())},
        "sens": {"thr1.0": run(1.0, 7, 5), "fund30": run(0.5, 30, 5), "horizon1": run(0.5, 7, 1)},
        "verdict": v,
        "split": {"cutoff": "2023-06-30", "dev": "2020-09-10..2023-06-30", "confirm": "2023-07-01..2024-12-31"},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
