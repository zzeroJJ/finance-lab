"""e516 국채 분기 차환(리펀딩) 발표 전일 30년 수익률 변화 — 효과 단위 U17 새 실행.

f = mean(y | 발표 전일) - mean(y | 그 밖의 날), y = DGS30 일별 수준 변화(bp).
사전등록 projects/astro/prereg.md §e516_refunding_eve.
"""
import csv
import datetime as dt
import json
import sys

import numpy as np
import pandas as pd

ROOT = "/home/rakazo/bots/cmwc4bsfib2bmx4s89cm8hrnc/finance-lab"
D30 = f"{ROOT}/data/raw/dgs30_fred.csv"
ANN = f"{ROOT}/projects/astro/experiments/e516_refunding_eve/tdata/auction_announce_30y.csv"
GSPC = f"{ROOT}/data/raw/global_index_bundle_20261022/gspc.csv"

SEED_BOOT = 516001
SEED_PLACEBO = 516002
SEED_SELFTEST = 516003
B = 2000
BLOCK = 21
SPLIT = pd.Timestamp("2003-01-01")


def load_yield():
    df = pd.read_csv(D30, parse_dates=["observation_date"])
    df = df.rename(columns={"observation_date": "date", "DGS30": "level"})
    df = df.dropna(subset=["level"]).reset_index(drop=True)
    gap = df["date"].diff().dt.days
    df["y"] = df["level"].diff() * 100.0
    df.loc[gap > 10, "y"] = np.nan
    df = df.dropna(subset=["y"]).reset_index(drop=True)
    return df[["date", "y"]]


def load_events():
    ev = []
    with open(ANN) as fh:
        for row in csv.DictReader(fh):
            d = dt.date.fromisoformat(row["announcementDate"])
            if d.month in (2, 5, 8, 11):
                ev.append(pd.Timestamp(d))
    return sorted(set(ev))


def build_mask(dates, events):
    """발표일 직전 거래일(관측일)을 발동일로 잡는다."""
    m = np.zeros(len(dates), dtype=np.int8)
    idx = []
    pos = 0
    for e in events:
        while pos < len(dates) and dates[pos] < e:
            pos += 1
        if pos == 0:
            continue
        idx.append(pos - 1)
    idx = sorted(set(idx))
    m[idx] = 1
    return m, idx


def f_stat(y, m):
    a = y[m == 1]
    b = y[m == 0]
    return float(a.mean() - b.mean())


def boot_f(y, m, block, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    nb = int(np.ceil(n / block))
    out = np.empty(b)
    for i in range(b):
        starts = rng.integers(0, n, nb)
        cells = ((starts[:, None] + np.arange(block)[None, :]) % n).ravel()[:n]
        yy = y[cells]
        mm = m[cells]
        a = yy[mm == 1]
        bb = yy[mm == 0]
        out[i] = a.mean() - bb.mean()
    return out


def two_sided_p(obs, draws, null_center):
    z = np.abs(draws - null_center)
    return float((np.sum(z >= abs(obs)) + 1) / (len(draws) + 1))


def placebo_f(y, m, b, seed):
    rng = np.random.default_rng(seed)
    n = len(y)
    idx = np.flatnonzero(m == 1)
    out = np.empty(b)
    for i in range(b):
        sh = int(rng.integers(1, n))
        mm = np.zeros(n, dtype=np.int8)
        mm[(idx + sh) % n] = 1
        out[i] = f_stat(y, mm)
    return out


def sp500_bh(start, end):
    df = pd.read_csv(GSPC, parse_dates=["Date"])
    df = df.rename(columns={"Date": "date", "Close": "c"}).sort_values("date")
    df = df[(df["date"] >= start) & (df["date"] <= end)]
    yrs = (df["date"].iloc[-1] - df["date"].iloc[0]).days / 365.25
    return float(df["c"].iloc[-1] / df["c"].iloc[0]), float(
        (df["c"].iloc[-1] / df["c"].iloc[0]) ** (1 / yrs) - 1) * 100


def main():
    df = load_yield()
    dates = list(df["date"])
    y = df["y"].to_numpy(float)
    events = load_events()
    m, idx = build_mask(dates, events)
    n = len(y)
    p = m.mean()
    print(f"표본 {dates[0].date()}~{dates[-1].date()} 관측 {n} 사건(공고) {len(events)} 발동일 {len(idx)} 비중 {p:.6f}")

    mode = sys.argv[1] if len(sys.argv) > 1 else "power"
    sd = float(y.std(ddof=1))
    a = y[m == 1]
    b = y[m == 0]
    se_iid = float(np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))

    if mode == "power":
        bf = boot_f(y, m, BLOCK, 500, SEED_BOOT)
        se = float(bf.std(ddof=1))
        print(json.dumps({"sd": sd, "se_iid": se_iid, "se_boot500": se,
                          "mde": 2.8 * se, "mask_frac": float(p)}, indent=1))
        return

    f = f_stat(y, m)
    bf = boot_f(y, m, BLOCK, B, SEED_BOOT)
    se = float(bf.std(ddof=1))
    mde = 2.8 * se
    p_boot = two_sided_p(f, bf, f)
    pl = placebo_f(y, m, B, SEED_PLACEBO)
    p_null = two_sided_p(f, pl, 0.0)
    p_main = max(p_boot, p_null)
    h1 = y[(m == 1) & (df["date"] < SPLIT)]
    h2 = y[(m == 1) & (df["date"] >= SPLIT)]
    c1 = y[(m == 0) & (df["date"] < SPLIT)]
    c2 = y[(m == 0) & (df["date"] >= SPLIT)]
    f1 = float(h1.mean() - c1.mean())
    f2 = float(h2.mean() - c2.mean())
    lo, hi = np.percentile(bf - f, [2.5, 97.5])
    res = {
        "n": n, "events": len(events), "event_days": len(idx), "mask_frac": float(p),
        "f": f, "se_boot": se, "se_iid": se_iid, "mde": mde,
        "p_boot": p_boot, "p_null": p_null, "p_main": p_main,
        "ci": [f + lo, f + hi], "boot_median": float(np.median(bf)),
        "half": [f1, f2], "n_half": [int(len(h1)), int(len(h2))],
        "mean_mask": float(a.mean()), "mean_other": float(b.mean()),
        "win_rate_mask": float((a > 0).mean()), "win_rate_other": float((b > 0).mean()),
        "placebo_sd": float(pl.std(ddof=1)), "placebo_median": float(np.median(pl)),
        "start": str(dates[0].date()), "end": str(dates[-1].date()),
    }
    bh, cagr = sp500_bh(dates[0], dates[-1])
    res["sp500_bh"] = bh
    res["sp500_cagr"] = cagr
    print(json.dumps(res, indent=1))
    with open(f"{ROOT}/projects/astro/experiments/e516_refunding_eve/main.json", "w") as fh:
        json.dump(res, fh, indent=1)


if __name__ == "__main__":
    main()
