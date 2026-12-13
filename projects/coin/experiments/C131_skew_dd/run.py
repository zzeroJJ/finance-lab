"""C131: BTC 30일 실현 왜도가 높은 국면 뒤 20거래일 낙폭이 더 깊은가 (측정, 등급 없음).

사전등록: projects/coin/prereg.md §C131 (커밋 1bbcbd7).
자료: /home/rakazo/shared/finance-lab-data/raw/btcusdt_binance_1d.csv (읽기 전용).
"""
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd

RAW = Path("/home/rakazo/shared/finance-lab-data/raw/btcusdt_binance_1d.csv")
OUT = Path(__file__).resolve().parent
TH = 0.50
H = 20
SEED = 20261214
BOOT = 2000
BLOCK = 20


def realized_skew(x: pd.Series, w: int = 30) -> pd.Series:
    def f(a):
        m = a.mean()
        s = a.std(ddof=0)
        if not np.isfinite(s) or s <= 0:
            return np.nan
        return ((a - m) ** 3).mean() / s**3

    return x.rolling(w, min_periods=w).apply(f, raw=True)


def zscore_of(s: pd.Series, w: int = 252) -> pd.Series:
    m = s.rolling(w, min_periods=w).mean()
    sd = s.rolling(w, min_periods=w).std(ddof=0)
    return (s - m) / sd


def fwd_dd(close: np.ndarray, h: int) -> np.ndarray:
    """DD_t = 100 * min_{k=1..h}(C_{t+k}/C_t - 1). 미래 h일이 없는 t 는 NaN."""
    n = len(close)
    out = np.full(n, np.nan)
    for t in range(n - h):
        path = close[t + 1 : t + h + 1] / close[t] - 1.0
        out[t] = 100.0 * path.min()
    return out


def group_f(z: np.ndarray, dd: np.ndarray, th: float) -> float:
    hi = dd[z >= th]
    lo = dd[z < th]
    return float(hi.mean() - lo.mean())


def block_boot(z: np.ndarray, dd: np.ndarray, th: float, block: int = BLOCK, n: int = BOOT, seed: int = SEED):
    rng = np.random.default_rng(seed)
    T = len(z)
    nb = int(np.ceil(T / block))
    fs = np.empty(n)
    for i in range(n):
        starts = rng.integers(0, T, size=nb)
        idx = (starts[:, None] + np.arange(block)[None, :]).ravel()[:T] % T
        zb, db = z[idx], dd[idx]
        if (zb >= th).sum() == 0 or (zb < th).sum() == 0:
            fs[i] = np.nan
        else:
            fs[i] = db[zb >= th].mean() - db[zb < th].mean()
    fs = fs[np.isfinite(fs)]
    return fs


