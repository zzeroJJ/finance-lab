"""C142: ETH 무기한 펀딩이 BTC 펀딩보다 비싼 국면 뒤 5거래일 ETH/BTC 수익이 낮은가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C142 (커밋 4ff15b8).
자료: /home/rakazo/shared/finance-lab-data/raw/{eth,btc}usdt_funding.csv,
      {eth,btc}usdt_binance_1d.csv (읽기 전용).
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("/home/rakazo/shared/finance-lab-data/raw")
OUT = Path(__file__).resolve().parent
TH = 0.50
H = 5
ZW = 252
ZMIN = 252
SEED = 20261214
BOOT = 5000
BLOCK = 20


def daily_funding(name: str) -> pd.DataFrame:
    f = pd.read_csv(RAW / f"{name}usdt_funding.csv")
    f["dt"] = pd.to_datetime(f["dt"])
    f["date"] = f["dt"].dt.normalize()
    g = f.groupby("date")["rate"].agg(["mean", "count"]).reset_index()
    g = g[g["count"] >= 3].drop(columns=["count"])
    return g.rename(columns={"mean": f"f_{name}"})


def load() -> pd.DataFrame:
    eth = daily_funding("eth")
    btc = daily_funding("btc")
    px = []
    for c in ["eth", "btc"]:
        d = pd.read_csv(RAW / f"{c}usdt_binance_1d.csv", usecols=["date", "close"])
        d["date"] = pd.to_datetime(d["date"])
        px.append(d.rename(columns={"close": f"p_{c}"}))
    m = px[0].merge(px[1], on="date", how="inner")
    d = m.merge(eth, on="date", how="inner").merge(btc, on="date", how="inner")
    d = d.sort_values("date").reset_index(drop=True)
    return d


def zscore_prior(s: pd.Series, w: int = ZW, m: int = ZMIN) -> pd.Series:
    prev = s.shift(1)
    mu = prev.rolling(w, min_periods=m).mean()
    sd = prev.rolling(w, min_periods=m).std(ddof=0)
    return (s - mu) / sd


def fwd_ret(series: pd.Series, h: int = H) -> pd.Series:
    c = series.to_numpy()
    out = np.full(len(c), np.nan)
    for t in range(len(c) - h):
        out[t] = 100.0 * (c[t + h] / c[t] - 1.0)
    return pd.Series(out, index=series.index)


def group_f(z, y, th=TH) -> float:
    hi = z >= th
    return float(y[hi].mean() - y[~hi].mean())


def block_boot(z, y, th=TH, block=BLOCK, n=BOOT, seed=SEED) -> np.ndarray:
    rng = np.random.default_rng(seed)
    T = len(z)
    nb = int(np.ceil(T / block))
    fs = np.empty(n)
    for i in range(n):
        starts = rng.integers(0, T, nb)
        idx = np.concatenate([(st + np.arange(block)) % T for st in starts])[:T]
        fs[i] = group_f(z[idx], y[idx], th)
    return fs


def perf(d: pd.DataFrame, col: str) -> dict:
    c = d[col].to_numpy()
    tot = c[-1] / c[0] - 1.0
    yrs = (d["date"].iloc[-1] - d["date"].iloc[0]).days / 365.25
    ser = pd.Series(c)
    dd = float((ser / ser.cummax() - 1).min() * 100)
    return {"start": str(d["date"].iloc[0].date()), "end": str(d["date"].iloc[-1].date()),
            "total": round(float(100 * tot), 4),
            "cagr": round(float(100 * ((1 + tot) ** (1 / yrs) - 1)), 4), "mdd": round(dd, 4)}


def main() -> dict:
    base = load()
    base["s"] = 100.0 * 3.0 * 365.0 * (base["f_eth"] - base["f_btc"])
    base["R"] = base["p_eth"] / base["p_btc"]
    base["z"] = zscore_prior(base["s"])
    base["y"] = fwd_ret(base["R"], H)
    d = base.dropna(subset=["z", "y", "s"]).reset_index(drop=True)

    z = d["z"].to_numpy()
    y = d["y"].to_numpy()
    f = group_f(z, y)
    hi = z >= TH
    fs = block_boot(z, y)
    p = float((fs >= 0).mean())
    mde = float(fs.std(ddof=0) * 2.8)
    k = len(d) // 2
    hf = [group_f(d["z"].iloc[:k].to_numpy(), d["y"].iloc[:k].to_numpy()),
          group_f(d["z"].iloc[k:].to_numpy(), d["y"].iloc[k:].to_numpy())]
    split_date = str(d["date"].iloc[k].date())

    def one(zz, yy, th=TH):
        return float(yy[zz >= th].mean() - yy[zz < th].mean())

    sens = {}
    sens["문턱1.00"] = one(z, y, 1.00)
    base["z126"] = zscore_prior(base["s"], w=126, m=126)
    d126 = base.dropna(subset=["z126", "y"]).reset_index(drop=True)
    sens["z창126"] = one(d126["z126"].to_numpy(), d126["y"].to_numpy())
    base["y10"] = fwd_ret(base["R"], 10)
    d10 = base.dropna(subset=["z", "y10"]).reset_index(drop=True)
    sens["지평10일"] = one(d10["z"].to_numpy(), d10["y10"].to_numpy())

    q = pd.qcut(d["z"], 5, labels=False, duplicates="drop")
    quint = [float(y[q == i].mean()) for i in sorted(pd.unique(q))]
    yearly = {}
    for yr, g in d.groupby(d["date"].dt.year):
        zz, yy = g["z"].to_numpy(), g["y"].to_numpy()
        if (zz >= TH).sum() and (zz < TH).sum():
            yearly[int(yr)] = round(one(zz, yy), 4)
    top = d.nlargest(10, "z").index
    keep2 = ~d.index.isin(top)
    f_ex = one(z[keep2], y[keep2])

    chk = {}
    chk["손계산_f"] = float(group_f(z, y) - f)
    row = d.iloc[-1]
    chk["z_손재계산"] = float(abs((row["s"] - d["s"].iloc[-253:-1].mean())
                                  / d["s"].iloc[-253:-1].std(ddof=0) - row["z"]))
    chk["집단일수합"] = int((z >= TH).sum() + (z < TH).sum() - len(z))
    chk["z_start"] = str(d["date"].iloc[0].date())
    z_prev = np.concatenate([[np.nan], z[:-1]])
    m1 = ~np.isnan(z_prev)
    chk["shift1_f"] = float(group_f(z_prev[m1], y[m1]))
    chk["s_부호비율_ETH우위"] = round(float((d["s"] > 0).mean()), 4)

    w = base.iloc[(base["z"].notna() & base["y"].notna()).to_numpy()]
    res = {
        "id": "C142",
        "hypothesis": "ETH 무기한 펀딩이 BTC 펀딩보다 비싼 국면 뒤 5거래일 ETH/BTC 비율 수익이 낮다",
        "prereg": {"commit": "4ff15b8"},
        "window": {"start": str(d["date"].min().date()), "end": str(d["date"].max().date()),
                   "n_days": int(len(d)), "split": split_date},
        "f_pctp": round(f, 4),
        "p_boot": round(p, 4),
        "mde": round(mde, 4),
        "boot_sd": round(float(fs.std(ddof=0)), 4),
        "ci90": [round(float(np.percentile(fs, 5)), 4), round(float(np.percentile(fs, 95)), 4)],
        "halves": [round(v, 4) for v in hf],
        "n_high": int(hi.sum()), "n_low": int((~hi).sum()),
        "high_mean_y": round(float(y[hi].mean()), 4),
        "low_mean_y": round(float(y[~hi].mean()), 4),
        "s_stats": {"mean": round(float(d["s"].mean()), 4), "sd": round(float(d["s"].std(ddof=0)), 4),
                    "min": round(float(d["s"].min()), 4), "max": round(float(d["s"].max()), 4)},
        "corr_z_s": round(float(np.corrcoef(z, d["s"].to_numpy())[0, 1]), 4),
        "corr_funding_legs": round(float(np.corrcoef(base["f_eth"].dropna(), base["f_btc"].dropna())[0, 1]), 4),
        "quintile_y": [round(v, 4) for v in quint],
        "yearly_f": yearly,
        "f_ex_top10": round(f_ex, 4),
        "sens_out": {k: round(float(v), 4) for k, v in sens.items()},
        "selfchecks": {k: (round(v, 12) if isinstance(v, float) else v) for k, v in chk.items()},
        "b0_same_window": {"ethbtc": perf(d, "R"), "eth": perf(d, "p_eth"), "btc": perf(d, "p_btc")},
        "data": {"funding_eth_start": str(base["date"].min().date()),
                 "funding_rows": int(len(base)),
                 "eth_funding_raw": 7719, "btc_funding_raw": 7953},
    }
    return res


if __name__ == "__main__":
    res = main()
    p = OUT / "result.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    print("md5", hashlib.md5(p.read_bytes()).hexdigest())
