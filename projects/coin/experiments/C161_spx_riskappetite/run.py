#!/usr/bin/env python3
"""C161 S&P500 20거래일 수익률 z -> 5일 BTC 수익 (사전등록 596b8a73).

절단일 2013-06-30. 확인 2013-07-01~2014-12-31.
f = mean(y | z >= +0.50) - mean(y | z < +0.50) (%p). 가설 f > 0.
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
CUTOFF = pd.Timestamp("2013-06-30")
CONF_START = pd.Timestamp("2013-07-01")
CONF_END = pd.Timestamp("2014-12-31")


def load():
    c = pd.read_csv(RAW / "btc_usd_ext_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float)
    sp = pd.read_csv(SHARED / "sp500_yahoo_1d.csv", parse_dates=["date"]).set_index("date")["close"].astype(float).dropna()
    return c.sort_index(), sp.sort_index()


def align_avail(c_index: pd.DatetimeIndex, o: pd.Series) -> pd.Series:
    # t-1일까지 관측된 마지막 값 (관측일 d+1 <= t)
    avail = (o.index + pd.Timedelta(days=1)).to_numpy()
    vals = o.to_numpy()
    pos = np.searchsorted(avail, c_index.to_numpy(), side="right") - 1
    s = pd.Series(np.nan, index=c_index, dtype=float)
    ok = pos >= 0
    s.iloc[ok] = vals[pos[ok]]
    return s


def make_z(s: pd.Series, win: int) -> pd.Series:
    mu = s.shift(1).rolling(win, min_periods=win).mean()
    sd = s.shift(1).rolling(win, min_periods=win).std(ddof=0)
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
    p = float(((out <= 0).sum() + 1) / (len(out) + 1))  # 가설 f > 0, 단측 P(f_boot <= 0)
    return p, float(out.std(ddof=1))


def main() -> int:
    c, sp = load()
    s_spx = 100 * (sp / sp.shift(20) - 1)
    s = align_avail(c.index, s_spx)

    def run(thr=0.50, win=252, horizon=5):
        z = make_z(s, win)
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
                    dev_start=str(dev.index[0].date()), dev_end=str(dev.index[-1].date()),
                    nh1=int((conf["z"].iloc[: n // 2] >= thr).sum()),
                    nh2=int((conf["z"].iloc[n // 2:] >= thr).sum()))

    m = run()
    if (m["f_conf"] >= 1.00 and m["p"] < 0.05 and m["h1"] > 0 and m["h2"] > 0
            and m["f_dev"] > 0 and m["mde"] <= 4.00):
        v = "통과"
    elif m["f_conf"] <= 0 or (m["h1"] <= 0 and m["h2"] <= 0):
        v = "미달"
    else:
        v = "판별 불가"
    z = make_z(s, 252)
    y = 100 * (c.shift(-5) / c - 1)
    sig = pd.DataFrame({"z": z, "y": y}).dropna()
    conf = sig[(sig.index >= CONF_START) & (sig.index <= CONF_END)]
    out = {
        "id": "C161", "prereg": "596b8a73",
        "main": m,
        "sens": {"thr1.0": run(1.00)["f_conf"], "win126": run(0.50, 126, 5)["f_conf"],
                 "horizon1": run(0.50, 252, 1)["f_conf"]},
        "diag": {"z_mean_conf": float(conf["z"].mean()), "z_sd_conf": float(conf["z"].std(ddof=0)),
                 "z_max_conf": float(conf["z"].max()), "z_min_conf": float(conf["z"].min()),
                 "y_mean_conf": float(conf["y"].mean()), "y_sd_conf": float(conf["y"].std(ddof=0)),
                 "s_start_bdev": str(s.first_valid_index().date())},
        "verdict": v,
        "split": {"cutoff": "2013-06-30", "dev": f"{m['dev_start']}..{m['dev_end']}",
                  "confirm": f"{m['start']}..{m['end']}"},
    }
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    print(json.dumps(out, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
