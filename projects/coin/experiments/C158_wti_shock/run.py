#!/usr/bin/env python3
"""C158 원유(WTI) 20일 수익 z -> 5일 BTC 수익 (사전등록 f8cfb0ba).

절단일 2016-12-31. 개발 2011-08-18~2016-12-31, 확인 2017-01-01~2018-12-31.
f = mean(y | z >= +0.50) - mean(y | z < +0.50) (%p).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = Path("/home/rakazo/coin-frontier-data/cache/raw")
SHARED = Path("/home/rakazo/shared/finance-lab-data/raw")

SEED = 20261214
BLOCK = 20
B = 2000
CUTOFF = pd.Timestamp("2016-12-31")
CONF_START = pd.Timestamp("2017-01-01")
CONF_END = pd.Timestamp("2018-12-31")


def load():
    c = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float)
    o = pd.read_csv(SHARED / "dcoilwtico_fred_1d.csv", parse_dates=["observation_date"])
    o = o.set_index("observation_date")["DCOILWTICO"].astype(float).dropna()
    o = o[o > 0].sort_index()
    return c, o


def align_oil(c_index: pd.DatetimeIndex, o: pd.Series) -> pd.Series:
    # t-1일까지 관측된 마지막 WTI 값
    avail = (o.index + pd.Timedelta(days=1)).to_numpy()
    vals = o.to_numpy()
    lim = c_index.to_numpy()
    pos = np.searchsorted(avail, lim, side="right") - 1
    s = pd.Series(np.nan, index=c_index, dtype=float)
    ok = pos >= 0
    s.iloc[ok] = vals[pos[ok]]
    return s


def make_z(w: pd.Series, win: int) -> pd.Series:
    s = 100 * (w / w.shift(win) - 1)
    mu = s.shift(1).rolling(252, min_periods=252).mean()
    sd = s.shift(1).rolling(252, min_periods=252).std(ddof=0)
    return ((s - mu) / sd).dropna()


def f_stat(y: pd.Series, z: pd.Series, thr=0.50):
    hi = y[z >= thr]
    lo = y[z < thr]
    if len(hi) < 30 or len(lo) < 30:
        return np.nan, len(hi), len(lo)
    return float(hi.mean() - lo.mean()), len(hi), len(lo)


def boot(y: pd.Series, z: pd.Series, thr=0.50):
    rng = np.random.default_rng(SEED)
    n = len(y)
    nb = int(np.ceil(n / BLOCK))
    out = np.empty(B)
    yv = y.to_numpy(); zv = z.to_numpy()
    for i in range(B):
        st = rng.integers(0, n - BLOCK + 1, size=nb)
        ix = np.concatenate([np.arange(s, s + BLOCK) for s in st])[:n]
        hi = yv[ix][zv[ix] >= thr]
        lo = yv[ix][zv[ix] < thr]
        out[i] = hi.mean() - lo.mean() if len(hi) > 0 and len(lo) > 0 else np.nan
    out = out[~np.isnan(out)]
    p = float(((out >= 0).sum() + 1) / (len(out) + 1))
    return p, float(out.std(ddof=1))


def main() -> int:
    c, o = load()
    w = align_oil(c.index, o)

    def run(thr=0.50, win=20, horizon=5):
        z = make_z(w, win)
        y = 100 * (c.shift(-horizon) / c - 1)
        sig = pd.DataFrame({"z": z, "y": y}).dropna()
        dev = sig[sig.index <= CUTOFF]
        conf = sig[(sig.index >= CONF_START) & (sig.index <= CONF_END)]
        f_dev, nhd, _ = f_stat(dev["y"], dev["z"], thr)
        f_conf, nh, nl = f_stat(conf["y"], conf["z"], thr)
        p, sd = boot(conf["y"], conf["z"], thr)
        n = len(conf)
        h1 = f_stat(conf["y"].iloc[: n // 2], conf["z"].iloc[: n // 2], thr)[0]
        h2 = f_stat(conf["y"].iloc[n // 2:], conf["z"].iloc[n // 2:], thr)[0]
        return dict(f_conf=f_conf, f_dev=f_dev, p=p, sd=sd, mde=2.8 * sd, h1=h1, h2=h2,
                    n=len(conf), nh=nh, nl=nl, n_dev=len(dev), nh_dev=nhd,
                    start=str(conf.index[0].date()), end=str(conf.index[-1].date()),
                    dev_start=str(dev.index[0].date()), dev_end=str(dev.index[-1].date()))

    m = run()
    v = ("통과" if (m["f_conf"] <= -1.00 and m["p"] < 0.05 and m["h1"] < 0 and m["h2"] < 0
                  and m["f_dev"] < 0 and m["mde"] <= 2.50)
         else "미달" if (m["f_conf"] >= 0 or (m["h1"] >= 0 and m["h2"] >= 0))
         else "판별 불가")
    # 진단
    z = make_z(w, 20)
    y = 100 * (c.shift(-5) / c - 1)
    sig = pd.DataFrame({"z": z, "y": y}).dropna()
    conf = sig[(sig.index >= CONF_START) & (sig.index <= CONF_END)]
    s60 = run(0.50, 60, 5)["f_conf"]
    out = {
        "id": "C158", "prereg": "f8cfb0ba",
        "main": m,
        "sens": {"thr1.0": run(1.00)["f_conf"], "win60": s60, "horizon1": run(0.50, 20, 1)["f_conf"]},
        "diag": {"z_mean_conf": float(conf["z"].mean()), "z_sd_conf": float(conf["z"].std(ddof=0)),
                 "z_max_conf": float(conf["z"].max()),
                 "n_high_h1": int((conf["z"].iloc[: len(conf) // 2] >= 0.50).sum()),
                 "n_high_h2": int((conf["z"].iloc[len(conf) // 2:] >= 0.50).sum())},
        "verdict": v,
        "split": {"cutoff": "2016-12-31", "dev": "2011-08-18..2016-12-31", "confirm": "2017-01-01..2018-12-31"},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
