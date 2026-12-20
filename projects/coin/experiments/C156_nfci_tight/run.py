#!/usr/bin/env python3
"""C156 금융여건 지수(NFCI) z -> 5일 BTC 수익 (사전등록 7f947c43).

절단일 2019-12-31. 개발 2011-08-18~2019-12-31, 확인 2020-01-01~2021-12-31.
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
CUTOFF = pd.Timestamp("2019-12-31")
CONF_END = pd.Timestamp("2021-12-31")


def load():
    c = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float)
    n = pd.read_csv(SHARED / "nfci_fred_w.csv", parse_dates=["observation_date"])
    n = n.set_index("observation_date")["NFCI"].astype(float).dropna().sort_index()
    return c, n


def z_weekly(n: pd.Series, win: int = 252) -> pd.Series:
    mu = n.shift(1).rolling(win, min_periods=win).mean()
    sd = n.shift(1).rolling(win, min_periods=win).std(ddof=0)
    return ((n - mu) / sd).dropna()


def align(c_index: pd.DatetimeIndex, z: pd.Series) -> pd.Series:
    zz = z.copy()
    zz.index = zz.index + pd.Timedelta(days=7)
    s = pd.Series(index=c_index, dtype=float)
    # last observation strictly available at t (avail date <= t)
    avail = zz.index.to_numpy()
    vals = zz.to_numpy()
    pos = np.searchsorted(avail, c_index.to_numpy(), side="right") - 1
    ok = pos >= 0
    s.iloc[ok] = vals[pos[ok]]
    return s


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
    c, n = load()
    z_w = z_weekly(n, 252)
    z_d = align(c.index, z_w)
    y5 = 100 * (c.shift(-5) / c - 1)
    y1 = 100 * (c.shift(-1) / c - 1)
    sig = pd.DataFrame({"z": z_d, "y": y5, "y1": y1}).dropna(subset=["z", "y"])
    dev = sig[sig.index <= CUTOFF]
    conf = sig[(sig.index > CUTOFF) & (sig.index <= CONF_END)]

    f_dev, _, _ = f_stat(dev["y"], dev["z"])
    f_conf, nh, nl = f_stat(conf["y"], conf["z"])
    p, sd = boot(conf["y"], conf["z"])
    nconf = len(conf)
    h1 = f_stat(conf["y"].iloc[: nconf // 2], conf["z"].iloc[: nconf // 2])[0]
    h2 = f_stat(conf["y"].iloc[nconf // 2:], conf["z"].iloc[nconf // 2:])[0]
    mde = 2.8 * sd

    if f_conf <= -1.00 and p < 0.05 and h1 < 0 and h2 < 0 and f_dev < 0 and mde <= 2.50:
        v = "통과"
    elif f_conf >= 0 or (h1 >= 0 and h2 >= 0):
        v = "미달"
    else:
        v = "판별 불가"

    # 민감도 3
    s_thr = f_stat(conf["y"], conf["z"], thr=1.0)[0]
    c1 = pd.DataFrame({"z": z_d, "y": y1}).dropna()
    c1c = c1[(c1.index > CUTOFF) & (c1.index <= CONF_END)]
    s_h1 = f_stat(c1c["y"], c1c["z"])[0]
    z104 = align(c.index, z_weekly(n, 104))
    c2 = pd.DataFrame({"z": z104, "y": y5}).dropna()
    c2c = c2[(c2.index > CUTOFF) & (c2.index <= CONF_END)]
    s_w104 = f_stat(c2c["y"], c2c["z"])[0]

    # 진단: C085 신호(Baa10Y 수준 252일 z)와 개발 구간 상관 (판정 밖)
    diag = None
    try:
        raw = pd.read_csv(SHARED / "baa10y_fred.csv")
        raw["observation_date"] = pd.to_datetime(raw["observation_date"])
        bb = raw.set_index("observation_date")["BAA10Y"].astype(float).reindex(c.index).ffill()
        zb = (bb - bb.shift(1).rolling(252, min_periods=252).mean()) / bb.shift(1).rolling(252, min_periods=252).std(ddof=0)
        dd = pd.DataFrame({"nfci": z_d, "baa": zb}).loc[:CUTOFF].dropna()
        diag = {"corr_nfci_baa_levelz": float(dd["nfci"].corr(dd["baa"])), "n": int(len(dd))}
    except Exception as e:
        diag = {"error": str(e)[:200]}
    conf_h2 = conf.iloc[nconf // 2:]
    diag["half2_n_high"] = int((conf_h2["z"] >= 0.50).sum()) if True else None
    diag["z_max"] = float(conf["z"].max())

    out = {
        "id": "C156", "prereg": "7f947c43",
        "main": {"f_confirm": f_conf, "f_dev": f_dev, "p": p, "mde": mde,
                 "half1": h1, "half2": h2, "n_confirm": nconf, "n_high": nh, "n_low": nl,
                 "n_dev": len(dev), "start": str(conf.index[0].date()), "end": str(conf.index[-1].date()),
                 "dev_start": str(dev.index[0].date()), "dev_end": str(dev.index[-1].date()),
                 "z_mean": float(conf["z"].mean()), "z_sd": float(conf["z"].std())},
        "sens": {"thr1.0": s_thr, "horizon1": s_h1, "z104": s_w104},
        "diag": diag,
        "verdict": v,
        "split": {"cutoff": "2019-12-31", "dev": "2011-08-18..2019-12-31", "confirm": "2020-01-01..2021-12-31"},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
