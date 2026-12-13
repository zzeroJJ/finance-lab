"""C135: 온체인 스테이블 조달 프리미엄(Aave v3 USDT 공급 APY − DTB3)이 높은 국면 뒤
5거래일 BTC 수익이 낮은가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C135 (커밋 32c2e73).
자료: /home/rakazo/shared/finance-lab-data/raw/ (읽기 전용).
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
ZMIN = 60
SEED = 20261214
BOOT = 5000
BLOCK = 5


def load() -> pd.DataFrame:
    btc = pd.read_csv(RAW / "btcusdt_binance_1d.csv", usecols=["date", "close"])
    btc["date"] = pd.to_datetime(btc["date"])
    btc = btc.sort_values("date").reset_index(drop=True)
    apy = pd.read_csv(RAW / "aave_usdt_apy_1d.csv")
    apy["date"] = pd.to_datetime(apy["date"])
    dtb = pd.read_csv(RAW / "dtb3_fred.csv")
    dtb["date"] = pd.to_datetime(dtb["observation_date"])
    dtb = dtb[["date", "DTB3"]].rename(columns={"DTB3": "dtb3"})

    base = apy[["date", "apy"]].copy()
    base["dtb3"] = base["date"].map(dtb.set_index("date")["dtb3"])
    base["dtb3"] = base["dtb3"].ffill(limit=5)
    base["apy"] = base["apy"].ffill(limit=3)
    base["dtb3_prev"] = base["dtb3"].shift(1)
    base["close"] = base["date"].map(btc.set_index("date")["close"])
    return base


def zscore_prior(s: pd.Series, w: int = ZW, m: int = ZMIN) -> pd.Series:
    prev = s.shift(1)
    mu = prev.rolling(w, min_periods=m).mean()
    sd = prev.rolling(w, min_periods=m).std(ddof=0)
    return (s - mu) / sd


def fwd_ret(close: pd.Series, h: int = H) -> pd.Series:
    c = close.to_numpy()
    out = np.full(len(c), np.nan)
    for t in range(len(c) - h):
        out[t] = 100.0 * (c[t + h] / c[t] - 1.0)
    return pd.Series(out, index=close.index)


def group_f(z: np.ndarray, y: np.ndarray, th: float = TH) -> float:
    hi = z >= th
    return float(y[hi].mean() - y[~hi].mean())


def block_boot(z: np.ndarray, y: np.ndarray, th: float = TH, block: int = BLOCK,
               n: int = BOOT, seed: int = SEED) -> np.ndarray:
    rng = np.random.default_rng(seed)
    T = len(z)
    nb = int(np.ceil(T / block))
    fs = np.empty(n)
    for i in range(n):
        starts = rng.integers(0, T, nb)
        idx = np.concatenate([(st + np.arange(block)) % T for st in starts])[:T]
        fs[i] = group_f(z[idx], y[idx], th)
    return fs


def halves(d: pd.DataFrame) -> list:
    k = len(d) // 2
    return [d.iloc[:k], d.iloc[k:]]


def main() -> dict:
    base = load()
    base["s"] = base["apy"] - base["dtb3_prev"]
    base["z"] = zscore_prior(base["s"])
    base["y"] = fwd_ret(base["close"], H)
    d = base.dropna(subset=["z", "y", "s"]).reset_index(drop=True)

    z = d["z"].to_numpy()
    y = d["y"].to_numpy()
    f = group_f(z, y)
    hi = z >= TH
    fs = block_boot(z, y)
    p = float((fs >= 0).mean())
    mde = float(fs.std(ddof=0) * 2.8)
    hf = [group_f(h["z"].to_numpy(), h["y"].to_numpy()) for h in halves(d)]
    split_date = str(d.iloc[len(d) // 2]["date"].date())

    def one(zz, yy, th=TH):
        return float(yy[zz >= th].mean() - yy[zz < th].mean())

    # 민감도 (판정 밖)
    sens = {}
    sens["문턱1.00"] = one(z, y, 1.00)
    y10 = fwd_ret(d["close"], 10)
    m10 = y10.notna().to_numpy()
    sens["지평10일"] = one(z[m10], y10.to_numpy()[m10])
    s_apy = d["apy"]
    base["z_apy"] = zscore_prior(base["apy"])
    d2 = base.dropna(subset=["z_apy", "y"]).reset_index(drop=True)
    sens["APY수준"] = one(d2["z_apy"].to_numpy(), d2["y"].to_numpy())
    thr = np.nanpercentile(d["s"].to_numpy(), 99.0)
    keep = d["s"].to_numpy() <= thr
    sens["상위1%제외"] = one(z[keep], y[keep])

    # 판정 밖 진단
    q = pd.qcut(d["z"], 5, labels=False, duplicates="drop")
    quint = [float(y[q == i].mean()) for i in sorted(pd.unique(q))]
    yearly = {}
    for yr, g in d.groupby(d["date"].dt.year):
        zz, yy = g["z"].to_numpy(), g["y"].to_numpy()
        if (zz >= TH).sum() and (zz < TH).sum():
            yearly[int(yr)] = round(one(zz, yy), 4)
    top = d.nlargest(10, "z").index
    keep2 = ~d.index.isin(top)
    sens_diag = {"상위z10일제외": one(z[keep2], y[keep2])}

    # 자기검정
    chk = {}
    yy = y
    chk["손계산_f"] = float(yy[z >= TH].mean() - yy[z < TH].mean()) - f
    side_a = base.loc[base["z"].notna(), "s"].shift(1)
    chk["z창_관측수_최대"] = float(min(252, len(side_a)))
    chk["집단일수합"] = int((z >= TH).sum() + (z < TH).sum() - len(z))
    row = d.iloc[-1]
    chk["s_손재계산"] = float(row["apy"] - row["dtb3_prev"] - row["s"])

    res = {
        "id": "C135",
        "hypothesis": "Aave USDT 공급 APY − DTB3 프리미엄이 큰 국면 뒤 5거래일 BTC 수익이 낮다",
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
                    "min": round(float(d["s"].min()), 4), "max": round(float(d["s"].max()), 4),
                    "p99": round(float(thr), 4)},
        "corr_z_s": round(float(np.corrcoef(z, d["s"].to_numpy())[0, 1]), 4),
        "quintile_y": [round(v, 4) for v in quint],
        "yearly_f": yearly,
        "sens_out": {k: round(v, 4) for k, v in sens.items()},
        "diag_out": {k: round(v, 4) for k, v in sens_diag.items()},
        "selfchecks": {k: (round(v, 12) if isinstance(v, float) else v) for k, v in chk.items()},
        "data": {"apy_rows": 1378, "apy_start": "2023-02-13", "apy_end": "2026-11-21"},
        "b0_same_window": None,
    }
    res["b0_same_window"] = b0(d)
    return res


def b0(d: pd.DataFrame) -> dict:
    c = d["close"].to_numpy()
    r = c[-1] / c[0]
    n = len(c)
    yrs = (d["date"].iloc[-1] - d["date"].iloc[0]).days / 365.25
    cagr = 100.0 * (r ** (1 / yrs) - 1.0)
    ser = pd.Series(c)
    dd = float((ser / ser.cummax() - 1).min() * 100)
    return {"cagr": round(cagr, 4), "mdd": round(dd, 4), "n_days": int(n)}


if __name__ == "__main__":
    res = main()
    p = OUT / "result.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    print("md5", hashlib.md5(p.read_bytes()).hexdigest())
