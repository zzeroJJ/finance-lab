"""C144: 나스닥 20일 모멘텀 z 가 높은 국면 뒤 5거래일 BTC 수익이 높은가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C144 (커밋 f3c1fd1).
자료: /home/rakazo/shared/finance-lab-data/raw/nasdaq_comp_yahoo_1d.csv,
      /home/rakazo/coin-frontier-data/cache/raw/btc_usd_ext_1d.csv (읽기 전용).
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("/home/rakazo/shared/finance-lab-data/raw")
BTC = Path("/home/rakazo/coin-frontier-data/cache/raw/btc_usd_ext_1d.csv")
OUT = Path(__file__).resolve().parent
TH = 0.50
H = 5
ZW = 252
ZMIN = 252
MOM = 20
SEED = 20261214
BOOT = 5000
BLOCK = 20


def load() -> tuple[pd.DataFrame, pd.DataFrame]:
    nq = pd.read_csv(RAW / "nasdaq_comp_yahoo_1d.csv", usecols=["date", "close"])
    nq["date"] = pd.to_datetime(nq["date"])
    nq = nq.rename(columns={"close": "nq"}).dropna().sort_values("date")
    nq = nq.drop_duplicates("date").reset_index(drop=True)
    nq["s"] = 100.0 * (nq["nq"] / nq["nq"].shift(MOM) - 1.0)
    nq = nq.dropna(subset=["s"])[["date", "s"]].reset_index(drop=True)

    btc = pd.read_csv(BTC)
    btc["date"] = pd.to_datetime(btc["date"])
    btc = btc.rename(columns={"close": "close"}).sort_values("date")
    # 날짜 t 보다 엄격히 앞선 마지막 나스닥 20일 모멘텀을 신호로 (같은 날짜 금지)
    d = pd.merge_asof(btc[["date", "close"]], nq, on="date",
                      direction="backward", allow_exact_matches=False)
    return d.dropna(subset=["s"]).reset_index(drop=True), nq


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


def b0(d: pd.DataFrame) -> dict:
    c = d["close"].to_numpy()
    tot = c[-1] / c[0] - 1.0
    yrs = (d["date"].iloc[-1] - d["date"].iloc[0]).days / 365.25
    ser = pd.Series(c)
    dd = float((ser / ser.cummax() - 1).min() * 100)
    return {"start": str(d["date"].iloc[0].date()), "end": str(d["date"].iloc[-1].date()),
            "total": round(float(100 * tot), 4),
            "cagr": round(float(100 * ((1 + tot) ** (1 / yrs) - 1)), 4), "mdd": round(dd, 4),
            "n_days": int(len(d))}


def main() -> dict:
    base, nq = load()
    base["z"] = zscore_prior(base["s"])
    base["y"] = fwd_ret(base["close"], H)
    d = base.dropna(subset=["z", "y", "s"]).reset_index(drop=True)

    z = d["z"].to_numpy()
    y = d["y"].to_numpy()
    f = group_f(z, y)
    hi = z >= TH
    fs = block_boot(z, y)
    p = float((fs <= 0).mean())
    mde = float(fs.std(ddof=0) * 2.8)
    k = len(d) // 2
    hf = [group_f(d["z"].iloc[:k].to_numpy(), d["y"].iloc[:k].to_numpy()),
          group_f(d["z"].iloc[k:].to_numpy(), d["y"].iloc[k:].to_numpy())]
    split_date = str(d["date"].iloc[k].date())

    sens = {}
    sens["문턱1.00"] = float(y[z >= 1.00].mean() - y[z < 1.00].mean())
    base["z126"] = zscore_prior(base["s"], w=126, m=126)
    d126 = base.dropna(subset=["z126", "y"]).reset_index(drop=True)
    sens["z창126"] = float(d126["y"][d126["z126"] >= TH].mean()
                           - d126["y"][d126["z126"] < TH].mean())
    base["y10"] = fwd_ret(base["close"], 10)
    d10 = base.dropna(subset=["z", "y10"]).reset_index(drop=True)
    sens["지평10일"] = float(d10["y10"][d10["z"] >= TH].mean()
                             - d10["y10"][d10["z"] < TH].mean())

    q = pd.qcut(d["z"], 5, labels=False, duplicates="drop")
    quint = [float(y[q == i].mean()) for i in sorted(pd.unique(q))]
    yearly = {}
    for yr, g in d.groupby(d["date"].dt.year):
        zz, yy = g["z"].to_numpy(), g["y"].to_numpy()
        if (zz >= TH).sum() and (zz < TH).sum():
            yearly[int(yr)] = round(group_f(zz, yy), 4)
    top = d.nlargest(10, "z").index
    keep = ~d.index.isin(top)
    f_ex = float(y[keep][z[keep] >= TH].mean() - y[keep][z[keep] < TH].mean())

    # DXY z 와 상관 (판정 밖)
    dx = pd.read_csv(RAW / "dxy_yahoo_1d.csv", usecols=["date", "close"])
    dx["date"] = pd.to_datetime(dx["date"])
    dx = dx.rename(columns={"close": "dxy"}).dropna().sort_values("date").drop_duplicates("date")
    dd = pd.merge_asof(d.drop(columns=["s"]), dx, on="date",
                       direction="backward", allow_exact_matches=False).dropna(subset=["dxy"])
    dd["zdxy"] = zscore_prior(dd["dxy"])
    dd = dd.dropna(subset=["zdxy"])
    corr_dxy = float(np.corrcoef(dd["z"].to_numpy(), dd["zdxy"].to_numpy())[0, 1]) if len(dd) > 100 else None

    # 자기검정
    chk = {}
    chk["손계산_f"] = float(group_f(z, y) - f)
    row = d.iloc[-1]
    chk["z_손재계산"] = float(abs((row["s"] - d["s"].iloc[-253:-1].mean())
                                  / d["s"].iloc[-253:-1].std(ddof=0) - row["z"]))
    # 날짜 t 보다 엄격히 앞선 마지막 나스닥 모멘텀 행으로 손재계산 (merge_asof 와 같은 규칙)
    j = nq.index[nq["date"] < row["date"]][-1]
    chk["s_손재계산"] = float(abs(nq["s"].iloc[j] - row["s"]))
    chk["s_행날짜"] = str(nq["date"].iloc[j].date())
    chk["집단일수합"] = int((z >= TH).sum() + (z < TH).sum() - len(z))
    chk["z_start"] = str(d["date"].iloc[0].date())
    z_prev = np.concatenate([[np.nan], z[:-1]])
    m1 = ~np.isnan(z_prev)
    chk["shift1_f"] = float(group_f(z_prev[m1], y[m1]))

    res = {
        "id": "C144",
        "hypothesis": "나스닥 20일 모멘텀 z 가 높은 국면 뒤 5거래일 BTC 수익이 높다",
        "prereg": {"commit": "f3c1fd1"},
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
        "corr_z_dxy_z": None if corr_dxy is None else round(corr_dxy, 4),
        "quintile_y": [round(v, 4) for v in quint],
        "yearly_f": yearly,
        "f_ex_top10": round(f_ex, 4),
        "sens_out": {k: round(float(v), 4) for k, v in sens.items()},
        "selfchecks": {k: (round(v, 12) if isinstance(v, float) else v) for k, v in chk.items()},
        "b0_same_window": b0(d),
        "data": {"nasdaq_rows_raw": int(len(nq)), "nasdaq_start": "1971-02-05",
                 "nasdaq_end": "2026-12-11", "btc_start": "2011-08-18", "btc_end": "2026-12-12"},
    }
    return res


if __name__ == "__main__":
    res = main()
    p = OUT / "result.json"
    p.write_text(json.dumps(res, ensure_ascii=False, indent=2, sort_keys=True) + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=2))
    print("md5", hashlib.md5(p.read_bytes()).hexdigest())