def main():
    df = pd.read_csv(RAW, parse_dates=["date"]).sort_values("date").reset_index(drop=True)
    close = df["close"].astype(float).to_numpy()
    r = pd.Series(100.0 * np.diff(np.log(close), prepend=np.nan))

    sk30 = realized_skew(r, 30)
    z30 = zscore_of(sk30, 252)
    dd20 = pd.Series(fwd_dd(close, H))

    ok = z30.notna() & dd20.notna()
    dates = df["date"]
    z = z30[ok].to_numpy()
    d = dd20[ok].to_numpy()
    ds = dates[ok].reset_index(drop=True)
    start, end = ds.iloc[0], ds.iloc[-1]
    T = len(z)

    f = group_f(z, d, TH)
    fs = block_boot(z, d, TH)
    p = float((fs >= 0).mean())
    sd_b = float(fs.std(ddof=1))
    mde = 2.8 * sd_b
    ci = [float(np.quantile(fs, 0.05)), float(np.quantile(fs, 0.95))]

    mid = ds.iloc[T // 2]
    h1 = ds < mid
    f_h1 = group_f(z[h1.to_numpy()], d[h1.to_numpy()], TH)
    f_h2 = group_f(z[~h1.to_numpy()], d[~h1.to_numpy()], TH)

    n_hi = int((z >= TH).sum())
    n_lo = int((z < TH).sum())
    dd_hi, dd_lo = float(d[z >= TH].mean()), float(d[z < TH].mean())

    # 판정
    if mde > 2.50:
        verdict = "판별 불가"
    elif f <= -1.00 and p < 0.05 and f_h1 < 0 and f_h2 < 0 and n_hi >= 500:
        verdict = "통과"
    elif f >= -0.25 or (f_h1 >= 0 and f_h2 >= 0):
        verdict = "미달"
    else:
        verdict = "표시 없음"

    # 판정 밖 진단
    fwd20 = np.full(len(close), np.nan)
    for t in range(len(close) - H):
        fwd20[t] = 100.0 * (close[t + H] / close[t] - 1.0)
    fr = pd.Series(fwd20)[ok].to_numpy()
    diag_ret = float(fr[z >= TH].mean() - fr[z < TH].mean())
    q = pd.qcut(pd.Series(z), 5, labels=False, duplicates="drop").to_numpy()
    by_q = {f"q{int(k) + 1}": {"z_mean": float(z[q == k].mean()), "dd_mean": float(d[q == k].mean()),
                               "fwd20_mean": float(fr[q == k].mean()), "n": int((q == k).sum())}
            for k in range(5)}
    sens = {}
    for name, th in [("문턱1.00", 1.00)]:
        sens[name] = {"f": group_f(z, d, th), "n_high": int((z >= th).sum())}
    sk60 = realized_skew(r, 60)
    z60 = zscore_of(sk60, 252)
    ok60 = z60.notna() & dd20.notna()
    sens["왜도창60"] = {"f": group_f(z60[ok60].to_numpy(), dd20[ok60].to_numpy(), TH)}
    for h in (1, 5, 10, 60):
        ddh = pd.Series(fwd_dd(close, h))
        okh = z30.notna() & ddh.notna()
        sens[f"지평{h}"] = {"f": group_f(z30[okh].to_numpy(), ddh[okh].to_numpy(), TH)}
    pre = (ds < pd.Timestamp("2020-01-01")).to_numpy()
    trunc = {"2020전": group_f(z[pre], d[pre], TH), "2020후": group_f(z[~pre], d[~pre], TH)}

    # 자기검정
    z_shift = z30.shift(1)
    oks = z_shift.notna() & dd20.notna()
    f_shift = group_f(z_shift[oks].to_numpy(), dd20[oks].to_numpy(), TH)
    t_check = 1000
    path = close[t_check + 1 : t_check + H + 1] / close[t_check] - 1.0
    hand = 100.0 * path.min()
    selftest = {
        "하루밀기 f": f_shift,
        "손계산 DD 차": abs(hand - dd20.iloc[t_check]),
        "그룹일수합": n_hi + n_lo,
        "총일수": T,
        "n_high 설계값 983 안": None,
    }
    # 설계값 983 은 z 유효 3,124일 전체(전방 20일 완결 여부 무관)에서 센 값이다.
    selftest["z전체n_high"] = int((z30 >= TH).sum())
    selftest["n_high 설계값 983 안"] = int((z30 >= TH).sum()) == 983

    res = {
        "id": "C131",
        "window": {"start": str(start.date()), "end": str(end.date()), "days": T,
                   "half_date": str(mid.date())},
        "f": f, "p_boot": p, "boot_sd": sd_b, "mde": mde, "ci90": ci,
        "halves": {"f_h1": f_h1, "f_h2": f_h2},
        "groups": {"n_high": n_hi, "n_low": n_lo, "dd_high": dd_hi, "dd_low": dd_lo},
        "verdict": verdict,
        "diag": {"fwd20_mean_diff": diag_ret, "by_z_quintile": by_q},
        "sens": sens, "trunc": trunc, "selftest": selftest,
    }
    (OUT / "result.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    md5 = hashlib.md5(json.dumps(res, ensure_ascii=False, sort_keys=True, default=str).encode()).hexdigest()
    (OUT / "result.md5").write_text(md5 + "\n")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str))
    print("md5", md5)


if __name__ == "__main__":
    main()
